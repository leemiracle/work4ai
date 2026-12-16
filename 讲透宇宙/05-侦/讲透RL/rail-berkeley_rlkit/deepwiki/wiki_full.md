# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rlkit/launchers/skewfit_experiments.py](rlkit/launchers/skewfit_experiments.py)

</details>



RLkit is a PyTorch-based reinforcement learning framework designed to provide modular implementations of state-of-the-art reinforcement learning algorithms. This document provides a high-level overview of the framework's architecture, components, and key concepts. For detailed information about specific components, please refer to their respective wiki pages.

## Purpose and Scope

RLkit serves as a unified framework for implementing and experimenting with reinforcement learning algorithms. It is designed with a focus on modularity, allowing researchers and practitioners to:

- Implement and test new reinforcement learning algorithms
- Reuse common components across different algorithms
- Seamlessly work with both online and offline reinforcement learning
- Support goal-conditioned RL and meta-learning approaches
- Integrate with environments that use both state and image observations

Sources: [README.md:1-46]()

## High-Level Architecture

RLkit follows a modular architecture organized around several key components:

```mermaid
graph TD
    subgraph "Core Framework"
        BaseAlgo["BaseRLAlgorithm"]
        OnlineAlgo["OnlineRLAlgorithm"]
        BatchAlgo["BatchRLAlgorithm"]
        Logger["Logger"]
    end
    
    subgraph "Algorithm Implementations"
        SAC["Soft Actor-Critic"]
        TD3["Twin Delayed DDPG"]
        DQN["Deep Q-Network"]
        HER["Hindsight Experience Replay"]
        AWAC["Advantage Weighted Actor Critic"]
        IQL["Implicit Q-Learning"]
        SkewFit["Skew-Fit"]
    end
    
    subgraph "Data Management"
        ReplayBuffer["Replay Buffers"]
        DataCollector["Data Collectors"]
        PathBuilder["Path Builders"]
    end
    
    subgraph "Training & Evaluation"
        Trainer["Trainers"]
        ExpStrat["Exploration Strategies"]
        Rollout["Rollout Functions"]
    end
    
    subgraph "Environment Interfaces"
        EnvWrappers["Environment Wrappers"]
        VAEEnv["VAE-Wrapped Environments"]
        GoalEnv["Goal-Conditioned Environments"]
    end
    
    BaseAlgo --> OnlineAlgo
    BaseAlgo --> BatchAlgo
    OnlineAlgo --> SAC
    OnlineAlgo --> TD3
    OnlineAlgo --> DQN
    BatchAlgo --> IQL
    BatchAlgo --> AWAC
    
    SAC --> Trainer
    TD3 --> Trainer
    DQN --> Trainer
    
    DataCollector --> Rollout
    ExpStrat --> DataCollector
    
    HER --> ReplayBuffer
    SkewFit --> VAEEnv
```

Sources: [README.md:4-44]()

## Core Components

### Base Algorithm Frameworks

The core of RLkit is built around a hierarchical algorithm framework:

```mermaid
classDiagram
    BaseRLAlgorithm <|-- OnlineRLAlgorithm
    BaseRLAlgorithm <|-- BatchRLAlgorithm
    
    class BaseRLAlgorithm {
        +trainer
        +exploration_env
        +evaluation_env
        +exploration_data_collector
        +evaluation_data_collector
        +replay_buffer
        +train()
        +_train()*
    }
    
    class OnlineRLAlgorithm {
        +_train()
        +collect_new_data()
    }
    
    class BatchRLAlgorithm {
        +offline_rl
        +_train()
        +load_dataset()
    }
    
    class TorchTrainer {
        <<interface>>
        +train_from_torch()
        +networks
    }
    
    TorchTrainer <|-- SACTrainer
    TorchTrainer <|-- TD3Trainer
    TorchTrainer <|-- DQNTrainer
    TorchTrainer <|-- IQLTrainer
    
    class DataCollector {
        <<interface>>
        +collect_new_paths()
        +get_epoch_paths()
    }
    
    BaseRLAlgorithm -- TorchTrainer: uses
    BaseRLAlgorithm -- DataCollector: uses
```

- **BaseRLAlgorithm**: Abstract base class for all RL algorithms, defining the common training loop structure
- **OnlineRLAlgorithm**: Extends the base algorithm for online learning with environment interaction
- **BatchRLAlgorithm**: Specializes for learning from static datasets (offline RL) or mixed online-offline training

For more details, see [Base RL Algorithm](#2.1), [Online RL Algorithms](#2.2), and [Batch RL Algorithms](#2.3).

Sources: [README.md:64-76]()

### Algorithm Implementations

RLkit implements several state-of-the-art reinforcement learning algorithms:

| Algorithm | Type | Key Features | Documentation |
|-----------|------|--------------|---------------|
| Soft Actor-Critic (SAC) | Online | Entropy maximization, off-policy | [SAC](#3.1) |
| Twin Delayed DDPG (TD3) | Online | Twin Q-networks, target policy smoothing | [TD3](#3.2) |
| Deep Q-Network (DQN) | Online | Value-based, discrete actions | [DQN](#3.3) |
| Hindsight Experience Replay (HER) | Goal-conditioned | Goal relabeling, sparse rewards | [HER](#3.4) |
| Implicit Q-Learning (IQL) | Offline | Conservative Q-learning | [IQL](#3.5) |
| Skew-Fit | Exploration | State-covering goal-directed exploration | [Skew-Fit](#3.6) |
| PEARL | Meta-RL | Context-conditioned policies | [PEARL](#3.7) |

Sources: [README.md:4-44](), [rlkit/launchers/skewfit_experiments.py:20-566]()

### Data Management

RLkit provides several components for collecting and managing data:

```mermaid
classDiagram
    class ReplayBuffer {
        <<interface>>
        +add_sample()
        +random_batch()
    }
    
    ReplayBuffer <|-- SimpleReplayBuffer
    ReplayBuffer <|-- ObsDictReplayBuffer
    ObsDictReplayBuffer <|-- ObsDictRelabelingBuffer
    ObsDictRelabelingBuffer <|-- OnlineVaeRelabelingBuffer
    
    class DataCollector {
        <<interface>>
        +collect_new_paths()
        +get_epoch_paths()
    }
    
    DataCollector <|-- PathCollector
    DataCollector <|-- StepCollector
    PathCollector <|-- GoalConditionedPathCollector
    GoalConditionedPathCollector <|-- VAEWrappedEnvPathCollector
    
    class PathBuilder {
        +add_sample()
        +get_all_stacked()
    }
    
    PathCollector -- PathBuilder: uses
```

- **Replay Buffers**: Store and sample transitions for off-policy learning
- **Data Collectors**: Gather experience by interacting with environments
- **Path Builders**: Construct trajectory data structures

For more details, see [Data Collection and Management](#4).

Sources: [rlkit/launchers/skewfit_experiments.py:500-509](), [rlkit/launchers/skewfit_experiments.py:529-544]()

### Training & Evaluation

The training and evaluation components handle the actual learning process:

```mermaid
flowchart TD
    subgraph "Training Loop"
        START["Start Training"] --> INIT["Initialize Networks, Env, Buffer"]
        INIT --> EXPLORE{"Online or Offline?"}
        EXPLORE -- "Online" --> COLLECT["Collect Initial Exploration Data"]
        COLLECT --> TRAIN_LOOP
        EXPLORE -- "Offline" --> LOAD["Load Offline Dataset"]
        LOAD --> TRAIN_LOOP
        
        subgraph TRAIN_LOOP["Training Loop"]
            EVAL["Collect Evaluation Data"]
            EXP["Collect Exploration Data"]
            SAMPLE["Sample Batch from Replay Buffer"]
            UPDATE["Update Networks via Trainer"]
            
            EVAL --> EXP
            EXP --> SAMPLE
            SAMPLE --> UPDATE
            UPDATE --> EXP
        end
        
        TRAIN_LOOP --> LOG["Log Statistics"]
        LOG --> END["End Training"]
    end
```

- **Trainers**: Implement algorithm-specific training logic
- **Exploration Strategies**: Define how to explore during data collection
- **Rollout Functions**: Execute policies in environments to collect trajectories
- **Logging and Evaluation**: Track experiment progress and evaluate policies

For more details, see [Logging and Evaluation](#2.4).

Sources: [README.md:149-186](), [rlkit/launchers/skewfit_experiments.py:519-528]()

### Environment Interfaces

RLkit provides various environment wrappers to support different types of observations and tasks:

```mermaid
classDiagram
    class Environment {
        <<interface>>
        +reset()
        +step()
        +render()
    }
    
    Environment <|-- ImageEnv
    Environment <|-- GoalConditionedEnv
    
    ImageEnv <|-- VAEWrappedEnv
    
    class ImageEnv {
        +observation_space
        +imsize
        +get_image()
    }
    
    class VAEWrappedEnv {
        +vae
        +get_latent_observation()
    }
    
    class GoalConditionedEnv {
        +goal_space
        +sample_goal()
        +compute_reward()
    }
```

- **Environment Wrappers**: Modify environment behavior or observations
- **Goal-Conditioned Environments**: Support learning with goal-conditioned rewards
- **VAE-Wrapped Environments**: Use latent representations for observations and goals

For more details, see [Environment Interfaces](#5).

Sources: [rlkit/launchers/skewfit_experiments.py:300-407]()

## Data Flow in Training

The following diagram illustrates how data flows between components during training:

```mermaid
flowchart LR
    subgraph "Core Components"
        ENV["Environment"]
        POLICY["Policy"]
        COLLECTOR["Data Collector"]
        BUFFER["Replay Buffer"]
        TRAINER["Trainer"]
        NETWORKS["Networks (Q-functions, etc.)"]
    end
    
    ENV -- "observations, rewards" --> COLLECTOR
    POLICY -- "actions" --> COLLECTOR
    COLLECTOR -- "trajectories" --> BUFFER
    BUFFER -- "batches" --> TRAINER
    TRAINER -- "updates" --> NETWORKS
    NETWORKS -- "weights" --> POLICY
    
    subgraph "Control Flow"
        ALGORITHM["RL Algorithm"]
    end
    
    ALGORITHM -- "orchestrates" --> COLLECTOR
    ALGORITHM -- "calls" --> TRAINER
    ALGORITHM -- "manages" --> BUFFER
```

The typical workflow in RLkit:

1. The RL algorithm initializes the environment, policy, and data structures
2. For online algorithms:
   - The data collector uses the policy to interact with the environment
   - Collected trajectories are stored in the replay buffer
3. The trainer samples data from the buffer and updates the policy/value networks
4. The updated policy is evaluated periodically
5. The cycle repeats until convergence or a maximum number of iterations

This modular design allows researchers to swap out components (e.g., different replay buffers, policies, or exploration strategies) while keeping the overall workflow intact.

Sources: [README.md:64-76](), [rlkit/launchers/skewfit_experiments.py:546-565]()

## Installation and Usage

RLkit can be installed using conda environments provided in the repository or via pip:

```
pip install -e .
```

To use a GPU, call the `set_gpu_mode` function before launching your scripts:

```python
import rlkit.torch.pytorch_util as ptu
ptu.set_gpu_mode(True)
```

For examples of how to use each algorithm, refer to the example scripts in the repository.

Sources: [README.md:102-142]()

---

# Page: Core Framework

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlkit/core/online_rl_algorithm.py](rlkit/core/online_rl_algorithm.py)
- [rlkit/core/rl_algorithm.py](rlkit/core/rl_algorithm.py)
- [rlkit/samplers/data_collector/__init__.py](rlkit/samplers/data_collector/__init__.py)
- [rlkit/samplers/data_collector/base.py](rlkit/samplers/data_collector/base.py)
- [rlkit/samplers/data_collector/path_collector.py](rlkit/samplers/data_collector/path_collector.py)
- [rlkit/samplers/data_collector/step_collector.py](rlkit/samplers/data_collector/step_collector.py)
- [rlkit/torch/torch_rl_algorithm.py](rlkit/torch/torch_rl_algorithm.py)

</details>



The Core Framework of RLkit provides the fundamental building blocks for implementing and executing reinforcement learning algorithms. This module establishes the architecture, interfaces, and data flow patterns that all specific algorithm implementations build upon. It separates algorithm definitions from environment interactions, data management, and training processes.

For specific algorithm implementations built on this framework, see [Algorithm Implementations](#3).

## Architecture Overview

The Core Framework follows a hierarchical, component-based design that promotes code reuse and modularity.

```mermaid
classDiagram
    class BaseRLAlgorithm {
        +trainer
        +exploration_env
        +evaluation_env
        +exploration_data_collector
        +evaluation_data_collector
        +replay_buffer
        +train()
        +_train()*
        +_begin_epoch()
        +_end_epoch()
        +_get_snapshot()
        +_log_stats()
    }
    
    BaseRLAlgorithm <|-- OnlineRLAlgorithm
    BaseRLAlgorithm <|-- BatchRLAlgorithm
    OnlineRLAlgorithm <|-- TorchOnlineRLAlgorithm
    BatchRLAlgorithm <|-- TorchBatchRLAlgorithm
    
    class OnlineRLAlgorithm {
        +batch_size
        +max_path_length
        +num_epochs
        +num_eval_steps_per_epoch
        +num_expl_steps_per_train_loop
        +num_train_loops_per_epoch
        +num_trains_per_train_loop
        +_train()
    }
    
    class BatchRLAlgorithm {
        +offline_rl
        +_train()
    }
    
    class DataCollector {
        <<interface>>
        +get_epoch_paths()
        +end_epoch()
        +get_diagnostics()
        +get_snapshot()
    }
    
    DataCollector <|-- PathCollector
    DataCollector <|-- StepCollector
    
    class PathCollector {
        <<interface>>
        +collect_new_paths()
    }
    
    class StepCollector {
        <<interface>>
        +collect_new_steps()
    }
    
    BaseRLAlgorithm o-- DataCollector : "uses"
```

Sources: [rlkit/core/rl_algorithm.py:24-144](), [rlkit/core/online_rl_algorithm.py:12-97](), [rlkit/torch/torch_rl_algorithm.py:13-30](), [rlkit/samplers/data_collector/base.py:4-38]()

## Key Components

### BaseRLAlgorithm

The `BaseRLAlgorithm` is the abstract base class that defines the skeleton of all reinforcement learning algorithms in RLkit. It manages:

- Training and evaluation environments
- Data collection for both exploration and evaluation
- Replay buffer for experience storage
- Trainer that updates model parameters
- Logging and metric tracking
- Experiment state saving and loading

```mermaid
flowchart TD
    subgraph "BaseRLAlgorithm Interactions"
        Algorithm["BaseRLAlgorithm"]
        Train["Trainer"]
        ExplEnv["Exploration\nEnvironment"]
        EvalEnv["Evaluation\nEnvironment"]
        ExplCollector["Exploration\nDataCollector"]
        EvalCollector["Evaluation\nDataCollector"]
        Buffer["ReplayBuffer"]
        Logger["Logger"]
        
        Algorithm --> |"uses"| Train
        Algorithm --> |"interacts via"| ExplCollector
        Algorithm --> |"interacts via"| EvalCollector
        ExplCollector --> |"interacts with"| ExplEnv
        EvalCollector --> |"interacts with"| EvalEnv
        ExplCollector --> |"stores data in"| Buffer
        Algorithm --> |"samples data from"| Buffer
        Algorithm --> |"passes data to"| Train
        Algorithm --> |"logs metrics to"| Logger
    end
```

Sources: [rlkit/core/rl_algorithm.py:24-82]()

The generic training workflow is defined in the base class, but algorithm-specific training logic must be implemented in the `_train()` method of derived classes.

### Algorithm Variants

The framework supports two primary algorithm paradigms:

1. **OnlineRLAlgorithm** - For algorithms that learn through continuous interaction with the environment
   - Implements an online training loop with interleaved exploration and training steps
   - Managed by configurable hyperparameters for exploration, evaluation, and training frequency

2. **BatchRLAlgorithm** - For algorithms that learn from fixed datasets or offline experiences
   - Typically used for offline RL where data is collected beforehand
   - Can also support mixed online-offline learning scenarios

Both variants have PyTorch-specific implementations (`TorchOnlineRLAlgorithm` and `TorchBatchRLAlgorithm`) that handle device management and network training modes.

Sources: [rlkit/core/online_rl_algorithm.py:12-97](), [rlkit/torch/torch_rl_algorithm.py:13-30]()

### Data Collection System

Data collection is handled through a hierarchy of collector interfaces:

```mermaid
classDiagram
    class DataCollector {
        <<interface>>
        +get_epoch_paths()
        +end_epoch()
        +get_diagnostics()
        +get_snapshot()
    }
    
    DataCollector <|-- PathCollector
    DataCollector <|-- StepCollector
    
    PathCollector <|-- MdpPathCollector
    PathCollector <|-- GoalConditionedPathCollector
    PathCollector <|-- ObsDictPathCollector
    
    StepCollector <|-- MdpStepCollector
    StepCollector <|-- GoalConditionedStepCollector
    StepCollector <|-- ObsDictStepCollector
    
    class PathCollector {
        +collect_new_paths()
    }
    
    class StepCollector {
        +collect_new_steps()
    }
    
    class MdpPathCollector {
        +env
        +policy
        +rollout_fn
    }
    
    class GoalConditionedPathCollector {
        +observation_key
        +desired_goal_key
    }
    
    class MdpStepCollector {
        +env
        +policy
        +current_path_builder
    }
```

Sources: [rlkit/samplers/data_collector/base.py:4-38](), [rlkit/samplers/data_collector/path_collector.py:11-172](), [rlkit/samplers/data_collector/step_collector.py:10-374]()

The collection system has two main branches:

- **PathCollector**: Collects full trajectory paths up to a specified length
- **StepCollector**: Collects individual steps one at a time

Within each branch, specialized collectors handle:
- Standard Markov Decision Processes
- Goal-conditioned environments
- Dictionary-based observations

## Training Loop Structure

The online training loop combines evaluation, exploration, and training in a structured sequence.

```mermaid
flowchart TD
    Start["Start Training"] --> Init["Initialize\nAlgorithm Components"]
    Init --> InitExpl["Initial Exploration\n(if min_steps > 0)"]
    InitExpl --> BeginEpoch["Begin Epoch"]
    
    subgraph "For Each Epoch"
        BeginEpoch --> Eval["Collect Evaluation Data"]
        
        subgraph "Training Loop (Repeated num_train_loops_per_epoch times)"
            Eval --> ExplSteps["Collect Exploration Steps\n(num_expl_steps_per_train_loop)"]
            ExplSteps --> SampleTrain["Sample Batch & Train\n(num_trains_per_train_loop)"]
            SampleTrain -->|"repeat"| ExplSteps
        end
        
        SampleTrain --> EndEpoch["End Epoch\n- Log metrics\n- Save snapshot"]
        EndEpoch -->|"next epoch"| BeginEpoch
    end
    
    EndEpoch --> End["End Training"]
```

Sources: [rlkit/core/online_rl_algorithm.py:50-97](), [rlkit/core/rl_algorithm.py:44-141]()

The training loop timing and frequency is controlled by several hyperparameters:
- `num_epochs`: Total number of training epochs
- `num_train_loops_per_epoch`: How many training loops per epoch
- `num_expl_steps_per_train_loop`: How many exploration steps per training loop
- `num_trains_per_train_loop`: How many training iterations per training loop
- `num_eval_steps_per_epoch`: How many evaluation steps to collect each epoch
- `min_num_steps_before_training`: Initial exploration steps before any training

## Logging and Metrics

The framework includes comprehensive logging and diagnostic functionality:

- Metrics tracked for multiple system components (trainer, data collectors, replay buffer)
- Performance statistics (reward, path length, success rate)
- Timing information (epoch duration, total training time)
- Parameter snapshots for experiment state saving

Epoch data is automatically saved at the end of each epoch through the `_end_epoch()` method, which handles:
1. Capturing the current algorithm state via `_get_snapshot()`
2. Saving parameters through the logger
3. Recording metrics via `_log_stats()`
4. Notifying components of the epoch end

Sources: [rlkit/core/rl_algorithm.py:54-141]()

## Extending the Framework

To implement new algorithms using this framework, developers need to:

1. Choose between extending `OnlineRLAlgorithm` or `BatchRLAlgorithm`
2. Implement the `_train()` method with algorithm-specific training logic
3. Implement the `training_mode()` method to handle model states
4. Create a specialized trainer that implements the training updates
5. Select or implement appropriate data collectors

For PyTorch-based algorithms, the `TorchOnlineRLAlgorithm` or `TorchBatchRLAlgorithm` classes can be used as starting points, which handle PyTorch-specific functionality like moving networks between devices and setting train/eval modes.

Sources: [rlkit/torch/torch_rl_algorithm.py:13-30]()

## Summary

The Core Framework establishes a consistent architecture for implementing reinforcement learning algorithms with clearly defined interfaces between components. This modular design enables:

- Sharing common functionality across algorithm implementations
- Swapping components to create new algorithm variants
- Standardizing data flow and training patterns
- Consistent logging and evaluation

This foundation supports the diverse set of algorithm implementations in RLkit, from standard methods like SAC and DQN to more specialized approaches like HER and meta-RL algorithms.

---

# Page: Base RL Algorithm

# Base RL Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlkit/core/rl_algorithm.py](rlkit/core/rl_algorithm.py)
- [rlkit/torch/torch_rl_algorithm.py](rlkit/torch/torch_rl_algorithm.py)

</details>



## Purpose and Overview

The Base RL Algorithm in RLkit serves as the foundation for all reinforcement learning implementations in the framework. It defines a unified structure for training loops, evaluation, and logging that is shared across all algorithm variants. This page documents the `BaseRLAlgorithm` abstract base class, which provides the core functionality that specific algorithms extend.

For details on online-specific implementations, see [Online RL Algorithms](#2.2). For batch-specific implementations, see [Batch RL Algorithms](#2.3).

## Core Components and Architecture

The `BaseRLAlgorithm` manages multiple interconnected components that are essential for reinforcement learning:

```mermaid
graph TD
    subgraph "BaseRLAlgorithm Components"
        BaseRL["BaseRLAlgorithm"]
        Train["trainer"]
        ExplEnv["exploration_env"]
        EvalEnv["evaluation_env"]
        ExplCol["exploration_data_collector"]
        EvalCol["evaluation_data_collector"]
        Buffer["replay_buffer"]
    
        BaseRL --> Train
        BaseRL --> ExplEnv
        BaseRL --> EvalEnv
        BaseRL --> ExplCol
        BaseRL --> EvalCol
        BaseRL --> Buffer
    end
```

**Key Components Description:**

| Component | Type | Purpose |
|-----------|------|---------|
| `trainer` | Trainer | Implements algorithm-specific learning from collected data |
| `exploration_env` | Environment | Environment used for collecting training data |
| `evaluation_env` | Environment | Environment used for performance evaluation |
| `exploration_data_collector` | DataCollector | Collects experience from exploration environment |
| `evaluation_data_collector` | DataCollector | Collects evaluation trajectories |
| `replay_buffer` | ReplayBuffer | Stores and samples experiences for training |

Sources: [rlkit/core/rl_algorithm.py:24-39]()

## Inheritance Structure

The `BaseRLAlgorithm` is the root of an inheritance hierarchy that supports different reinforcement learning paradigms:

```mermaid
classDiagram
    BaseRLAlgorithm <|-- OnlineRLAlgorithm
    BaseRLAlgorithm <|-- BatchRLAlgorithm
    OnlineRLAlgorithm <|-- TorchOnlineRLAlgorithm
    BatchRLAlgorithm <|-- TorchBatchRLAlgorithm
    
    class BaseRLAlgorithm {
        +trainer
        +exploration_env
        +evaluation_env
        +exploration_data_collector
        +evaluation_data_collector
        +replay_buffer
        +train()
        +_train()*
        +_begin_epoch()
        +_end_epoch()
        +_get_snapshot()
        +_log_stats()
        +training_mode()*
    }
    
    class OnlineRLAlgorithm {
        +_train()
    }
    
    class BatchRLAlgorithm {
        +offline_rl
        +_train()
    }
    
    class TorchOnlineRLAlgorithm {
        +to(device)
        +training_mode(mode)
    }
    
    class TorchBatchRLAlgorithm {
        +to(device)
        +training_mode(mode)
    }
```

Sources: [rlkit/core/rl_algorithm.py:24-150](), [rlkit/torch/torch_rl_algorithm.py:13-30]()

## Training Process Flow

The `BaseRLAlgorithm` defines the high-level training structure which specific algorithm implementations customize:

```mermaid
flowchart TD
    Start["train(start_epoch)"] --> Train["_train()"]
    
    subgraph "Each Training Epoch"
        Begin["_begin_epoch(epoch)"] --> AlgoTrain["Algorithm-specific Training"]
        AlgoTrain --> End["_end_epoch(epoch)"]
        End --> Snapshot["_get_snapshot()"]
        Snapshot --> Log["_log_stats(epoch)"]
        Log --> EndComp["Call end_epoch on all components"]
        EndComp --> PostFunc["Execute post_epoch_funcs"]
    end
    
    Train --> Begin
    PostFunc --> NextEpoch["Next Epoch"]
    NextEpoch --> Begin
```

Sources: [rlkit/core/rl_algorithm.py:44-70]()

## Key Methods

### Constructor

The constructor initializes all necessary components for the RL algorithm:

```python
def __init__(
        self,
        trainer,
        exploration_env,
        evaluation_env,
        exploration_data_collector: DataCollector,
        evaluation_data_collector: DataCollector,
        replay_buffer: ReplayBuffer,
):
```

Sources: [rlkit/core/rl_algorithm.py:24-39]()

### Training Entry Point

```python
def train(self, start_epoch=0):
    self._start_epoch = start_epoch
    self._train()
```

The `train` method serves as the entry point for training, which then calls the algorithm-specific `_train` implementation.

Sources: [rlkit/core/rl_algorithm.py:44-46]()

### Abstract Methods

The `BaseRLAlgorithm` defines abstract methods that subclasses must implement:

| Method | Purpose |
|--------|---------|
| `_train` | Implement the core training loop logic |
| `training_mode` | Set models to training or evaluation mode |

Sources: [rlkit/core/rl_algorithm.py:48-52](), [rlkit/core/rl_algorithm.py:143-150]()

### Data Management and Logging

The base algorithm includes comprehensive data management and logging functionality:

```python
def _end_epoch(self, epoch):
    snapshot = self._get_snapshot()
    logger.save_itr_params(epoch, snapshot)
    gt.stamp('saving')
    self._log_stats(epoch)
    
    self.expl_data_collector.end_epoch(epoch)
    self.eval_data_collector.end_epoch(epoch)
    self.replay_buffer.end_epoch(epoch)
    self.trainer.end_epoch(epoch)
    
    for post_epoch_func in self.post_epoch_funcs:
        post_epoch_func(self, epoch)
```

Sources: [rlkit/core/rl_algorithm.py:54-69]()

The `_log_stats` method records diagnostics from all components:

```python
def _log_stats(self, epoch):
    logger.log("Epoch {} finished".format(epoch), with_timestamp=True)
    logger.record_dict({"epoch": epoch})
    
    # Log diagnostics from replay buffer, trainer, exploration and evaluation
    # ... (code omitted for brevity)
```

Sources: [rlkit/core/rl_algorithm.py:83-141]()

## Snapshotting and Checkpointing

The `_get_snapshot` method collects checkpoint data from all components:

```python
def _get_snapshot(self):
    snapshot = {}
    for k, v in self.trainer.get_snapshot().items():
        snapshot['trainer/' + k] = v
    for k, v in self.expl_data_collector.get_snapshot().items():
        snapshot['exploration/' + k] = v
    # ... (more components)
    return snapshot
```

This snapshot is used for checkpointing the training state, enabling resumption of training from saved checkpoints.

Sources: [rlkit/core/rl_algorithm.py:71-81]()

## PyTorch Integration

While `BaseRLAlgorithm` is framework-agnostic, RLkit provides PyTorch-specific implementations through `TorchOnlineRLAlgorithm` and `TorchBatchRLAlgorithm`. These classes implement the abstract `training_mode` method to properly set PyTorch models' training states and add the ability to move models to specific devices:

```python
def to(self, device):
    for net in self.trainer.networks:
        net.to(device)

def training_mode(self, mode):
    for net in self.trainer.networks:
        net.train(mode)
```

Sources: [rlkit/torch/torch_rl_algorithm.py:14-30]()

## Algorithm Extension Pattern

To create a new RL algorithm in RLkit, developers typically:

1. Choose whether it's an online or batch algorithm and extend the appropriate base class
2. Implement the abstract `_train` method with algorithm-specific training logic
3. Create a specialized trainer that implements the actual learning updates
4. Optionally, add algorithm-specific logging and diagnostics

This modular design makes it straightforward to implement new algorithms while leveraging the framework's existing infrastructure for data collection, logging, and evaluation.

Sources: [rlkit/core/rl_algorithm.py:24-150](), [rlkit/torch/torch_rl_algorithm.py:13-30]()

---

# Page: Online RL Algorithms

# Online RL Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlkit/core/online_rl_algorithm.py](rlkit/core/online_rl_algorithm.py)
- [rlkit/samplers/data_collector/__init__.py](rlkit/samplers/data_collector/__init__.py)
- [rlkit/samplers/data_collector/base.py](rlkit/samplers/data_collector/base.py)
- [rlkit/samplers/data_collector/path_collector.py](rlkit/samplers/data_collector/path_collector.py)
- [rlkit/samplers/data_collector/step_collector.py](rlkit/samplers/data_collector/step_collector.py)

</details>



## Purpose and Scope

This page documents the online reinforcement learning (RL) algorithm framework in RLkit. Online RL algorithms learn from direct interaction with the environment by continuously collecting new data and updating the policy. This contrasts with batch RL algorithms (see [Batch RL Algorithms](#2.3)), which learn from fixed offline datasets or mixed offline-online approaches.

The online RL algorithm framework provides the core training loop that handles data collection, policy training, and evaluation, with appropriate abstractions for implementing various online RL algorithms such as SAC, TD3, and DQN.

## Architecture Overview

Online RL algorithms in RLkit are implemented through the `OnlineRLAlgorithm` class, which inherits from `BaseRLAlgorithm`. The architecture integrates several key components that work together during the training process.

```mermaid
classDiagram
    BaseRLAlgorithm <|-- OnlineRLAlgorithm
    
    class OnlineRLAlgorithm {
        +exploration_data_collector: StepCollector
        +evaluation_data_collector: PathCollector
        +replay_buffer: ReplayBuffer
        +trainer
        +exploration_env
        +evaluation_env
        +batch_size
        +max_path_length
        +num_epochs
        +num_eval_steps_per_epoch
        +num_expl_steps_per_train_loop
        +num_trains_per_train_loop
        +num_train_loops_per_epoch
        +min_num_steps_before_training
        +_train()
    }
    
    OnlineRLAlgorithm --> StepCollector: "collects exploration data"
    OnlineRLAlgorithm --> PathCollector: "collects evaluation data"
    OnlineRLAlgorithm --> ReplayBuffer: "stores experiences"
    
    class StepCollector {
        +collect_new_steps()
        +get_epoch_paths()
        +end_epoch()
    }
    
    class PathCollector {
        +collect_new_paths()
        +get_epoch_paths()
        +end_epoch()
    }
    
    class ReplayBuffer {
        +add_paths()
        +random_batch()
    }
```

Sources: [rlkit/core/online_rl_algorithm.py:12-47](). [rlkit/samplers/data_collector/base.py:4-38]()

## OnlineRLAlgorithm Class

The `OnlineRLAlgorithm` class implements the training loop for online RL algorithms. It requires the following key components:

1. **Trainer**: Implements the specific algorithm update rules (e.g., SAC, TD3)
2. **Environments**: Separate environments for exploration and evaluation
3. **Data Collectors**: Mechanisms for collecting data from the environment
   - `exploration_data_collector`: A `StepCollector` that collects individual steps during exploration
   - `evaluation_data_collector`: A `PathCollector` that collects complete trajectories for evaluation
4. **Replay Buffer**: Stores collected experiences for off-policy learning

### Constructor Parameters

The `OnlineRLAlgorithm` constructor accepts several parameters that control the training process:

| Parameter | Description |
|-----------|-------------|
| `batch_size` | Size of batches used for training updates |
| `max_path_length` | Maximum length of paths/trajectories |
| `num_epochs` | Number of training epochs to run |
| `num_eval_steps_per_epoch` | Number of steps to collect for evaluation per epoch |
| `num_expl_steps_per_train_loop` | Number of exploration steps per training loop |
| `num_trains_per_train_loop` | Number of training updates per training loop |
| `num_train_loops_per_epoch` | Number of training loops per epoch |
| `min_num_steps_before_training` | Minimum number of steps to collect before starting training |

Sources: [rlkit/core/online_rl_algorithm.py:12-49]()

## Training Loop

The training loop is implemented in the `_train()` method of `OnlineRLAlgorithm`. The loop follows a specific sequence of operations:

```mermaid
flowchart TD
    subgraph "Initial Exploration"
        A["Start Training"] --> B{"min_num_steps_before_training > 0?"}
        B -- "Yes" --> C["Collect initial exploration data"]
        C --> D["Add to replay buffer"]
        B -- "No" --> E["Skip initial exploration"]
        D --> F["Start epochs"]
        E --> F
    end
    
    subgraph "For Each Epoch"
        F --> G["Collect evaluation data"]
        G --> H["Start training loops"]
        
        subgraph "For Each Training Loop"
            H --> I["For each exploration step"]
            I --> J["Collect one exploration step"]
            J --> K["Train policy multiple times"]
            K --> I
            I -- "Done" --> L["End training loop"]
        end
        
        L --> M["Add exploration paths to replay buffer"]
        M --> N["End epoch"]
        N --> G
    end
    
    N -- "All epochs completed" --> O["End training"]
```

Key aspects of the training loop:

1. **Initial Data Collection**: Before training begins, the algorithm can optionally collect a minimum number of steps to fill the replay buffer.

2. **Evaluation Phase**: At the beginning of each epoch, the algorithm collects evaluation data using the evaluation data collector.

3. **Exploration-Training Loop**: For each training loop:
   - Collect new environment steps using the exploration data collector
   - Sample batches from the replay buffer and update the policy
   - The ratio of training updates to exploration steps is determined by `num_trains_per_train_loop / num_expl_steps_per_train_loop`

4. **Data Storage**: At the end of each epoch, all collected exploration paths are added to the replay buffer.

Sources: [rlkit/core/online_rl_algorithm.py:50-97]()

## Data Collection

Data collection is a critical component of online RL algorithms. RLkit provides two main types of data collectors:

### StepCollector

Used for exploration, the `StepCollector` collects individual environment steps and builds trajectories incrementally. This allows for more fine-grained control over the exploration process.

Key implementations include:
- `MdpStepCollector`: For standard MDP environments
- `GoalConditionedStepCollector`: For goal-conditioned environments
- `ObsDictStepCollector`: For environments with dictionary observations

```mermaid
classDiagram
    StepCollector <|-- MdpStepCollector
    StepCollector <|-- GoalConditionedStepCollector
    StepCollector <|-- ObsDictStepCollector
    
    class StepCollector {
        <<abstract>>
        +collect_new_steps()
        +get_epoch_paths()
        +end_epoch()
    }
    
    class MdpStepCollector {
        +env
        +policy
        +_current_path_builder: PathBuilder
        +collect_one_step()
        +_start_new_rollout()
        +_handle_rollout_ending()
    }
    
    class GoalConditionedStepCollector {
        +observation_key
        +desired_goal_key
    }
    
    class ObsDictStepCollector {
        +observation_key
    }
```

The `collect_one_step` method performs the following operations:
1. Gets action from policy based on current observation
2. Takes a step in the environment
3. Adds the step data to the current path builder
4. Checks if the trajectory is complete (terminal state or max length reached)
5. If complete, handles the rollout ending; otherwise, updates the current observation

Sources: [rlkit/samplers/data_collector/step_collector.py:10-121](). [rlkit/samplers/data_collector/step_collector.py:123-250](). [rlkit/samplers/data_collector/step_collector.py:253-374]()

### PathCollector

Used for evaluation, the `PathCollector` collects complete trajectories/paths. This is useful for evaluation, where we want to assess the policy's performance over complete episodes.

Key implementations include:
- `MdpPathCollector`: For standard MDP environments
- `GoalConditionedPathCollector`: For goal-conditioned environments  
- `ObsDictPathCollector`: For environments with dictionary observations
- `VAEWrappedEnvPathCollector`: For environments wrapped with a VAE

```mermaid
classDiagram
    PathCollector <|-- MdpPathCollector
    MdpPathCollector <|-- GoalConditionedPathCollector
    MdpPathCollector <|-- ObsDictPathCollector
    GoalConditionedPathCollector <|-- VAEWrappedEnvPathCollector
    
    class PathCollector {
        <<abstract>>
        +collect_new_paths()
        +get_epoch_paths()
        +end_epoch()
    }
    
    class MdpPathCollector {
        +env
        +policy
        +_rollout_fn
        +collect_new_paths()
        +get_epoch_paths()
    }
    
    class GoalConditionedPathCollector {
        +observation_key
        +desired_goal_key
        +goal_sampling_mode
    }
    
    class ObsDictPathCollector {
        +observation_key
    }
    
    class VAEWrappedEnvPathCollector {
        +decode_goals
    }
```

The `collect_new_paths` method performs the following operations:
1. Collects complete paths until the requested number of steps is reached
2. Uses a rollout function that:
   - Resets the environment
   - Runs the policy until termination or max path length
   - Returns the complete path
3. Stores the collected paths

Sources: [rlkit/samplers/data_collector/path_collector.py:11-96](). [rlkit/samplers/data_collector/path_collector.py:99-130](). [rlkit/samplers/data_collector/path_collector.py:133-155](). [rlkit/samplers/data_collector/path_collector.py:158-172]()

## Example Data Flow

The following diagram illustrates the data flow during the training process of an online RL algorithm:

```mermaid
flowchart TD
    subgraph "Environment"
        env["Environment"]
    end
    
    subgraph "Data Collection"
        expl["exploration_data_collector: StepCollector"]
        eval["evaluation_data_collector: PathCollector"]
    end
    
    subgraph "Storage"
        buffer["replay_buffer: ReplayBuffer"]
    end
    
    subgraph "Training"
        trainer["trainer"]
        policy["policy"]
    end
    
    env -- "observations, rewards, terminals" --> expl
    env -- "observations, rewards, terminals" --> eval
    
    expl -- "actions" --> env
    eval -- "actions" --> env
    
    policy -- "used by" --> expl
    policy -- "used by" --> eval
    
    expl -- "paths" --> buffer
    buffer -- "random_batch(batch_size)" --> trainer
    trainer -- "updates" --> policy
```

Sources: [rlkit/core/online_rl_algorithm.py:50-97](). [rlkit/samplers/data_collector/step_collector.py:67-98](). [rlkit/samplers/data_collector/path_collector.py:37-69]()

## Using Online RL Algorithms

To implement a specific online RL algorithm, you typically need to:

1. Create a trainer that implements the specific algorithm's update rules
2. Set up appropriate environments for exploration and evaluation
3. Configure data collectors for exploration and evaluation
4. Set up a replay buffer appropriate for the task
5. Instantiate the `OnlineRLAlgorithm` with these components and appropriate hyperparameters
6. Call the `train()` method to begin training

The modular design allows for easy implementation of various online RL algorithms including SAC, TD3, and DQN, with different environment types (standard MDPs, goal-conditioned environments, etc.) and observation spaces (vector observations, dictionary observations, etc.).

## Summary

The online RL algorithm framework in RLkit provides a flexible structure for implementing and experimenting with different online RL algorithms. The framework handles the common aspects of online RL, such as data collection, storage, and the training loop, allowing algorithm developers to focus on the specific aspects of their algorithms.

Key features of the framework include:
- Separation of exploration and evaluation
- Support for different types of environments and observation spaces
- Flexible data collection mechanisms
- Integration with the replay buffer for off-policy learning
- A structured training loop that can be customized for different algorithms

---

# Page: Batch RL Algorithms

# Batch RL Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/iql/antmaze_finetune.py](examples/iql/antmaze_finetune.py)
- [rlkit/core/batch_rl_algorithm.py](rlkit/core/batch_rl_algorithm.py)
- [rlkit/demos/source/hdf5_path_loader.py](rlkit/demos/source/hdf5_path_loader.py)
- [rlkit/launchers/experiments/awac/finetune_rl.py](rlkit/launchers/experiments/awac/finetune_rl.py)
- [rlkit/util/hyperparameter.py](rlkit/util/hyperparameter.py)

</details>



## Overview

Batch Reinforcement Learning (Batch RL) refers to a class of RL algorithms that can learn from fixed datasets of previously collected experience, in contrast to online RL algorithms that primarily learn through direct environment interaction. RLkit's implementation of Batch RL algorithms provides a flexible framework for both purely offline learning and mixed offline-online learning scenarios.

For information about online RL algorithms that learn primarily through environment interaction, see [Online RL Algorithms](#2.2).

## Core Architecture

The `BatchRLAlgorithm` class serves as the foundational implementation for all batch RL algorithms in RLkit. This class extends the `BaseRLAlgorithm` class with functionality specific to batch/offline learning.

### BatchRLAlgorithm Class

The `BatchRLAlgorithm` class provides the framework for:

1. Pure offline learning from fixed datasets
2. Mixed offline-online learning, where an algorithm first trains on offline data and then fine-tunes with online interaction
3. Controlled transitions between offline and online phases

The key feature that distinguishes `BatchRLAlgorithm` from other algorithm types is its ability to train on fixed datasets without requiring environment interaction, as well as its explicit support for mixed offline-online learning.

```mermaid
classDiagram
    BaseRLAlgorithm <|-- BatchRLAlgorithm
    BatchRLAlgorithm <|-- TorchBatchRLAlgorithm
    
    class BaseRLAlgorithm {
        +trainer
        +exploration_env
        +evaluation_env
        +exploration_data_collector
        +evaluation_data_collector
        +replay_buffer
        +train()
    }
    
    class BatchRLAlgorithm {
        +batch_size
        +max_path_length
        +num_epochs
        +num_eval_steps_per_epoch
        +num_expl_steps_per_train_loop
        +num_trains_per_train_loop
        +num_train_loops_per_epoch
        +min_num_steps_before_training
        +offline_rl
        +_start_epoch
        +train()
        +_train()
    }
    
    class TorchBatchRLAlgorithm {
        +PyTorch implementation
        +to(device)
    }
```

Sources: [rlkit/core/batch_rl_algorithm.py:9-93]()

## Offline and Online Phases

A distinctive feature of the `BatchRLAlgorithm` implementation is its support for distinct offline and online training phases. The training process is divided into epochs, with:

- **Negative epochs**: Offline learning phase (training only on pre-collected data)
- **Positive epochs**: Online learning phase (collecting new data while training)

This is controlled by the `start_epoch` parameter, which can be set to a negative value to begin with offline training before transitioning to online learning.

```mermaid
flowchart TD
    subgraph "BatchRLAlgorithm Training Flow"
        start["Initialize Algorithm"] --> epoch_loop["Loop through epochs\n(start_epoch to num_epochs)"]
        epoch_loop --> check_offline{"Is epoch < 0?"}
        check_offline --> |Yes| set_offline["Set offline_rl = True"]
        check_offline --> |No| set_online["Set offline_rl = False"]
        
        set_offline --> train_step["Execute Training Step"]
        set_online --> train_step
        
        train_step --> collect_eval["Collect Evaluation Data"]
        collect_eval --> train_loop["For each train loop in epoch:"]
        
        train_loop --> collect_expl["Collect Exploration Data"]
        collect_expl --> check_offline2{"Is offline_rl?"}
        
        check_offline2 --> |No| add_buffer["Add new data to\nreplay buffer"]
        check_offline2 --> |Yes| skip_add["Skip adding\nnew data"]
        
        add_buffer --> train["Train on batches from\nreplay buffer"]
        skip_add --> train
        
        train --> next_loop["Next train loop\nor epoch"]
        next_loop --> |More loops| train_loop
        next_loop --> |More epochs| epoch_loop
        next_loop --> |Done| end["End Training"]
    end
```

Sources: [rlkit/core/batch_rl_algorithm.py:46-55](), [rlkit/core/batch_rl_algorithm.py:57-92]()

## Key Implementation Details

### Initialization Parameters

The `BatchRLAlgorithm` accepts several parameters that configure its behavior:

| Parameter | Description |
|-----------|-------------|
| `trainer` | The training algorithm (e.g., AWAC, IQL) |
| `exploration_env` | Environment for collecting exploration data |
| `evaluation_env` | Environment for evaluation |
| `exploration_data_collector` | Collects exploration trajectories |
| `evaluation_data_collector` | Collects evaluation trajectories |
| `replay_buffer` | Buffer storing experience for training |
| `batch_size` | Number of samples per batch during training |
| `max_path_length` | Maximum length of collected trajectories |
| `num_epochs` | Total number of training epochs |
| `num_eval_steps_per_epoch` | Evaluation steps per epoch |
| `num_expl_steps_per_train_loop` | Exploration steps per training loop |
| `num_trains_per_train_loop` | Training iterations per loop |
| `num_train_loops_per_epoch` | Training loops per epoch |
| `min_num_steps_before_training` | Initial exploration steps before training |
| `start_epoch` | Starting epoch (negative for offline phases) |

Sources: [rlkit/core/batch_rl_algorithm.py:10-26]()

### Training Process

The core training process (`_train` method) follows this pattern:

1. Initially collect exploration data if needed
2. Collect evaluation data to monitor performance
3. For each training loop in the epoch:
   - Collect new exploration trajectories
   - Add new trajectories to the replay buffer (only in online mode)
   - Run multiple training steps on batches from the replay buffer

During offline phases (`offline_rl = True`), new exploration data is still collected for evaluation purposes but is not added to the replay buffer, ensuring that training only happens on the pre-loaded offline data.

Sources: [rlkit/core/batch_rl_algorithm.py:57-92]()

## Data Management

Batch RL algorithms rely heavily on properly managed data, especially when dealing with pre-collected datasets.

```mermaid
flowchart TD
    subgraph "Batch RL Data Management"
        offline_data["Offline Datasets\n(HDF5, NumPy, etc.)"]
        path_loader["HDF5PathLoader"]
        replay_buffer["ReplayBuffer"]
        demo_buffer["Demo Buffers\n(Train/Test)"]
        algorithm["BatchRLAlgorithm"]
        
        offline_data --> path_loader
        path_loader --> |"load_demos()"| replay_buffer
        path_loader --> |"Optional"| demo_buffer
        replay_buffer --> |"random_batch(batch_size)"| algorithm
        demo_buffer --> |"For BC pretraining"| algorithm
    end
```

Sources: [rlkit/demos/source/hdf5_path_loader.py:27-44](), [rlkit/demos/source/hdf5_path_loader.py:45-106]()

### Loading Offline Data

RLkit provides utilities for loading offline datasets into replay buffers:

1. `HDF5PathLoader`: Loads data from HDF5 files into replay buffers
2. The `load_demos` method transfers data from external datasets into the algorithm's replay buffer

This process typically includes:
- Loading observations, actions, rewards, next observations, and terminals
- Optional data preprocessing (e.g., reward normalization)
- Splitting data into training and testing sets

Sources: [rlkit/launchers/experiments/awac/finetune_rl.py:422-447](), [rlkit/demos/source/hdf5_path_loader.py:99-106]()

## Implemented Batch RL Algorithms

RLkit implements several state-of-the-art batch RL algorithms that extend the `BatchRLAlgorithm` class:

### Advantage Weighted Actor-Critic (AWAC)

AWAC is a batch RL algorithm that uses a weighted maximum likelihood approach for policy improvement. It's especially effective for finetuning from demonstrations.

Key features:
- Uses advantage weighted regression for policy learning
- Effectively combines offline data with online finetuning
- Handles suboptimal demonstration data

Sources: [rlkit/launchers/experiments/awac/finetune_rl.py:368-378](), [rlkit/launchers/experiments/awac/finetune_rl.py:384-393]()

### Implicit Q-Learning (IQL)

IQL is an offline RL algorithm that learns a value function and extracts a policy without direct policy updates on the offline data.

Key features:
- Learns conservative Q-functions from offline data
- Extracts policy using advantage-weighted regression
- Configurable with parameters like `beta` (temperature) and `quantile` (for value learning)

Sources: [examples/iql/antmaze_finetune.py:44-60]()

## Usage Examples

### Basic Configuration

A typical setup for a batch RL algorithm involves:

1. Creating environments
2. Initializing networks (policy, Q-functions)
3. Setting up replay buffers
4. Configuring the trainer and algorithm
5. Loading offline data
6. Running the training process

```python
# Example configuration pattern
algorithm = TorchBatchRLAlgorithm(
    trainer=trainer,                                # Algorithm-specific trainer
    exploration_env=expl_env,                       # Environment for exploration
    evaluation_env=eval_env,                        # Environment for evaluation
    exploration_data_collector=expl_path_collector, # Collects exploration data
    evaluation_data_collector=eval_path_collector,  # Collects evaluation data
    replay_buffer=replay_buffer,                    # Stores experience
    max_path_length=variant['max_path_length'],     # Max trajectory length
    batch_size=256,                                 # Training batch size
    start_epoch=-100,                               # Start with offline training
    num_epochs=500,                                 # Total training epochs
    num_eval_steps_per_epoch=1000,                  # Evaluation steps per epoch
    num_expl_steps_per_train_loop=1000,             # Exploration steps per loop
    num_trains_per_train_loop=1000,                 # Training iterations per loop
)
```

Sources: [examples/iql/antmaze_finetune.py:17-77](), [rlkit/launchers/experiments/awac/finetune_rl.py:384-393]()

### Configuring Offline and Online Phases

The balance between offline and online training is controlled primarily through:

1. `start_epoch`: Negative value indicates starting with offline training
2. `num_epochs`: Total number of training epochs (offline + online)

For example, a configuration with `start_epoch=-100` and `num_epochs=500` would train offline for 100 epochs and then online for 400 epochs.

Sources: [examples/iql/antmaze_finetune.py:18-21](), [rlkit/launchers/experiments/awac/finetune_rl.py:183-191]()

## Common Use Cases

Batch RL algorithms in RLkit are particularly useful for:

1. **Learning from demonstrations**: Using expert demonstrations to initialize or guide policy learning
2. **Offline pre-training followed by online fine-tuning**: Learning basic behaviors from offline data before refining with online interaction
3. **Learning from fixed datasets when online interaction is expensive/dangerous**: In robotics or other domains where data collection is costly
4. **Incorporating previously collected data**: Utilizing historical data along with new interactions

Sources: [rlkit/launchers/experiments/awac/finetune_rl.py:432-447]()

## Summary

The Batch RL implementation in RLkit provides a flexible framework for algorithms that can learn from fixed datasets, with or without additional online interaction. The architecture supports various offline and online training patterns, diverse data loading mechanisms, and different batch RL algorithms including AWAC and IQL.

The clear separation between offline and online training phases makes it straightforward to develop and experiment with hybrid algorithms that leverage both pre-collected data and online interaction.

---

# Page: Logging and Evaluation

# Logging and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/her/her_sac_gym_fetch_reach.py](examples/her/her_sac_gym_fetch_reach.py)
- [rlkit/core/__init__.py](rlkit/core/__init__.py)
- [rlkit/core/eval_util.py](rlkit/core/eval_util.py)
- [rlkit/core/logging.py](rlkit/core/logging.py)
- [rlkit/pythonplusplus.py](rlkit/pythonplusplus.py)

</details>



This page documents the logging and evaluation components in RLkit, which are essential for tracking experiment progress, saving model checkpoints, and analyzing agent performance. These systems provide standardized methods for collecting, recording, and analyzing metrics throughout the reinforcement learning training process.

For information about experiment management and launchers, see [Experiment Management](#7) and [Launcher Utilities](#7.1).

## 1. Logging System Overview

RLkit's logging system is built around a central `Logger` class that manages various outputs (text logs, CSV files, model snapshots) and provides a consistent interface for recording metrics. The logging system is based on rllab's logger implementation and extends it with additional functionality.

```mermaid
flowchart TD
    subgraph "Logging System"
        logger["logger (singleton)"] --> Logger["Logger Class"]
        Logger --> TextOut["Text Outputs"]
        Logger --> TabOut["Tabular Outputs (CSV)"]
        Logger --> SnapDir["Snapshot Directory"]
        
        TextOut --> LogFiles["Log Files (.txt)"]
        TabOut --> CSVFiles["CSV Files (.csv)"]
        SnapDir --> Models["Model Checkpoints (.pkl)"]
        SnapDir --> ExtraData["Extra Data (.pkl/.cpkl)"]
    end

    subgraph "API Methods"
        logMethod["log()"] --> Logger
        recordTab["record_tabular()"] --> Logger
        recordDict["record_dict()"] --> Logger
        dumpTab["dump_tabular()"] --> Logger
        saveParams["save_itr_params()"] --> Logger
        saveExtra["save_extra_data()"] --> Logger
    end
```

Sources: [rlkit/core/logging.py:83-337](), [rlkit/core/__init__.py:1-7]()

## 2. Logger Class

The `Logger` class is the central component responsible for handling all logging operations. It's implemented as a singleton instance, accessible via `logger` imported from `rlkit.core.logging`.

### 2.1 Core Features

- **Text logging**: Write timestamped messages to log files
- **Tabular data recording**: Store metrics in tabular format
- **Model snapshots**: Save trained models at specified intervals
- **Prefix management**: Organize logs with hierarchical prefixes
- **Multiple output destinations**: Log to console, files, and CSV simultaneously

### 2.2 Key Methods

| Method | Purpose |
|--------|---------|
| `log(s, with_prefix=True, with_timestamp=True)` | Log a message with optional prefix and timestamp |
| `record_tabular(key, val)` | Record a key-value pair for tabular data |
| `record_dict(d, prefix=None)` | Record all key-value pairs from a dictionary |
| `dump_tabular()` | Write all recorded tabular data to outputs |
| `save_itr_params(itr, params)` | Save model parameters at a specific iteration |
| `save_extra_data(data, file_name, mode)` | Save additional data to files |
| `set_snapshot_dir(dir_name)` | Set directory for saving model snapshots |
| `set_snapshot_mode(mode)` | Set snapshot mode (`all`, `last`, `gap`, etc.) |

Sources: [rlkit/core/logging.py:83-337]()

### 2.3 Snapshot Modes

The logger supports different snapshot modes for saving model parameters:

- **all**: Save parameters at every logged iteration
- **last**: Only keep the most recent parameters
- **gap**: Save parameters every `snapshot_gap` iterations
- **gap_and_last**: Combination of gap and last modes
- **none**: Don't save any parameters

```mermaid
flowchart LR
    subgraph "save_itr_params(itr, params)"
        check["Check snapshot_mode"]
        check --> all["mode = 'all'"]
        check --> last["mode = 'last'"]
        check --> gap["mode = 'gap'"]
        check --> gapLast["mode = 'gap_and_last'"]
        check --> none["mode = 'none'"]
        
        all --> saveAll["Save as itr_N.pkl"]
        last --> saveLast["Save as params.pkl\n(overwrite previous)"]
        gap --> checkGap["itr % snapshot_gap == 0?"]
        gapLast --> checkGap2["itr % snapshot_gap == 0?"]
        gapLast --> saveLast2["Save as params.pkl"]
        
        checkGap --> |Yes| saveGap["Save as itr_N.pkl"]
        checkGap2 --> |Yes| saveGap2["Save as itr_N.pkl"]
    end
```

Sources: [rlkit/core/logging.py:313-335]()

## 3. Evaluation Utilities

RLkit provides utilities for evaluating agent performance by analyzing trajectories (paths) collected during training and evaluation. These utilities extract relevant statistics from paths and format them for logging.

### 3.1 Path Analysis Functions

```mermaid
flowchart TD
    paths["Collected Paths\n(trajectories)"] --> getInfo["get_generic_path_information()"]
    getInfo --> stats["Statistics OrderedDict"]
    
    subgraph "Computed Statistics"
        rewards["Rewards (mean, std, min, max)"]
        returns["Returns (mean, std, min, max)"]
        actions["Actions (mean, std, min, max)"]
        envInfo["Environment Info Stats"]
        agentInfo["Agent Info Stats"]
        numPaths["Number of Paths"]
        avgReturns["Average Returns"]
    end
    
    stats --> rewards
    stats --> returns
    stats --> actions
    stats --> envInfo
    stats --> agentInfo
    stats --> numPaths
    stats --> avgReturns
```

Sources: [rlkit/core/eval_util.py:1-116]()

### 3.2 Key Evaluation Functions

The main evaluation utilities are:

- **`get_generic_path_information(paths, stat_prefix='')`**: Extracts statistics from a list of paths
- **`get_average_returns(paths)`**: Calculates the average return across paths
- **`create_stats_ordered_dict(name, data, stat_prefix=None, ...)`**: Creates an OrderedDict with statistics (mean, std, min, max) about data

### 3.3 Data Conversion Utilities

RLkit includes utilities for converting between different data formats, which are particularly useful during evaluation:

- **`list_of_dicts__to__dict_of_lists(lst)`**: Converts a list of dictionaries to a dictionary of lists
- **`dict_of_list__to__list_of_dicts(dict, n_items)`**: Converts a dictionary of lists to a list of dictionaries

Sources: [rlkit/pythonplusplus.py:124-168]()

## 4. Integration with RL Algorithms

The logging and evaluation systems are integrated into the core algorithm classes in RLkit. Here's how they're typically used in the training loop:

```mermaid
flowchart TD
    subgraph "BaseRLAlgorithm"
        train["train()"] --> _train["_train()"]
        _train --> collect["Collect new data"]
        collect --> trainStep["Training step"]
        trainStep --> eval["Evaluation step"]
        eval --> logStats["Log statistics"]
        logStats --> saveSnapshot["Save snapshots"]
    end
    
    subgraph "Logging Flow"
        logStats --> recordTab["record_tabular(key, val)"]
        recordTab --> recordDict["record_dict(stats)"]
        recordDict --> dumpTab["dump_tabular()"]
        saveSnapshot --> saveItr["save_itr_params(itr, params)"]
    end
    
    subgraph "Evaluation Flow"
        eval --> collectPaths["Collect evaluation paths"]
        collectPaths --> pathInfo["get_generic_path_information(paths)"]
        pathInfo --> evalStats["Evaluation statistics"]
        evalStats --> logStats
    end
```

Sources: [rlkit/core/eval_util.py:13-64](), [rlkit/core/logging.py:173-307]()

## 5. Practical Example

Here's how logging and evaluation are typically used in an experiment:

```mermaid
flowchart TD
    setup["setup_logger()\nSetup experiment directory"] --> exp["experiment(variant)"]
    exp --> torchAlgo["TorchBatchRLAlgorithm"]
    torchAlgo --> train["algorithm.train()"]
    
    train --> epoch["For each epoch"]
    epoch --> collect["Collect exploration data"]
    collect --> trainIterations["Perform training iterations"]
    trainIterations --> evaluate["Collect evaluation data"]
    evaluate --> getStats["Extract statistics"]
    getStats --> logStats["Log statistics"]
    logStats --> saveParams["Save parameters"]
    saveParams --> nextEpoch["Next epoch"]
```

Sources: [examples/her/her_sac_gym_fetch_reach.py:1-129]()

## 6. Usage Guide

### 6.1 Basic Logging

```python
from rlkit.core import logger

# Setup
logger.set_snapshot_dir('/path/to/experiment')
logger.set_snapshot_mode('gap_and_last')
logger.set_snapshot_gap(10)

# Text logging
logger.log("Starting experiment")

# Record metrics
logger.record_tabular("Epoch", epoch)
logger.record_tabular("AverageReturn", avg_return)
logger.record_tabular("PolicyLoss", policy_loss)
logger.record_tabular("QFunctionLoss", qf_loss)

# Record multiple metrics from a dictionary
stats = get_generic_path_information(paths)
logger.record_dict(stats, prefix="Evaluation/")

# Write to outputs
logger.dump_tabular()

# Save model parameters
logger.save_itr_params(epoch, {
    'qf1': qf1,
    'qf2': qf2,
    'policy': policy,
})
```

### 6.2 Prefixes and Context Managers

RLkit provides context managers to organize related logs:

```python
# Group related metrics with prefix
with logger.tabular_prefix("Training/"):
    logger.record_tabular("Loss", loss)
    logger.record_tabular("Accuracy", accuracy)

# For text logs
with logger.prefix("Evaluation: "):
    logger.log("Starting evaluation phase")
```

### 6.3 Saving Additional Data

To save data beyond model parameters:

```python
# Save replay buffer
logger.save_extra_data(replay_buffer, 'replay_buffer.pkl')

# Save variant information
logger.log_variant('variant.json', variant)
```

## 7. Best Practices

1. **Use consistent prefixes**: Organize metrics with consistent prefixes for easier analysis
2. **Log frequently**: Record tabular data at each epoch, but avoid excessive logging
3. **Be selective with snapshots**: Use appropriate snapshot modes to balance storage and recovery needs
4. **Record raw data**: When possible, save raw data for detailed post-experiment analysis
5. **Use descriptive keys**: Make metric names descriptive and consistent across experiments

Sources: [rlkit/core/logging.py:234-246](), [rlkit/core/logging.py:313-335]()

---

# Page: Algorithm Implementations

# Algorithm Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlkit/data_management/obs_dict_replay_buffer.py](rlkit/data_management/obs_dict_replay_buffer.py)
- [rlkit/samplers/rollout_functions.py](rlkit/samplers/rollout_functions.py)
- [rlkit/torch/her/__init__.py](rlkit/torch/her/__init__.py)
- [rlkit/torch/her/her.py](rlkit/torch/her/her.py)
- [rlkit/torch/sac/sac.py](rlkit/torch/sac/sac.py)
- [rlkit/torch/td3/td3.py](rlkit/torch/td3/td3.py)

</details>



## Purpose and Scope

This page provides an overview of the various reinforcement learning algorithms implemented in RLkit. It examines the core implementation details, architecture patterns, and interactions between different algorithm components. For information about the base framework that these algorithms build upon, see [Core Framework](#2), and for details about data collection mechanisms used by these algorithms, see [Data Collection and Management](#4).

## Algorithm Architecture Overview

RLkit implements a variety of modern reinforcement learning algorithms within a unified framework. Each algorithm follows a consistent pattern where the core learning logic is encapsulated in a `Trainer` class, which is then used by the appropriate algorithm class derived from either `OnlineRLAlgorithm` or `BatchRLAlgorithm`.

### Algorithm Implementation Architecture

The following diagram illustrates the architecture pattern used across algorithm implementations in RLkit:

```mermaid
flowchart TD
    subgraph "Framework Classes"
        BaseRLAlgo["BaseRLAlgorithm"]
        OnlineRLAlgo["OnlineRLAlgorithm"]
        BatchRLAlgo["BatchRLAlgorithm"]
        TorchTrainer["TorchTrainer<br>(Abstract Base)"]
    end
    
    subgraph "Algorithm Implementations"
        SACTrainer["SACTrainer"]
        TD3Trainer["TD3Trainer"]
        DQNTrainer["DQNTrainer"]
        HERTrainer["HERTrainer"]
        IQLTrainer["IQLTrainer"]
        
        SAC["SAC Algorithm"]
        TD3["TD3 Algorithm"]
        DQN["DQN Algorithm"]
        HER["HER + Base Algo"]
        IQL["IQL Algorithm"]
    end
    
    BaseRLAlgo --> OnlineRLAlgo
    BaseRLAlgo --> BatchRLAlgo
    TorchTrainer --> SACTrainer
    TorchTrainer --> TD3Trainer
    TorchTrainer --> DQNTrainer
    TorchTrainer --> IQLTrainer
    TorchTrainer --> HERTrainer
    
    SACTrainer -- "used by" --> SAC
    TD3Trainer -- "used by" --> TD3
    DQNTrainer -- "used by" --> DQN
    IQLTrainer -- "used by" --> IQL
    HERTrainer -- "used by" --> HER
    
    OnlineRLAlgo -- "extended by" --> SAC
    OnlineRLAlgo -- "extended by" --> TD3
    OnlineRLAlgo -- "extended by" --> DQN
    BatchRLAlgo -- "extended by" --> IQL
    
    HERTrainer -- "wraps" --> SACTrainer
```

Sources: [rlkit/torch/sac/sac.py:21-264](), [rlkit/torch/td3/td3.py:13-196](), [rlkit/torch/her/her.py:6-30]()

## Key Components and Interactions

Each algorithm in RLkit consists of several key components that interact to implement the specific learning approach:

```mermaid
flowchart TB
    subgraph "Algorithm Components"
        Networks["Neural Networks<br>(Policy, Q-functions)"]
        Trainer["Algorithm Trainer<br>(e.g., SACTrainer)"]
        ReplayBuffer["Replay Buffer"]
        DataCollector["Data Collector"]
        Env["Environment"]
    end
    
    Networks -- "optimized by" --> Trainer
    Trainer -- "samples from" --> ReplayBuffer
    DataCollector -- "collects data using" --> Networks
    DataCollector -- "interacts with" --> Env
    DataCollector -- "stores transitions in" --> ReplayBuffer
    Networks -- "used to collect data" --> DataCollector
```

Sources: [rlkit/torch/sac/sac.py:46-93](), [rlkit/torch/td3/td3.py:42-73]()

## Major Algorithm Implementations

### Soft Actor-Critic (SAC)

SAC is an off-policy maximum entropy RL algorithm that optimizes a stochastic policy with entropy regularization. It uses twin Q-functions to mitigate overestimation bias.

#### Implementation Details:

The SAC implementation consists of:

1. `SACTrainer` class:
   - Manages policy and Q-function networks
   - Performs entropy-regularized updates
   - Optionally implements automatic entropy tuning

2. Main components:
   - Policy network (with Gaussian distribution output)
   - Twin Q-functions (QF1 and QF2)
   - Target networks for stable learning

```mermaid
classDiagram
    class TorchTrainer {
        <<abstract>>
        +train_from_torch(batch)
        +networks
    }
    
    class SACTrainer {
        -policy
        -qf1, qf2
        -target_qf1, target_qf2
        -log_alpha
        +compute_loss(batch)
        +train_from_torch(batch)
        +update_target_networks()
    }
    
    class SACLosses {
        +policy_loss
        +qf1_loss
        +qf2_loss
        +alpha_loss
    }
    
    TorchTrainer <|-- SACTrainer
    SACTrainer -- SACLosses : returns
```

#### Training Flow:

1. Sample batch from replay buffer
2. Compute policy and critic losses
3. Update alpha (if automatic entropy tuning is enabled)
4. Update policy and critics
5. Soft update target networks

Key SAC parameters include:
- `discount`: Discount factor for future rewards
- `reward_scale`: Scaling factor for rewards
- `use_automatic_entropy_tuning`: Whether to adjust entropy coefficient automatically
- `target_entropy`: Target entropy for automatic tuning

Sources: [rlkit/torch/sac/sac.py:21-96](), [rlkit/torch/sac/sac.py:142-221]()

### Twin Delayed DDPG (TD3)

TD3 is an improvement over DDPG that addresses function approximation errors by using twin critics, target policy smoothing, and delayed policy updates.

#### Implementation Details:

The TD3 implementation consists of:

1. `TD3Trainer` class:
   - Manages deterministic policy and Q-function networks
   - Implements target policy smoothing through noise addition
   - Performs delayed policy updates

2. Main components:
   - Deterministic policy network
   - Twin Q-functions
   - Target networks for all three

Key TD3 parameters:
- `target_policy_noise`: Standard deviation of noise added to target actions
- `target_policy_noise_clip`: Maximum value of noise added to target actions
- `policy_and_target_update_period`: Frequency of policy updates relative to critic updates

Sources: [rlkit/torch/td3/td3.py:13-196]()

### Hindsight Experience Replay (HER)

HER is a technique for learning from sparse rewards by retroactively relabeling goals in trajectories. It works with goal-conditioned environments and policies.

#### Implementation Details:

The HER implementation in RLkit follows a wrapper pattern:

1. `HERTrainer` wraps another trainer (e.g., SACTrainer):
   - Preprocesses batches by concatenating observations and goals
   - Delegates actual training to the base trainer

2. `ObsDictRelabelingBuffer` handles goal relabeling:
   - Stores trajectories with original goals
   - During sampling, replaces goals with:
     - Goals from the same trajectory (future strategy)
     - Goals from the environment
     - Goals from other rollouts

```mermaid
flowchart TD
    subgraph "HER Components"
        HERTrainer["HERTrainer"]
        BaseTrainer["Base Trainer<br>(e.g., SACTrainer)"]
        RelabelBuffer["ObsDictRelabelingBuffer"]
        PathCollector["GoalConditionedPathCollector"]
    end
    
    HERTrainer -- "wraps" --> BaseTrainer
    HERTrainer -- "samples from" --> RelabelBuffer
    PathCollector -- "collects trajectories for" --> RelabelBuffer
    RelabelBuffer -- "relabels goals in" --> HERTrainer
```

Key aspects of HER implementation:
- Goal relabeling strategies (future, random, environment goals)
- Custom replay buffer for dictionary observations
- Special rollout functions for goal-conditioned environments

Sources: [rlkit/torch/her/her.py:6-30](), [rlkit/data_management/obs_dict_replay_buffer.py:7-178](), [rlkit/samplers/rollout_functions.py:9-43]()

### Other Algorithm Implementations

RLkit also implements several other popular RL algorithms:

| Algorithm | Key Features | Implementation Details |
|-----------|--------------|------------------------|
| DQN | Value-based learning for discrete action spaces | Uses experience replay and target networks |
| IQL | Offline RL algorithm for learning from fixed datasets | Conservative value function updates |
| Skew-Fit | State-covering goal-directed exploration | VAE-based goal generation with skewed sampling |
| PEARL | Meta-RL algorithm for fast adaptation | Context-conditioned policies with latent variables |

## Common Implementation Patterns

Across all algorithm implementations, RLkit follows several design patterns:

1. **Trainer-Algorithm Separation**: Core learning logic is in Trainer classes, while Algorithm classes handle environment interaction.

2. **Loss Computation Separation**: Most trainers separate loss computation from optimization steps, enabling reuse and cleaner code.

3. **Parameterized Constructor**: Algorithms expose hyperparameters through constructor arguments with sensible defaults.

4. **Standardized Diagnostics**: All implementations track and report the same set of statistics for consistent evaluation.

5. **Network Snapshots**: Algorithms provide methods to get snapshots of learned networks for saving and deployment.

## Customizing and Extending Algorithms

To implement a new algorithm in RLkit:

1. Create a new Trainer class that extends `TorchTrainer`
2. Implement the `train_from_torch` method to define the learning update
3. Use either `OnlineRLAlgorithm` or `BatchRLAlgorithm` as the base class
4. Optionally create custom replay buffers or data collectors if needed

For modifying existing algorithms, consider:
- Subclassing the existing Trainer class
- Overriding specific methods like `compute_loss`
- Keeping the same interface to maintain compatibility with the framework

Sources: [rlkit/torch/sac/sac.py:95-128](), [rlkit/torch/sac/sac.py:238-264](), [rlkit/torch/td3/td3.py:172-196]()

---

# Page: Soft Actor-Critic (SAC)

# Soft Actor-Critic (SAC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlkit/torch/sac/sac.py](rlkit/torch/sac/sac.py)
- [rlkit/torch/td3/td3.py](rlkit/torch/td3/td3.py)

</details>



## Overview

This page documents the implementation of Soft Actor-Critic (SAC) in RLkit. SAC is a popular off-policy reinforcement learning algorithm that maximizes both the expected return and the entropy of the policy. It's particularly effective for continuous control tasks with high-dimensional action spaces.

SAC in RLkit is implemented as an online reinforcement learning algorithm. For information about batch RL algorithms, see [Batch RL Algorithms](#2.3).

## Key Features

- Off-policy actor-critic architecture with separate policy and Q-networks
- Twin Q-networks for mitigating overestimation bias
- Automatic entropy tuning for balancing exploration and exploitation
- Soft target updates for stable learning

Sources: [rlkit/torch/sac/sac.py:21-264]()

## Architecture Overview

SAC follows an actor-critic architecture with several key components:

```mermaid
flowchart TB
    subgraph "SAC Components"
        Policy["Policy Network"]
        QF1["Q-Network 1"]
        QF2["Q-Network 2"]
        TargetQF1["Target Q-Network 1"]
        TargetQF2["Target Q-Network 2"]
        Alpha["Entropy Coefficient (α)"]
    end

    subgraph "Training Process"
        ReplayBuffer["Replay Buffer"]
        SampleBatch["Sample Batch"]
        ComputeLoss["Compute Losses"]
        UpdateNetworks["Update Networks"]
        UpdateTargets["Update Target Networks"]
    end

    ReplayBuffer --> SampleBatch
    SampleBatch --> ComputeLoss
    ComputeLoss --> UpdateNetworks
    UpdateNetworks --> UpdateTargets
    
    Policy <--> ComputeLoss
    QF1 <--> ComputeLoss
    QF2 <--> ComputeLoss
    TargetQF1 --> ComputeLoss
    TargetQF2 --> ComputeLoss
    Alpha <--> ComputeLoss
```

Sources: [rlkit/torch/sac/sac.py:21-50]()

## Implementation Details

### Core Components

The SAC implementation in RLkit centers around the `SACTrainer` class which inherits from `TorchTrainer` and `LossFunction`. This class manages:

1. **Networks**:
   - Policy network (actor)
   - Twin Q-networks (critics)
   - Target Q-networks for stable learning

2. **Optimizers**:
   - Separate optimizers for policy, Q-networks, and alpha (entropy coefficient)

3. **Hyperparameters**:
   - Discount factor
   - Reward scaling
   - Soft update coefficient
   - Learning rates
   - Target entropy for automatic tuning

Sources: [rlkit/torch/sac/sac.py:21-93]()

### Code Structure

```mermaid
classDiagram
    class TorchTrainer {
        <<interface>>
        +train_from_torch()
        +networks
    }
    class LossFunction {
        <<interface>>
        +compute_loss()
    }
    class SACTrainer {
        -policy
        -qf1
        -qf2
        -target_qf1
        -target_qf2
        -log_alpha
        -discount
        -reward_scale
        -soft_target_tau
        -use_automatic_entropy_tuning
        +train_from_torch()
        +compute_loss()
        +update_target_networks()
        +try_update_target_networks()
    }
    TorchTrainer <|-- SACTrainer
    LossFunction <|-- SACTrainer
```

Sources: [rlkit/torch/sac/sac.py:21-30](), [rlkit/torch/sac/sac.py:238-246]()

## Training Process

### Loss Calculation

SAC computes four main losses during training:

1. **Policy Loss**: Minimizes the KL-divergence between the policy and a softmax of the Q-functions
2. **Q-Function Losses**: Minimizes the Bellman error for both Q-networks
3. **Alpha Loss**: Automatically adjusts the entropy weight (when automatic tuning is enabled)

| Loss Component | Formula (in code representation) |
|----------------|----------------------------------|
| Policy Loss | `(alpha * log_pi - q_new_actions).mean()` |
| Q-Function Target | `reward_scale * rewards + (1 - terminals) * discount * target_q_values - alpha * new_log_pi` |
| Q1/Q2 Loss | MSE between Q-predictions and target |
| Alpha Loss | `-(log_alpha * (log_pi + target_entropy).detach()).mean()` |

Sources: [rlkit/torch/sac/sac.py:142-226]()

### Training Step

The training process follows these steps:

1. Sample a batch of transitions from the replay buffer
2. Compute policy, Q-function, and alpha losses
3. Update networks via backpropagation
4. Periodically update target networks with soft updates

```mermaid
flowchart TD
    A["Sample Batch from Replay Buffer"] --> B["Compute Losses"]
    B --> C["Update Alpha (if automatic tuning)"]
    C --> D["Update Policy"]
    D --> E["Update Q-Networks"]
    E --> F["Periodically Update Target Networks"]
    F --> G["Log Statistics"]
```

Sources: [rlkit/torch/sac/sac.py:95-128]()

## Key Algorithm Features

### Automatic Entropy Tuning

SAC can automatically adjust the entropy coefficient (alpha) to maintain a target level of entropy:

1. The target entropy is typically set to `-dim(action_space)`
2. Alpha is optimized to encourage the policy's entropy to match the target entropy
3. This balances exploration (high entropy) with exploitation (maximizing rewards)

```python
if self.use_automatic_entropy_tuning:
    alpha_loss = -(self.log_alpha * (log_pi + self.target_entropy).detach()).mean()
    alpha = self.log_alpha.exp()
else:
    alpha_loss = 0
    alpha = 1
```

Sources: [rlkit/torch/sac/sac.py:56-68](), [rlkit/torch/sac/sac.py:159-164]()

### Twin Q-Networks

SAC uses twin Q-networks to mitigate overestimation bias:

1. Two separate Q-networks are trained independently
2. For target value calculation, the minimum of both Q-networks is used
3. This results in more conservative Q-value estimates and more stable learning

```python
target_q_values = torch.min(
    self.target_qf1(next_obs, new_next_actions),
    self.target_qf2(next_obs, new_next_actions),
) - alpha * new_log_pi
```

Sources: [rlkit/torch/sac/sac.py:175-183]()

### Soft Target Updates

Target networks are updated using soft updates to improve training stability:

```python
def update_target_networks(self):
    ptu.soft_update_from_to(
        self.qf1, self.target_qf1, self.soft_target_tau
    )
    ptu.soft_update_from_to(
        self.qf2, self.target_qf2, self.soft_target_tau
    )
```

where `soft_target_tau` controls the update rate (typical values: 0.001-0.01).

Sources: [rlkit/torch/sac/sac.py:134-140]()

## Integration with RLkit

SAC integrates with the broader RLkit framework as follows:

```mermaid
flowchart TD
    subgraph "RLkit Framework"
        BaseRLAlgorithm["BaseRLAlgorithm"]
        OnlineAlgo["OnlineRLAlgorithm"]
        TorchOnlineRLAlgorithm["TorchOnlineRLAlgorithm"]
        TorchTrainer["TorchTrainer"]
    end
    
    subgraph "SAC Implementation"
        SACTrainer["SACTrainer"]
        PolicyNetwork["TanhGaussianPolicy\nor other policy"]
        QNetworks["Q-Networks"]
    end
    
    subgraph "Data Management"
        ReplayBuffer["ReplayBuffer"]
        PathCollector["PathCollector"]
    end
    
    BaseRLAlgorithm --> OnlineAlgo
    OnlineAlgo --> TorchOnlineRLAlgorithm
    TorchTrainer --> SACTrainer
    TorchOnlineRLAlgorithm -- "uses" --> SACTrainer
    SACTrainer -- "uses" --> PolicyNetwork
    SACTrainer -- "uses" --> QNetworks
    TorchOnlineRLAlgorithm -- "uses" --> ReplayBuffer
    TorchOnlineRLAlgorithm -- "uses" --> PathCollector
```

Sources: [rlkit/torch/sac/sac.py:21-22]()

## Comparison with TD3

SAC shares some similarities with Twin Delayed DDPG (TD3), but differs in key ways:

| Feature | SAC | TD3 |
|---------|-----|-----|
| Policy Type | Stochastic | Deterministic |
| Exploration | Entropy maximization | Noise added to actions |
| Target Policy Smoothing | None | Adds noise to target actions |
| Update Frequency | All networks each step | Policy updated less frequently |
| Entropy | Maximizes entropy | No entropy term |

Sources: [rlkit/torch/sac/sac.py:21-264](), [rlkit/torch/td3/td3.py:13-195]()

## Usage

To use SAC in RLkit, you need to:

1. Create policy and Q-networks
2. Initialize an `SACTrainer` with these networks
3. Set up environment, replay buffer, and data collectors
4. Create a training algorithm (typically `TorchOnlineRLAlgorithm`) that uses the SAC trainer
5. Run the training loop

The trainer handles the core SAC algorithm logic, while the algorithm class manages the overall training process including data collection and evaluation.

Sources: [rlkit/torch/sac/sac.py:21-264]()

---

# Page: Twin Delayed DDPG (TD3)

# Twin Delayed DDPG (TD3)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ddpg.py](examples/ddpg.py)
- [examples/sac.py](examples/sac.py)
- [rlkit/torch/ddpg/ddpg.py](rlkit/torch/ddpg/ddpg.py)
- [rlkit/torch/sac/sac.py](rlkit/torch/sac/sac.py)
- [rlkit/torch/td3/td3.py](rlkit/torch/td3/td3.py)

</details>



## Purpose

This page documents the Twin Delayed Deep Deterministic Policy Gradient (TD3) implementation in RLkit. TD3 is an off-policy reinforcement learning algorithm for continuous action spaces that improves upon Deep Deterministic Policy Gradient (DDPG) by addressing function approximation errors through three key mechanisms: twin critics, delayed policy updates, and target policy smoothing. For information about other continuous control algorithms like Soft Actor-Critic (SAC), see [Soft Actor-Critic (SAC)](#3.1).

## Algorithm Overview

TD3 was introduced in the paper "Addressing Function Approximation Error in Actor-Critic Methods" (Fujimoto et al., 2018) to address common failure modes in DDPG. The algorithm makes three critical improvements:

1. **Twin Critics**: Uses two Q-networks to reduce overestimation bias
2. **Delayed Policy Updates**: Updates the policy network less frequently than the Q-networks
3. **Target Policy Smoothing**: Adds noise to the target action to prevent the policy from exploiting Q-function errors

These modifications make TD3 more stable and sample-efficient than DDPG.

### TD3 vs DDPG Comparison

| Feature | TD3 | DDPG |
|---------|-----|------|
| Q-functions | Two (twin critics) | One |
| Policy update frequency | Delayed (typically every 2 steps) | Every step |
| Target smoothing regularization | Yes, with clipped noise | No |
| Overestimation bias mitigation | Takes minimum of twin Q-values | N/A |
| Base class in RLkit | `TD3Trainer` | `DDPGTrainer` |

Sources: [rlkit/torch/td3/td3.py:13-196](), [rlkit/torch/ddpg/ddpg.py:13-209]()

## TD3 Implementation in RLkit

The `TD3Trainer` class implements the core TD3 algorithm in RLkit. It inherits from `TorchTrainer` and manages the training of the policy and critic networks.

```mermaid
classDiagram
    TorchTrainer <|-- TD3Trainer
    
    class TorchTrainer {
        <<interface>>
        +train_from_torch()
        +networks
    }
    
    class TD3Trainer {
        +policy
        +qf1
        +qf2
        +target_policy
        +target_qf1
        +target_qf2
        +target_policy_noise
        +target_policy_noise_clip
        +policy_and_target_update_period
        +train_from_torch()
        +networks
    }
```

Sources: [rlkit/torch/td3/td3.py:13-196]()

### Key Components

The `TD3Trainer` manages six neural networks:

1. **Policy Network**: Determines actions based on states
2. **Twin Q-Networks (qf1, qf2)**: Estimate the Q-value for state-action pairs
3. **Target Policy Network**: A delayed copy of the policy network
4. **Target Twin Q-Networks**: Delayed copies of the Q-networks

### Training Process

The training process is implemented in the `train_from_torch` method of `TD3Trainer`. Here's a diagram of the key steps:

```mermaid
flowchart TD
    A["Sample Batch"] --> B["Update Critics (Every Step)"]
    B --> C{"Policy Update Time?<br>(every N steps)"}
    C -- "Yes" --> D["Update Policy"]
    D --> E["Update Target Networks"]
    C -- "No" --> F["Skip Policy Update"]
    E --> G["Next Batch"]
    F --> G
```

Sources: [rlkit/torch/td3/td3.py:75-170]()

### Critic Update

The critic update procedure in TD3 is different from DDPG due to the twin critic design and target policy smoothing:

```mermaid
flowchart TD
    A["Compute Target Actions<br>from Target Policy"] --> B["Add Clipped Noise<br>for Target Smoothing"]
    B --> C["Compute Twin Target Q-values"]
    C --> D["Take Minimum of Twin Values<br>to Reduce Overestimation"]
    D --> E["Compute Target using<br>Bellman Equation"]
    E --> F["Update Both Q-Networks<br>using MSE Loss"]
```

Sources: [rlkit/torch/td3/td3.py:82-118]()

### Policy Update

Policy updates in TD3 are performed less frequently than critic updates to allow the critic to stabilize:

```mermaid
flowchart TD
    A{"Update Step % Period == 0?"} -- "Yes" --> B["Compute Policy Actions"]
    B --> C["Evaluate Actions using Q1"]
    C --> D["Compute Policy Loss<br>(-Q Values)"]
    D --> E["Update Policy"]
    E --> F["Soft Update Target Networks"]
    A -- "No" --> G["Skip Policy Update"]
```

Sources: [rlkit/torch/td3/td3.py:120-132]()

## Code Structure

The TD3 implementation consists of several key files and classes:

### TD3Trainer Class

The core of the TD3 implementation is the `TD3Trainer` class, which handles the training loop and network updates:

```mermaid
classDiagram
    class TD3Trainer {
        +policy
        +qf1
        +qf2
        +target_policy
        +target_qf1
        +target_qf2
        +target_policy_noise
        +target_policy_noise_clip
        +discount
        +reward_scale
        +policy_and_target_update_period
        +tau
        +train_from_torch()
        +get_diagnostics()
        +end_epoch()
        +networks
        +get_snapshot()
    }
```

Sources: [rlkit/torch/td3/td3.py:13-196]()

### Key Method: train_from_torch

The `train_from_torch` method is the core training function that implements the TD3 algorithm:

1. Updates the twin critics using target policy smoothing
2. Periodically updates the policy network
3. Performs soft updates of the target networks
4. Collects and logs training statistics

Sources: [rlkit/torch/td3/td3.py:75-170]()

## Target Policy Smoothing

TD3 introduces target policy smoothing, which adds noise to the next actions when computing the target Q-values:

```mermaid
flowchart LR
    A["Next State"] --> B["Target Policy"]
    B --> C["Next Action"]
    D["Random Noise"] --> E["Clip Noise"]
    C --> F["Add Noise"]
    E --> F
    F --> G["Noisy Next Action"]
    G --> H["Target Q-Values"]
```

The relevant code:
- The noise is generated with: `noise = ptu.randn(next_actions.shape) * self.target_policy_noise`
- It's clipped to limit the magnitude: `noise = torch.clamp(noise, -self.target_policy_noise_clip, self.target_policy_noise_clip)`
- Then added to actions: `noisy_next_actions = next_actions + noise`

Sources: [rlkit/torch/td3/td3.py:86-93]()

## Twin Critics for Reducing Overestimation Bias

TD3 uses twin critics to reduce overestimation bias by taking the minimum of the two critics' predictions:

```mermaid
flowchart TD
    A["Next State, Noisy Action"] --> B["Target Q1"]
    A --> C["Target Q2"]
    B --> D["Min(Q1, Q2)"]
    C --> D
    D --> E["Target Q-Value"]
```

Sources: [rlkit/torch/td3/td3.py:95-98]()

## Using TD3 in RLkit

While there isn't a specific example script for TD3 in the provided files, the usage would be similar to DDPG or SAC. Based on the DDPG example, here's how you would use TD3:

1. Initialize environment, policy, and Q-networks
2. Create the `TD3Trainer` with appropriate hyperparameters
3. Set up the data collection and replay buffer
4. Create and run the training algorithm

Typical hyperparameters for TD3 include:
- Target policy noise: 0.2
- Target policy noise clip: 0.5
- Policy and target update period: 2
- Soft update coefficient (tau): 0.005

Sources: [rlkit/torch/td3/td3.py:18-69](), [examples/ddpg.py:1-98]()

## Integration with RLkit Framework

TD3 integrates with the broader RLkit framework through the `TorchTrainer` interface and is typically used with `TorchBatchRLAlgorithm`:

```mermaid
flowchart TD
    subgraph "RLkit Core Framework"
        A["BaseRLAlgorithm"] --> B["OnlineRLAlgorithm"]
        B --> C["TorchBatchRLAlgorithm"]
    end
    
    subgraph "Trainer"
        D["TorchTrainer"] --> E["TD3Trainer"]
    end
    
    subgraph "Data Collection"
        F["MdpPathCollector"]
        G["ReplayBuffer"]
    end
    
    C --> E
    F --> C
    G --> C
```

The algorithm uses:
- A policy network for determining actions
- Twin Q-networks for estimating state-action values
- Target networks for stable learning
- Exploration mechanisms for effective learning

Sources: [rlkit/torch/td3/td3.py:13-196](), [examples/ddpg.py:56-66]()

## Conclusion

TD3 is a powerful reinforcement learning algorithm that builds upon DDPG with three key improvements: twin critics, delayed policy updates, and target policy smoothing. The RLkit implementation provides a clean, modular way to use TD3 for continuous control tasks with a focus on stability and performance.

---

# Page: Deep Q-Network (DQN)

# Deep Q-Network (DQN)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dqn_and_double_dqn.py](examples/dqn_and_double_dqn.py)
- [rlkit/policies/argmax.py](rlkit/policies/argmax.py)
- [rlkit/torch/core.py](rlkit/torch/core.py)
- [rlkit/torch/data_management/normalizer.py](rlkit/torch/data_management/normalizer.py)
- [rlkit/torch/dqn/double_dqn.py](rlkit/torch/dqn/double_dqn.py)
- [rlkit/torch/dqn/dqn.py](rlkit/torch/dqn/dqn.py)

</details>



## Purpose and Scope

This document describes the Deep Q-Network (DQN) implementation in RLkit. It covers the core DQN algorithm, its implementation details, and how it integrates with the broader RLkit framework. DQN is a value-based reinforcement learning algorithm designed primarily for discrete action spaces. For details on other algorithms or core framework components, see [Core Framework](#2) and other algorithm implementations like [Soft Actor-Critic (SAC)](#3.1) or [Twin Delayed DDPG (TD3)](#3.2).

## Algorithm Overview

Deep Q-Network (DQN) combines Q-learning with deep neural networks to approximate the action-value function. The algorithm addresses instability issues in function approximation through two key mechanisms:

1. **Experience Replay**: Using a replay buffer to store and randomly sample transitions, breaking correlations in the observation sequence.
2. **Target Network**: Employing a separate target network that is periodically updated, providing stable training targets.

```mermaid
flowchart TD
    subgraph "DQN Algorithm"
        A["Agent Interaction"] --> B["Store Experience"]
        B --> C["Sample Batch"]
        C --> D["Compute Target Values"]
        D --> E["Update Q-Network"]
        E --> F["Periodically Update Target Network"]
        F --> A
    end
```

Sources: [rlkit/torch/dqn/dqn.py:13-107]()

## Implementation Architecture

The DQN implementation in RLkit centers around the `DQNTrainer` class, which manages the Q-function networks and implements the training logic.

```mermaid
classDiagram
    class TorchTrainer {
        <<interface>>
        +train_from_torch(batch)
        +get_diagnostics()
        +end_epoch(epoch)
        +networks
    }
    
    class DQNTrainer {
        -qf
        -target_qf
        -learning_rate
        -soft_target_tau
        -target_update_period
        -qf_optimizer
        -discount
        -reward_scale
        -qf_criterion
        +train_from_torch(batch)
        +get_diagnostics()
        +end_epoch(epoch)
    }
    
    class DoubleDQNTrainer {
        +train_from_torch(batch)
    }
    
    TorchTrainer <|-- DQNTrainer
    DQNTrainer <|-- DoubleDQNTrainer
    
    class ArgmaxDiscretePolicy {
        -qf
        +get_action(obs)
    }
```

Sources: [rlkit/torch/dqn/dqn.py:13-107](), [rlkit/torch/dqn/double_dqn.py:9-59](), [rlkit/policies/argmax.py:11-21]()

## DQN Training Process

The core training process is implemented in the `train_from_torch` method of `DQNTrainer`. It follows these steps:

1. Extract batch data (states, actions, rewards, next states, terminals)
2. Compute target Q-values using the target network
3. Compute current Q-value predictions
4. Calculate loss (typically MSE between prediction and target)
5. Update Q-network parameters via gradient descent
6. Periodically update target network parameters

```mermaid
flowchart TD
    A["Input Batch"] --> B["Extract Batch Components"]
    B --> C["Compute Target Values\nvia Target Network"]
    C --> D["target = rewards + discount * max Q(next_obs)"]
    D --> E["Compute Current Q-Values"]
    E --> F["Calculate Loss"]
    F --> G["Backpropagation"]
    G --> H["Optimizer Step"]
    H --> I["Target Network Update\n(periodic)"]
```

Sources: [rlkit/torch/dqn/dqn.py:43-88]()

## Key Components

### DQNTrainer

The `DQNTrainer` class is the central component that implements the DQN algorithm:

```
DQNTrainer(
    qf,                     # Main Q-function network
    target_qf,              # Target Q-function network
    learning_rate=1e-3,     # Learning rate for optimization
    soft_target_tau=1e-3,   # Interpolation parameter for target updates
    target_update_period=1, # How often to update target network
    qf_criterion=None,      # Loss criterion (defaults to MSE)
    discount=0.99,          # Reward discount factor
    reward_scale=1.0,       # Reward scaling factor
)
```

Key methods include:

| Method | Purpose |
|--------|---------|
| `train_from_torch(batch)` | Core training loop that processes a batch of data |
| `get_diagnostics()` | Returns training statistics |
| `end_epoch(epoch)` | Called at the end of each epoch |
| `networks` | Property that returns list of networks managed by the trainer |
| `get_snapshot()` | Returns networks for saving checkpoints |

Sources: [rlkit/torch/dqn/dqn.py:13-107]()

### Q-Network Target Calculation

The DQN algorithm calculates target values using the Bellman equation:

```
target_q_values = self.target_qf(next_obs).detach().max(1, keepdim=True)[0]
y_target = rewards + (1. - terminals) * self.discount * target_q_values
```

The current Q-network's predictions are compared against these targets:

```
y_pred = torch.sum(self.qf(obs) * actions, dim=1, keepdim=True)
qf_loss = self.qf_criterion(y_pred, y_target)
```

Sources: [rlkit/torch/dqn/dqn.py:53-61]()

### Target Network Updates

The target network is updated using a soft update rule:

```
if self._n_train_steps_total % self.target_update_period == 0:
    ptu.soft_update_from_to(self.qf, self.target_qf, self.soft_target_tau)
```

This gradually blends the current network weights into the target network, making training more stable.

Sources: [rlkit/torch/dqn/dqn.py:73-76]()

## Double DQN Variant

RLkit also implements Double DQN, which addresses the overestimation bias in standard DQN:

```mermaid
flowchart LR
    A["Next State"] --> B["Main Q-Network"]
    B --> C["Action Selection\nargmax Q(s',a)"]
    A --> D["Target Q-Network"]
    C --> D
    D --> E["Q-Value Estimation\nQ_target(s',argmax Q(s',a))"]
    E --> F["Target Value\nComputation"]
```

The key difference in implementation is how the target Q-values are computed:

```python
# Standard DQN
target_q_values = self.target_qf(next_obs).detach().max(1, keepdim=True)[0]

# Double DQN
best_action_idxs = self.qf(next_obs).max(1, keepdim=True)[1]
target_q_values = self.target_qf(next_obs).gather(1, best_action_idxs).detach()
```

Sources: [rlkit/torch/dqn/double_dqn.py:9-59]()

## Integration with RLkit Framework

DQN integrates into the broader RLkit framework through several components:

```mermaid
flowchart TD
    subgraph "DQN Components"
        A["DQNTrainer"] --> B["Q-Network"]
        A --> C["Target Q-Network"]
    end
    
    subgraph "RLkit Core"
        D["TorchBatchRLAlgorithm"]
        E["EnvReplayBuffer"]
        F["MdpPathCollector"]
    end
    
    subgraph "Policies"
        G["ArgmaxDiscretePolicy"]
        H["EpsilonGreedy\nExploration"]
    end
    
    D --> A
    D --> E
    D --> F
    F --> G
    G --> B
    H --> G
```

Sources: [examples/dqn_and_double_dqn.py:21-71](), [rlkit/policies/argmax.py:11-21]()

## Usage Example

Here's how to set up a DQN experiment in RLkit:

1. Create environment and networks
2. Set up policy and exploration strategy
3. Create path collectors for evaluation and exploration
4. Initialize trainer and replay buffer
5. Create and run the algorithm

Key configuration components:

| Component | Purpose |
|-----------|---------|
| Q-Network | Neural network that approximates the Q-function |
| Target Q-Network | Copy of Q-network for stable target values |
| ArgmaxDiscretePolicy | Policy that selects actions with highest Q-values |
| EpsilonGreedy | Exploration strategy for discovering new states |
| EnvReplayBuffer | Stores transitions for experience replay |
| DQNTrainer | Implements the DQN algorithm |
| TorchBatchRLAlgorithm | Manages the overall training loop |

Sources: [examples/dqn_and_double_dqn.py:21-97]()

## Key Implementation Details

### Action Selection

For discrete action spaces, DQN uses the `ArgmaxDiscretePolicy` which selects the action with the highest Q-value:

```python
def get_action(self, obs):
    obs = np.expand_dims(obs, axis=0)
    obs = ptu.from_numpy(obs).float()
    q_values = self.qf(obs).squeeze(0)
    q_values_np = ptu.get_numpy(q_values)
    return q_values_np.argmax(), {}
```

Sources: [rlkit/policies/argmax.py:16-21]()

### Exploration

Exploration is typically handled using an epsilon-greedy strategy, which selects random actions with probability ε and the greedy action otherwise:

```python
expl_policy = PolicyWrappedWithExplorationStrategy(
    EpsilonGreedy(expl_env.action_space),
    eval_policy,
)
```

Sources: [examples/dqn_and_double_dqn.py:39-42]()

## Common Hyperparameters

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| learning_rate | Learning rate for optimizer | 3e-4 |
| discount | Reward discount factor | 0.99 |
| soft_target_tau | Target network update rate | 1e-3 |
| target_update_period | How often to update target network | 1 |
| batch_size | Batch size for training | 256 |
| min_steps_before_training | Initial exploration steps | 1000 |
| replay_buffer_size | Size of replay buffer | 1e6 |

Sources: [examples/dqn_and_double_dqn.py:76-93]()

---

# Page: Hindsight Experience Replay (HER)

# Hindsight Experience Replay (HER)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/HER.md](docs/HER.md)
- [docs/TDMs.md](docs/TDMs.md)
- [docs/images/FetchReach-v1_HER-TD3.png](docs/images/FetchReach-v1_HER-TD3.png)
- [docs/images/SawyerReachXYZEnv-v0_HER-TD3.png](docs/images/SawyerReachXYZEnv-v0_HER-TD3.png)
- [rlkit/data_management/obs_dict_replay_buffer.py](rlkit/data_management/obs_dict_replay_buffer.py)
- [rlkit/samplers/rollout_functions.py](rlkit/samplers/rollout_functions.py)
- [rlkit/torch/her/__init__.py](rlkit/torch/her/__init__.py)
- [rlkit/torch/her/her.py](rlkit/torch/her/her.py)

</details>



Hindsight Experience Replay (HER) is a technique for learning from sparse rewards in goal-conditioned reinforcement learning tasks. The key insight of HER is that failed trajectories can still provide valuable learning experiences if we reinterpret them as being successful for different goals. This page documents the implementation of HER in RLkit, focusing on its key components and how they interact with other parts of the system.

For information about Temporal Difference Models, see page [3.7](#3.7).

## Overview

The HER implementation in RLkit enables agents to learn effectively in environments with sparse rewards by relabeling experiences with different goals during training. The main components include:

1. **HERTrainer**: A trainer wrapper that modifies observations with resampled goals
2. **ObsDictRelabelingBuffer**: A specialized replay buffer for goal relabeling
3. **Rollout functions**: Utilities for collecting experience in goal-conditioned environments

Unlike the original HER paper, RLkit's implementation relabels goals during sampling from the replay buffer rather than during data collection, which improves memory efficiency.

Sources: [docs/HER.md:20-24]()

## Architecture

The following diagram shows how HER components interact with the rest of the RLkit system:

```mermaid
graph TD
    subgraph "Data Collection"
        Env["Environment (MultitaskEnv)"]
        Agent["Agent/Policy"]
        DC["PathCollector"]
        RF["multitask_rollout()"]
    end
    
    subgraph "Data Storage"
        ORB["ObsDictRelabelingBuffer"]
    end
    
    subgraph "Training"
        HT["HERTrainer"]
        BT["Base Trainer (e.g., SACTrainer)"]
    end
    
    RF -->|"Processes observations"| DC
    Env -->|"observation_dict"| RF
    Agent -->|"Actions"| RF
    DC -->|"add_path()"| ORB
    ORB -->|"random_batch() with\nresampled_goals"| HT
    HT -->|"train_from_torch()\nwith modified batch"| BT
    BT -->|"Update"| Agent
```

Sources: [rlkit/torch/her/her.py:6-31](), [rlkit/data_management/obs_dict_replay_buffer.py:7-176](), [rlkit/samplers/rollout_functions.py:9-42]()

## Key Components

### HERTrainer

The `HERTrainer` is a lightweight wrapper around another trainer (e.g., `SACTrainer` or `TD3Trainer`). Its primary role is to modify batches of data by concatenating observations with resampled goals before passing them to the base trainer.

```mermaid
classDiagram
    class TorchTrainer {
        <<interface>>
        +train_from_torch(data)
        +get_diagnostics()
        +end_epoch(epoch)
        +networks
        +get_snapshot()
    }
    
    class HERTrainer {
        -_base_trainer: TorchTrainer
        +train_from_torch(data)
    }
    
    class BaseTrainer {
        +train_from_torch(data)
    }
    
    TorchTrainer <|-- HERTrainer
    TorchTrainer <|-- BaseTrainer
    HERTrainer --> BaseTrainer: wraps
```

The core functionality of `HERTrainer` is implemented in its `train_from_torch` method:

```python
def train_from_torch(self, data):
    obs = data['observations']
    next_obs = data['next_observations']
    goals = data['resampled_goals']
    data['observations'] = torch.cat((obs, goals), dim=1)
    data['next_observations'] = torch.cat((next_obs, goals), dim=1)
    self._base_trainer.train_from_torch(data)
```

This simple modification allows any RL algorithm to work with goal-conditioned tasks by appending the goal to the observations before training.

Sources: [rlkit/torch/her/her.py:6-31]()

### ObsDictRelabelingBuffer

The `ObsDictRelabelingBuffer` is a specialized replay buffer for environments with dictionary observations. It inherits from `ReplayBuffer` and provides the machinery for goal relabeling. The buffer:

1. Stores trajectories with dictionary observations
2. Keeps track of future observations for each timestep
3. Relabels goals during sampling using a mix of strategies

```mermaid
graph TD
    subgraph "ObsDictRelabelingBuffer.random_batch()"
        Random["Select random indices"]
        Split["Split batch by goal type"]
        
        subgraph "Goal Sources"
            Rollout["Original goals\nfrom rollouts"]
            Env["New goals from\nenv.sample_goals()"]
            Future["Future achieved goals\nfrom same trajectories"]
        end
        
        Compute["Compute new rewards\nusing env.compute_rewards()"]
    end
    
    Random --> Split
    Split --> Rollout
    Split --> Env
    Split --> Future
    Rollout --> Compute
    Env --> Compute
    Future --> Compute
    Compute --> Output["Return batch with\nresampled_goals"]
```

The key methods in `ObsDictRelabelingBuffer` are:

- `add_path`: Adds a trajectory to the buffer and creates indices to future observations
- `random_batch`: Samples a batch with goal relabeling using the three strategies:
  1. Original goals (fraction controlled by `fraction_goals_rollout_goals`)
  2. Goals sampled from environment (fraction controlled by `fraction_goals_env_goals`)
  3. Future achieved goals from the same trajectory (remaining fraction)

Sources: [rlkit/data_management/obs_dict_replay_buffer.py:7-266]()

### Rollout Functions

RLkit provides specialized rollout functions for goal-conditioned environments:

- `multitask_rollout`: Handles dictionary observations and properly extracts observation and goal components

The rollout function preprocesses observations for the policy by concatenating the observation and desired goal:

```python
def obs_processor(o):
    return np.hstack((o[observation_key], o[desired_goal_key]))
```

This ensures that during data collection, the policy receives both the current state and the target goal.

Sources: [rlkit/samplers/rollout_functions.py:9-42]()

## Goal Relabeling Process

The goal relabeling process is central to HER. The following sequence diagram illustrates the relabeling during training:

```mermaid
sequenceDiagram
    participant Algo as TorchOnlineRLAlgorithm
    participant Buffer as ObsDictRelabelingBuffer
    participant Env as Environment
    participant Trainer as HERTrainer
    participant BaseTrainer
    
    Algo->>Buffer: random_batch(batch_size)
    
    Buffer->>Buffer: Select random indices
    Buffer->>Buffer: Determine goal sources for each sample
    
    rect rgb(240, 240, 240)
        Note over Buffer: For rollout goals (fraction_goals_rollout_goals)
        Buffer->>Buffer: Use original desired_goal
    end
    
    rect rgb(240, 240, 240)
        Note over Buffer: For env goals (fraction_goals_env_goals)
        Buffer->>Env: sample_goals(num_env_goals)
        Env-->>Buffer: Return sampled goals
    end
    
    rect rgb(240, 240, 240)
        Note over Buffer: For future goals (remaining fraction)
        Buffer->>Buffer: Select future indices for each sample
        Buffer->>Buffer: Get achieved_goal from future states
    end
    
    Buffer->>Env: compute_rewards(achieved_goal, resampled_goals)
    Env-->>Buffer: Return recomputed rewards
    
    Buffer-->>Algo: Batch with resampled goals and rewards
    Algo->>Trainer: train_from_torch(batch)
    
    Trainer->>Trainer: Concatenate obs with resampled_goals
    Trainer->>BaseTrainer: train_from_torch(modified_batch)
    BaseTrainer->>BaseTrainer: Update networks
```

Sources: [rlkit/data_management/obs_dict_replay_buffer.py:178-266]()

## Implementation Differences

The RLkit implementation of HER differs slightly from the original paper:

| Original Paper | RLkit Implementation |
|----------------|---------------------|
| Relabels goals during data collection | Relabels goals during sampling from replay buffer |
| Saves each transition multiple times with different goals | Saves each transition once and relabels on-the-fly |
| Originally used with DDPG | Works with various algorithms (SAC, TD3, DQN) |

Both approaches achieve the same effect but RLkit's implementation is more memory-efficient since it avoids storing duplicate transitions.

Sources: [docs/HER.md:20-55]()

## Usage with Goal-Conditioned Environments

For an environment to work with HER in RLkit, it needs to:

1. Follow the OpenAI Gym GoalEnv interface or implement the MultitaskEnv interface
2. Provide observations as dictionaries with keys:
   - 'observation': The current state
   - 'achieved_goal': The goal that has been achieved
   - 'desired_goal': The goal that should be achieved
3. Implement a reward function that can compute rewards for arbitrary goal relabeling

The environment should not include the goal as part of the observation state, as goals are handled separately by the HER components.

Sources: [rlkit/data_management/obs_dict_replay_buffer.py:7-22]()

## Example Results

Using HER with TD3 on the FetchReach-v1 environment produces learning curves like:

![FetchReach HER results](docs/images/FetchReach-v1_HER-TD3.png)

Using HER with DQN on a GridWorld environment produces:

![HER Gridworld results](docs/images/her_dqn.png)

Note that RLkit's HER implementation works with various algorithms like DQN, SAC, and TD3, not just DDPG as in the original paper.

Sources: [docs/HER.md:4-14]()

## Setting Up HER in RLkit

To use HER in RLkit:

1. Create or use a goal-conditioned environment
2. Set up the `ObsDictRelabelingBuffer` with appropriate goal relabeling fractions
3. Create the base trainer for your algorithm (SAC, TD3, etc.)
4. Wrap the base trainer with `HERTrainer`
5. Set up the algorithm with the trainer and replay buffer

Example parameters to tune:
- `fraction_goals_rollout_goals`: Percentage of original goals to keep
- `fraction_goals_env_goals`: Percentage of environment-sampled goals
- The remaining fraction will use future goals from trajectories

By leveraging goal relabeling, HER allows for efficient learning in environments with sparse rewards, making previously challenging problems tractable.

Sources: [docs/HER.md:4-14]()

---

# Page: Implicit Q-Learning (IQL)

# Implicit Q-Learning (IQL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/iql/mujoco_finetune.py](examples/iql/mujoco_finetune.py)
- [rlkit/testing/debug_util.py](rlkit/testing/debug_util.py)
- [rlkit/torch/sac/iql_trainer.py](rlkit/torch/sac/iql_trainer.py)
- [tests/regression/iql/halfcheetah_offline_progress.csv](tests/regression/iql/halfcheetah_offline_progress.csv)
- [tests/regression/iql/halfcheetah_online_progress.csv](tests/regression/iql/halfcheetah_online_progress.csv)
- [tests/regression/iql/test_iql_offline.py](tests/regression/iql/test_iql_offline.py)
- [tests/regression/iql/test_iql_online.py](tests/regression/iql/test_iql_online.py)

</details>



Implicit Q-Learning (IQL) is an offline reinforcement learning algorithm implemented in RLkit for learning from fixed datasets without direct environment interaction. IQL specifically addresses extrapolation error in offline RL by implicitly constraining the policy to actions within the dataset distribution. The implementation supports both pure offline learning and online fine-tuning after offline pre-training.

## Algorithm Overview

IQL uses a conservative approach to offline RL with these key components:

1. A value function (V-function) that estimates state values
2. Twin Q-functions that estimate action values
3. A policy network trained to maximize advantages
4. An implicit behavioral constraint through exponential advantage weighting

The algorithm's key innovation is how it avoids the need for explicit policy constraints by weighting policy updates according to an exponentially transformed advantage function.

## IQL Architecture

```mermaid
graph TD
    subgraph "IQLTrainer Components"
        Policy["policy: GaussianPolicy"]
        QF1["qf1: QFunction"]
        QF2["qf2: QFunction"]
        VF["vf: ValueFunction"]
        TargetQF1["target_qf1: QFunction"]
        TargetQF2["target_qf2: QFunction"]
    end
    
    ReplayBuffer["ReplayBuffer"] --> Batch["batch: Dict[observations, actions,\n rewards, next_observations]"]
    Batch --> QF1
    Batch --> QF2
    Batch --> VF
    Batch --> Policy
    
    QF1 --> TargetQF1
    QF2 --> TargetQF2
    
    QF1 --> Q["min(Q1, Q2)"]
    QF2 --> Q
    TargetQF1 --> TQ["min(Target_Q1, Target_Q2)"]
    TargetQF2 --> TQ
    
    VF --> Advantage["Advantage = TQ - VF"]
    TQ --> Advantage
    
    Advantage --> ExpAdvantage["exp(Advantage/beta)"]
    ExpAdvantage --> PolicyUpdate["Policy Update"]
    Policy --> PolicyUpdate
```

Sources: [rlkit/torch/sac/iql_trainer.py:24-65](), [rlkit/torch/sac/iql_trainer.py:276-295]()

## Training Process Flow

```mermaid
flowchart TD
    Start["Start Training"] --> LoadData["Load dataset into replay buffer"]
    LoadData --> OfflineTraining["Offline Training (epoch < 0)"]
    
    subgraph "train_from_torch Method Flow"
        SampleBatch["Sample batch from replay buffer"]
        ComputeQ["Compute Q-values: q1_pred, q2_pred"]
        ComputeVTarget["Compute next state values: target_vf_pred"]
        ComputeQTarget["q_target = rewards + discount * target_vf_pred"]
        UpdateQ["Update Q-functions with MSE loss"]
        ComputeQPred["q_pred = min(target_qf1, target_qf2)"]
        UpdateV["Update value function with quantile loss"]
        ComputeAdv["advantage = q_pred - vf_pred"]
        WeightAdv["weights = exp(advantage/beta)"]
        UpdatePolicy["policy_loss = -policy_logpp * weights"]
        SoftUpdate["Soft update target networks"]
        
        SampleBatch --> ComputeQ
        ComputeQ --> ComputeVTarget
        ComputeVTarget --> ComputeQTarget
        ComputeQTarget --> UpdateQ
        UpdateQ --> ComputeQPred
        ComputeQPred --> UpdateV
        UpdateV --> ComputeAdv
        ComputeAdv --> WeightAdv
        WeightAdv --> UpdatePolicy
        UpdatePolicy --> SoftUpdate
    end
    
    OfflineTraining --> OnlinePhase{"epoch >= 0?"}
    OnlinePhase -- "Yes" --> OnlineTraining["Online Fine-tuning"]
    OnlinePhase -- "No" --> OfflineTraining
    
    OnlineTraining --> End["End Training"]
```

Sources: [rlkit/torch/sac/iql_trainer.py:127-212]()

## Key Algorithm Computation Details

The core of IQL lies in its unique loss calculations and advantage weighting approach:

### Q-Function Update
The Q-functions are updated using standard temporal difference learning:

```mermaid
flowchart LR
    vf_next["vf(next_obs)"] --> q_target
    rewards --> q_target["q_target = rewards + (1-terminals) * discount * vf_next"]
    q_target --> qf_loss["MSE(q_pred, q_target)"]
```

Sources: [rlkit/torch/sac/iql_trainer.py:146-153]()

### Value Function Update
The value function uses a quantile regression loss to estimate a conservative value:

```mermaid
flowchart LR
    q_pred["min(target_qf1, target_qf2)"] --> vf_err["vf_err = vf_pred - q_pred"]
    vf_pred["vf(obs)"] --> vf_err
    vf_err --> vf_sign["vf_sign = (vf_err > 0)"]
    vf_sign --> vf_weight["vf_weight = (1-vf_sign)*quantile + vf_sign*(1-quantile)"]
    vf_weight --> vf_loss["vf_loss = vf_weight * (vf_err^2)"]
```

Sources: [rlkit/torch/sac/iql_trainer.py:158-166]()

### Policy Update
The policy is trained to maximize the exponentially weighted advantages:

```mermaid
flowchart LR
    q_pred["min(target_qf1, target_qf2)"] --> adv["adv = q_pred - vf_pred"]
    vf_pred["vf(obs)"] --> adv
    adv --> exp_adv["exp_adv = exp(adv/beta)"]
    exp_adv --> clip["clip(exp_adv, max=clip_score)"]
    clip --> weights["weights = exp_adv (detached)"]
    policy_logpp["policy.log_prob(actions)"] --> policy_loss["policy_loss = -policy_logpp * weights"]
```

Sources: [rlkit/torch/sac/iql_trainer.py:171-179]()

## IQL in RLkit Architecture

IQL fits into the RLkit framework as a batch reinforcement learning algorithm:

```mermaid
classDiagram
    BaseRLAlgorithm <|-- BatchRLAlgorithm
    BatchRLAlgorithm <|-- TorchBatchRLAlgorithm
    TorchTrainer <|-- IQLTrainer
    
    class BaseRLAlgorithm {
        +trainer
        +replay_buffer
        +train()
        +_train()*
    }
    
    class BatchRLAlgorithm {
        +offline_rl
        +_train()
    }
    
    class TorchTrainer {
        <<interface>>
        +train_from_torch()
        +networks
    }
    
    class IQLTrainer {
        +policy
        +qf1, qf2
        +vf
        +target_qf1, target_qf2
        +train_from_torch(batch)
        +beta: float
        +quantile: float
        +clip_score: float
    }
    
    TorchBatchRLAlgorithm --> IQLTrainer: uses
```

Sources: [rlkit/torch/sac/iql_trainer.py:24-65](), System Architecture Diagrams

## Key Hyperparameters

IQL introduces several critical hyperparameters that significantly impact its performance:

| Parameter | Description | Default Value | Code Reference |
|-----------|-------------|---------------|---------------|
| `beta` | Temperature for advantage weighting | 1.0/3 | [rlkit/torch/sac/iql_trainer.py:58]() |
| `quantile` | Determines the conservatism of the value function | 0.7 | [rlkit/torch/sac/iql_trainer.py:59]() |
| `clip_score` | Maximum value for clipping the exponential advantage | 100 | [rlkit/torch/sac/iql_trainer.py:60]() |
| `soft_target_tau` | Soft update rate for target networks | 0.005 | [rlkit/torch/sac/iql_trainer.py:50]() |

Sources: [rlkit/torch/sac/iql_trainer.py:25-61](), [examples/iql/mujoco_finetune.py:45-61]()

## Usage Examples

### Offline Training and Online Fine-tuning

The example in `mujoco_finetune.py` demonstrates how to configure IQL for offline learning followed by online fine-tuning:

```python
variant = dict(
    algo_kwargs=dict(
        start_epoch=-1000,  # offline epochs
        num_epochs=1001,    # online epochs
        batch_size=256,
        # ...
    ),
    trainer_class=IQLTrainer,
    trainer_kwargs=dict(
        beta=1.0 / 3,
        quantile=0.7,
        clip_score=100,
        # ...
    ),
    load_env_dataset_demos=True,
    env_id='halfcheetah-medium-v2',
    # ...
)
```

The negative `start_epoch` value specifies the number of offline training epochs to perform before transitioning to online data collection.

Sources: [examples/iql/mujoco_finetune.py:17-80]()

## Training Loop Details

The IQL training process involves multiple update steps for each network component:

1. Q-functions are updated every `q_update_period` steps
2. The value function is updated alongside the Q-functions
3. The policy is updated every `policy_update_period` steps
4. Target networks are soft-updated every `target_update_period` steps

If the algorithm is in online fine-tuning mode (epoch ≥ 0), it also collects new data from the environment between training steps.

Sources: [rlkit/torch/sac/iql_trainer.py:184-211]()

## Testing and Regression

The RLkit repository includes regression tests for IQL in both offline and online modes:

1. `test_iql_offline.py`: Tests the offline learning phase
2. `test_iql_online.py`: Tests the online fine-tuning phase

These tests verify that the implementation produces consistent results across code changes by comparing against reference outputs.

Sources: [tests/regression/iql/test_iql_offline.py](), [tests/regression/iql/test_iql_online.py]()

## Summary

Implicit Q-Learning provides an effective approach for offline reinforcement learning with a unique advantage-weighted policy update mechanism. The RLkit implementation supports both pure offline learning and online fine-tuning, making it a versatile algorithm for real-world applications where collecting exploratory data may be expensive or risky.

---

# Page: Skew-Fit

# Skew-Fit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/SkewFit.md](docs/SkewFit.md)
- [docs/images/her_dqn.png](docs/images/her_dqn.png)
- [docs/images/her_td3_sawyer_reacher.png](docs/images/her_td3_sawyer_reacher.png)
- [docs/images/skewfit_door.png](docs/images/skewfit_door.png)
- [docs/images/skewfit_pickup.png](docs/images/skewfit_pickup.png)
- [docs/images/skewfit_pusher.png](docs/images/skewfit_pusher.png)
- [rlkit/launchers/skewfit_experiments.py](rlkit/launchers/skewfit_experiments.py)
- [rlkit/samplers/data_collector/vae_env.py](rlkit/samplers/data_collector/vae_env.py)

</details>



Skew-Fit is a state-covering self-supervised reinforcement learning algorithm implemented in RLkit. It addresses the challenge of exploration in reinforcement learning by maximizing the entropy of visited states, enabling effective goal-directed exploration even with sparse reward signals. This page documents the implementation and components of Skew-Fit within the RLkit framework.

For information about Hindsight Experience Replay (HER), which is often used with Skew-Fit, see [Hindsight Experience Replay (HER)](#3.4).

## Overview

Skew-Fit is designed to solve the goal exploration problem in reinforcement learning. It uses a VAE (Variational Autoencoder) to learn a latent representation of states and actively skews the sampling distribution of goals to prefer rare states, encouraging exploration of the entire state space.

The key insight of Skew-Fit is to use a sampling distribution that is proportional to the negative density of the current state distribution, effectively weighting rare states more highly. This is done by raising the VAE's estimate of the density to a negative power (controlled by a hyperparameter).

```mermaid
flowchart TD
    subgraph "Skew-Fit Algorithm"
        collect["Collect Experience"]
        train_vae["Train VAE"]
        update_buffer["Update Replay Buffer"]
        sample_goals["Sample Goals
        (skewed distribution)"]
        train_policy["Train SAC Policy"]
        
        collect --> update_buffer
        update_buffer --> train_vae
        train_vae --> sample_goals
        sample_goals --> collect
        update_buffer --> train_policy
        train_policy --> collect
    end
```

Sources: rlkit/launchers/skewfit_experiments.py, README.md, docs/SkewFit.md

## System Components

Skew-Fit consists of several integrated components that work together to implement the algorithm:

```mermaid
classDiagram
    class OnlineVaeAlgorithm {
        +train()
        +_train_step()
        +_update_vae()
    }
    
    class VAEWrappedEnv {
        +decode_goals
        +sample_goals()
        +compute_rewards()
    }
    
    class ConvVAE {
        +encode()
        +decode()
        +logprob()
    }
    
    class VAEWrappedEnvPathCollector {
        +collect_new_paths()
        +goal_sampling_mode
        +decode_goals
    }
    
    class OnlineVaeRelabelingBuffer {
        +random_batch()
        +sample_buffer_goals()
        +skew_sampling()
    }
    
    class HERTrainer {
        +train_from_torch()
    }
    
    class SACTrainer {
        +train_from_torch()
    }
    
    OnlineVaeAlgorithm --> VAEWrappedEnvPathCollector: uses
    OnlineVaeAlgorithm --> OnlineVaeRelabelingBuffer: uses
    OnlineVaeAlgorithm --> ConvVAE: updates
    OnlineVaeAlgorithm --> HERTrainer: uses
    HERTrainer --> SACTrainer: wraps
    VAEWrappedEnvPathCollector --> VAEWrappedEnv: collects from
    VAEWrappedEnv --> ConvVAE: uses
    OnlineVaeRelabelingBuffer --> ConvVAE: uses for encoding
```

Sources: rlkit/launchers/skewfit_experiments.py, rlkit/samplers/data_collector/vae_env.py

### OnlineVaeAlgorithm

The core algorithm class that orchestrates the Skew-Fit training process. It extends the base RL algorithm and integrates VAE training with policy learning.

The `OnlineVaeAlgorithm` handles:
- Collecting experience through exploration
- Training the VAE to learn state representations
- Updating the policy with Soft Actor-Critic (SAC)
- Managing the goal sampling distribution for exploration

Sources: rlkit/launchers/skewfit_experiments.py

### Variational Autoencoder (VAE)

A key component of Skew-Fit is the VAE, which learns a compressed latent representation of states. This enables:
- Dimensionality reduction of high-dimensional observations (e.g., images)
- Density estimation for computing the skewed sampling distribution
- Generation of new goals for exploration

The implementation uses `ConvVAE` for image-based environments, with architecture specified based on the image size.

Sources: rlkit/launchers/skewfit_experiments.py

### VAE-Wrapped Environment

The `VAEWrappedEnv` wraps a base environment (typically an `ImageEnv`) to provide:
- Goal sampling using the VAE's latent space
- Reward computation based on distances in the latent space
- Decoding of latent goals for visualization

It can operate in different goal sampling modes, including the skewed sampling that defines Skew-Fit.

Sources: rlkit/launchers/skewfit_experiments.py

### VAE-Wrapped Path Collector

The `VAEWrappedEnvPathCollector` extends the goal-conditioned path collector to work specifically with VAE-wrapped environments. It handles:
- Setting the goal sampling mode (e.g., skew-fit, uniform, etc.)
- Collecting trajectories with the policy for both training and evaluation
- Managing the decoding of goals for visualization

Sources: rlkit/samplers/data_collector/vae_env.py

### Online VAE Relabeling Buffer

This specialized replay buffer combines VAE processing with hindsight experience relabeling. It provides:
- Storage and sampling of transitions
- Goal relabeling for HER (Hindsight Experience Replay)
- Skewed sampling based on VAE density estimates

Sources: rlkit/launchers/skewfit_experiments.py

## Data Flow

The following diagram illustrates the data flow in the Skew-Fit implementation:

```mermaid
flowchart TD
    subgraph "Environment"
        ImageEnv["ImageEnv"]
        VAEWrappedEnv["VAEWrappedEnv"]
    end
    
    subgraph "VAE System"
        ConvVAE["ConvVAE"]
        VAETrainer["ConvVAETrainer"]
    end
    
    subgraph "RL Components"
        ExplPathCollector["VAEWrappedEnvPathCollector
        (Exploration)"]
        EvalPathCollector["VAEWrappedEnvPathCollector
        (Evaluation)"]
        ReplayBuffer["OnlineVaeRelabelingBuffer"]
        SACTrainer["SACTrainer"]
        HERTrainer["HERTrainer"]
    end
    
    subgraph "Algorithm"
        OnlineVaeAlgorithm["OnlineVaeAlgorithm"]
    end
    
    ImageEnv --> VAEWrappedEnv: wrapped by
    VAEWrappedEnv --> ExplPathCollector: used by
    VAEWrappedEnv --> EvalPathCollector: used by
    ConvVAE --> VAEWrappedEnv: provides encoding/decoding
    ConvVAE --> ReplayBuffer: provides encoding
    
    ExplPathCollector --> ReplayBuffer: adds samples
    ReplayBuffer --> HERTrainer: provides batches
    HERTrainer --> SACTrainer: wraps
    
    ReplayBuffer --> VAETrainer: provides data
    VAETrainer --> ConvVAE: updates
    
    OnlineVaeAlgorithm --> ExplPathCollector: manages
    OnlineVaeAlgorithm --> EvalPathCollector: manages
    OnlineVaeAlgorithm --> ReplayBuffer: manages
    OnlineVaeAlgorithm --> HERTrainer: manages
    OnlineVaeAlgorithm --> VAETrainer: manages
```

Sources: rlkit/launchers/skewfit_experiments.py

## Algorithm Details

### Skew-Fit Sampling

The core innovation of Skew-Fit is the skewed goal sampling procedure. Given a VAE that estimates the probability density p(s) of states, Skew-Fit samples goals from a distribution proportional to p(s)^α where α < 0 is the skew parameter.

When α = 0, this becomes uniform sampling (equivalent to RIG - Reinforcement Learning with Imagined Goals).
When α < 0, this skews sampling toward rare states, encouraging exploration.

The implementation gradually increases the magnitude of α over time, progressively focusing more on rare states.

### Training Process

The full Skew-Fit training process integrates several components:

1. **Environment Setup**: Create a VAE-wrapped environment for image-based tasks
2. **VAE Training**: Initially train the VAE on a dataset of observations
3. **Policy Learning**: Use SAC with HER for efficient learning with sparse rewards
4. **Online Training Loop**:
   - Collect experiences using the current policy
   - Update the VAE with new observations
   - Sample goals using skewed sampling for exploration
   - Train the policy with SAC and HER
   - Evaluate the current policy

Sources: rlkit/launchers/skewfit_experiments.py, README.md, docs/SkewFit.md

## Implementation Details

### Experiment Configuration

The `skewfit_full_experiment` function in `skewfit_experiments.py` is the main entry point for running Skew-Fit experiments. It handles:

1. Preprocessing the variant configuration
2. Training the initial VAE
3. Running the main Skew-Fit experiment

The configuration includes parameters for:
- Environment setup
- VAE architecture and training
- Policy network architecture
- Goal sampling strategy
- Replay buffer settings

### Integration with Other Components

Skew-Fit leverages several existing RLkit components:

- **SAC (Soft Actor-Critic)**: Used as the base RL algorithm for policy learning
- **HER (Hindsight Experience Replay)**: Used for efficient learning with sparse rewards
- **Path Collectors**: Used for gathering experiences based on different strategies
- **VAE**: Used for state representation and density estimation

For environments, it typically uses image-based environments from the `multiworld` package, which need to be installed separately.

Sources: rlkit/launchers/skewfit_experiments.py, README.md

## Example Usage

To run a Skew-Fit experiment, you would typically:

1. Install the required dependencies, including `multiworld`
2. Configure the experiment parameters
3. Call the `skewfit_full_experiment` function with your configuration

Example script locations are provided in the RLkit repository:
- `examples/skewfit/sawyer_door.py`
- `examples/skewfit/sawyer_pickup.py`
- `examples/skewfit/sawyer_pusher.py`

For comparison, you can set `power=0` to get the behavior of RIG (Reinforcement Learning with Imagined Goals).

Sources: README.md, docs/SkewFit.md

## Performance and Results

Based on the documentation, Skew-Fit shows improved exploration capabilities compared to baseline methods, especially in environments with sparse rewards.

The SkewFit.md documentation includes performance results for different tasks:
- Sawyer Door
- Sawyer Pickup
- Sawyer Pusher

These results demonstrate that Skew-Fit (with negative power values) generally outperforms RIG (power=0) in these environments.

Sources: docs/SkewFit.md, docs/images/skewfit_pickup.png, docs/images/skewfit_pusher.png

---

# Page: PEARL and Meta-RL

# PEARL and Meta-RL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlkit/data_management/simple_replay_buffer.py](rlkit/data_management/simple_replay_buffer.py)
- [rlkit/torch/distributions.py](rlkit/torch/distributions.py)
- [rlkit/torch/smac/pearl.py](rlkit/torch/smac/pearl.py)

</details>



## Purpose and Scope

This document provides a technical overview of PEARL (Probabilistic Embeddings for Actor-critic RL) implementation in RLkit, a meta-reinforcement learning algorithm designed to adapt to different tasks by learning task embeddings. PEARL combines a probabilistic approach to task inference with off-policy actor-critic methods to enable efficient adaptation to new environments.

## Meta-Reinforcement Learning Overview

Meta-reinforcement learning aims to train agents that can quickly adapt to new tasks at test time. PEARL achieves this by inferring task-specific context embeddings from experience data, which are then used to condition policy actions.

```mermaid
flowchart TD
    subgraph "Meta-RL"
        A["Meta-Training"] --> B["Task Distribution"]
        B --> C["Task Inference"]
        C --> D["Task-Conditioned Policy"]
        D --> E["Fast Adaptation"]
    end
```

Sources: [rlkit/torch/smac/pearl.py:17-95]()

## PEARL Architecture

PEARL combines a latent context variable with a Soft Actor-Critic (SAC) implementation to create a meta-learning system. Below is the high-level architecture of PEARL in RLkit:

```mermaid
graph TD
    subgraph "PEARL Components"
        CE["ContextEncoder"] --> TZ["Task Embedding z"]
        TZ --> P["Policy π(a|s,z)"]
        TZ --> Q1["Q-function Q1(s,a,z)"]
        TZ --> Q2["Q-function Q2(s,a,z)"]
        TZ --> V["Value Function V(s,z)"]
        C["Context c<br>(s,a,r,s')"] --> CE
        
        P --> A["Action a"]
        A --> ENV["Environment"]
        ENV --> R["Reward r"]
        ENV --> S["Next State s'"]
        
        C -.-> RP["RewardPredictor"]
        TZ --> RP
        C -.-> CD["ContextDecoder"]
        TZ --> CD
    end
```

Sources: [rlkit/torch/smac/pearl.py:17-95]()

## Key Components

PEARL in RLkit is implemented through the `PEARLSoftActorCriticTrainer` class which incorporates several interconnected components:

| Component | Description | Role in PEARL |
|-----------|-------------|---------------|
| Context Encoder | Neural network | Encodes task-specific experience into a latent embedding |
| Policy | Neural network | Maps states and task embeddings to actions |
| Q-Functions (QF1, QF2) | Neural networks | Estimate action-values conditioned on task embeddings |
| Value Function (VF) | Neural network | Estimates state-values conditioned on task embeddings |
| Context Decoder | Neural network | Optional component for reconstructing rewards from embeddings |
| Reward Predictor | Neural network | Predicts rewards based on state-action-embedding triplets |

Sources: [rlkit/torch/smac/pearl.py:89-95]()

## Task Inference with Variational Inference

PEARL uses variational inference to learn probabilistic embeddings of tasks. The context encoder produces parameters of a distribution over the latent task variable `z`.

```mermaid
flowchart LR
    subgraph "Task Inference"
        C["Context c<br>(s,a,r,s')"] --> CE["ContextEncoder"]
        CE --> PZ["p(z|c)<br>Latent posterior"]
        PZ --> Z["z ~ p(z|c)<br>Task embedding"]
        Z --> Q["Q-networks"]
        Z --> PI["Policy π"]
        PQZ["p(z)<br>Prior distribution"] --> KL["KL(p(z|c) || p(z))<br>Regularization"]
    end
```

Sources: [rlkit/torch/smac/pearl.py:175-182](), [rlkit/torch/smac/pearl.py:219-221]()

## Task-Conditioned Policy and Value Functions

PEARL uses the inferred task embedding to condition its policy and value functions:

- **Policy**: `π(a|s,z)` maps state `s` and task embedding `z` to actions
- **Q-Functions**: `Q(s,a,z)` estimate expected returns for state-action pairs under a specific task
- **Value Function**: `V(s,z)` estimates the expected return from state `s` under a specific task

The training process optimizes these components to maximize returns across multiple tasks.

Sources: [rlkit/torch/smac/pearl.py:202-210]()

## Training Process

The PEARL training loop involves several distinct phases:

```mermaid
flowchart TD
    subgraph "PEARL Training Process"
        A["Sample batch from replay buffer"] --> B["Encode context to get task embedding z"]
        B --> C["Q and V network updates"]
        C --> D["Policy update"]
        D --> E["Context encoder update with KL regularization"]
        E --> A
    end
```

The training process includes the following key loss components:

1. **Q-Function Loss**: Temporal difference error between Q-predictions and targets
2. **Value Function Loss**: Regression towards the soft Q-value
3. **Policy Loss**: Policy optimization with entropy regularization
4. **KL Loss**: KL divergence between the posterior and prior of the task embedding
5. **Reward Prediction Loss**: Optional loss for reconstructing rewards (if context decoder is enabled)

Sources: [rlkit/torch/smac/pearl.py:167-274]()

## Implementation Details

### Context Encoding

The context encoder processes batches of transition data (observations, actions, rewards, next observations) to infer task-specific embeddings:

```mermaid
graph TD
    subgraph "Context Encoding Process"
        C["Context c<br>(batch of transitions)"] --> F["Feature Extraction"]
        F --> E["Encoder Network"]
        E --> MU["μ (mean)"]
        E --> SIGMA["σ (std)"]
        MU --> Z["z ~ N(μ,σ)"]
        SIGMA --> Z
    end
```

The context encoder produces parameters of a diagonal Gaussian distribution over the latent space, enabling stochastic embedding sampling through the reparameterization trick.

Sources: [rlkit/torch/smac/pearl.py:179-182](), [rlkit/torch/distributions.py:152-175]()

### Information Bottleneck

PEARL uses an information bottleneck approach to regularize the task embeddings. This is implemented through a KL divergence loss between the posterior distribution over task embeddings and a prior (typically a standard Gaussian):

```
KL Loss = λ * KL(p(z|c) || p(z))
```

Where:
- `p(z|c)` is the posterior over task embeddings given context
- `p(z)` is the prior (typically N(0,I))
- `λ` is a hyperparameter controlling the strength of the regularization

This regularization prevents overfitting to specific tasks and encourages a more structured latent space.

Sources: [rlkit/torch/smac/pearl.py:219-221]()

### Replay Buffer Integration

PEARL uses a replay buffer to store experiences across multiple tasks. The buffer structure needs to accommodate task-specific data:

```mermaid
graph TD
    subgraph "PEARL Replay Buffer"
        RB["SimpleReplayBuffer"] --> OBS["Observations"]
        RB --> ACT["Actions"]
        RB --> REW["Rewards"]
        RB --> NOBS["Next Observations"]
        RB --> TERM["Terminals"]
        RB --> CONT["Context"]
    end
```

During training, batches are sampled from this buffer to update the policy, value functions, and context encoder.

Sources: [rlkit/data_management/simple_replay_buffer.py:9-105](), [rlkit/torch/smac/pearl.py:168-173]()

## Optimization Procedure

The `PEARLSoftActorCriticTrainer` implements several optimizers for different components:

1. **Policy Optimizer**: Updates the policy network to maximize expected returns
2. **Q-Function Optimizers**: Update the Q-networks to minimize TD error
3. **Value Function Optimizer**: Updates the value network
4. **Context Optimizer**: Updates the context encoder (and optionally the decoder)
5. **Reward Predictor Optimizer**: Updates the reward prediction network

These optimizers work together to train a complete meta-reinforcement learning system.

Sources: [rlkit/torch/smac/pearl.py:97-129](), [rlkit/torch/smac/pearl.py:231-274]()

## Diagnostic Information

PEARL includes comprehensive diagnostic information for monitoring training:

- KL divergence metrics
- Q and V function losses
- Policy loss components
- Task embedding statistics
- Reward prediction accuracy (if enabled)

These diagnostics help track the learning progress and debug potential issues.

Sources: [rlkit/torch/smac/pearl.py:276-326]()

## Key Hyperparameters

Critical hyperparameters that affect PEARL's performance include:

| Hyperparameter | Description | Default Value |
|----------------|-------------|---------------|
| `latent_dim` | Dimension of the task embedding | Task-dependent |
| `kl_lambda` | Weight for the KL divergence term | 1.0 |
| `use_information_bottleneck` | Whether to use information bottleneck | True |
| `use_next_obs_in_context` | Whether to include next observations in context | False |
| `train_context_decoder` | Whether to train a context decoder | False |
| `backprop_q_loss_into_encoder` | Whether Q-losses affect the encoder | True |

Sources: [rlkit/torch/smac/pearl.py:18-55]()

By integrating these components, PEARL enables efficient meta-reinforcement learning with off-policy data, allowing agents to quickly adapt to new tasks at test time by inferring task embeddings from limited experience.

---

# Page: Data Collection and Management

# Data Collection and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlkit/core/online_rl_algorithm.py](rlkit/core/online_rl_algorithm.py)
- [rlkit/data_management/replay_buffer.py](rlkit/data_management/replay_buffer.py)
- [rlkit/samplers/data_collector/__init__.py](rlkit/samplers/data_collector/__init__.py)
- [rlkit/samplers/data_collector/base.py](rlkit/samplers/data_collector/base.py)
- [rlkit/samplers/data_collector/path_collector.py](rlkit/samplers/data_collector/path_collector.py)
- [rlkit/samplers/data_collector/step_collector.py](rlkit/samplers/data_collector/step_collector.py)

</details>



## Purpose and Scope

This document explains the data collection and management system in RLkit, which is responsible for gathering experiences from environments and storing them for reinforcement learning algorithms to train on. It details how data is collected, structured, and managed throughout the training process.

For information about specific environment interfaces, see [Environment Interfaces](#5).

## Overview

The data management system in RLkit consists of three primary components:

1. **Data Collectors**: Classes that interact with environments to collect experience data
2. **Path Builders**: Utilities that construct trajectory data structures during collection
3. **Replay Buffers**: Storage systems that maintain experience data and provide sampling functionality

These components work together to facilitate the data flow required by reinforcement learning algorithms.

```mermaid
flowchart TD
    subgraph "Data Collection and Management"
        DC["DataCollector"] --> |collects| PB["PathBuilder"]
        PB --> |constructs| Path["Experience Paths"]
        Path --> |stored in| RB["ReplayBuffer"]
        RB --> |samples batches for| Train["Algorithm Training"]
    end
```

Sources: [rlkit/samplers/data_collector/base.py](), [rlkit/data_management/replay_buffer.py]()

## Data Collectors

Data collectors are responsible for gathering experiences by interacting with environments. RLkit provides two fundamental types of collectors:

1. **PathCollector**: Collects complete trajectories (paths) from environment interactions
2. **StepCollector**: Collects individual timesteps/transitions from environment interactions

### Collector Hierarchy

```mermaid
classDiagram
    class DataCollector {
        <<interface>>
        +end_epoch(epoch)
        +get_diagnostics()
        +get_snapshot()
        +get_epoch_paths()*
    }
    
    class PathCollector {
        <<interface>>
        +collect_new_paths(max_path_length, num_steps, discard_incomplete_paths)*
    }
    
    class StepCollector {
        <<interface>>
        +collect_new_steps(max_path_length, num_steps, discard_incomplete_paths)*
    }
    
    DataCollector <|-- PathCollector
    DataCollector <|-- StepCollector
    
    PathCollector <|-- MdpPathCollector
    PathCollector <|-- ObsDictPathCollector
    ObsDictPathCollector <|-- GoalConditionedPathCollector
    GoalConditionedPathCollector <|-- VAEWrappedEnvPathCollector
    
    StepCollector <|-- MdpStepCollector
    StepCollector <|-- GoalConditionedStepCollector
    StepCollector <|-- ObsDictStepCollector
```

Sources: [rlkit/samplers/data_collector/base.py](), [rlkit/samplers/data_collector/__init__.py]()

### Path Collectors

Path collectors gather complete trajectories from an environment. They are used primarily during evaluation and initial data collection.

The main implementation is `MdpPathCollector`, which interacts with standard environments to collect full paths:

```
MdpPathCollector
├── Policy: Used to select actions
├── Environment: The RL environment to interact with
├── Rollout function: Function that executes policy in environment
└── _epoch_paths: Storage for collected paths in current epoch
```

Sources: [rlkit/samplers/data_collector/path_collector.py:11-97]()

Specialized variants include:

- **ObsDictPathCollector**: For environments with dictionary observations
- **GoalConditionedPathCollector**: For goal-conditioned reinforcement learning
- **VAEWrappedEnvPathCollector**: For environments wrapped with Variational Autoencoders

Sources: [rlkit/samplers/data_collector/path_collector.py:133-173]()

### Step Collectors

Step collectors gather individual transitions one at a time. They are primarily used during online training to interleave data collection and training.

The main implementation is `MdpStepCollector`:

```
MdpStepCollector
├── Policy: Used to select actions
├── Environment: The RL environment to interact with
├── _epoch_paths: Storage for collected paths in current epoch
└── _current_path_builder: PathBuilder for constructing the current path
```

Sources: [rlkit/samplers/data_collector/step_collector.py:10-121]()

Specialized variants include:

- **GoalConditionedStepCollector**: For goal-conditioned reinforcement learning
- **ObsDictStepCollector**: For environments with dictionary observations

Sources: [rlkit/samplers/data_collector/step_collector.py:123-375]()

## Replay Buffers

Replay buffers store collected experiences and provide functionality to sample random batches for training. They are a critical component that enables off-policy learning.

### Replay Buffer Interface

```mermaid
classDiagram
    class ReplayBuffer {
        <<interface>>
        +add_sample(observation, action, reward, next_observation, terminal, **kwargs)*
        +terminate_episode()*
        +num_steps_can_sample()*
        +random_batch(batch_size)*
        +add_path(path)
        +add_paths(paths)
        +get_diagnostics()
        +get_snapshot()
        +end_epoch(epoch)
    }
```

Sources: [rlkit/data_management/replay_buffer.py:1-94]()

The core interface provides methods for:

- Adding individual samples with `add_sample`
- Adding complete paths with `add_path` and `add_paths`
- Sampling random batches with `random_batch`
- Marking episode boundaries with `terminate_episode`

## Data Flow in Training Loop

The following diagram illustrates how data flows through the system during the training process:

```mermaid
sequenceDiagram
    participant Algo as OnlineRLAlgorithm
    participant Collector as ExplorationDataCollector
    participant Buffer as ReplayBuffer
    participant Trainer as Trainer
    
    Note over Algo: Training begins
    
    Algo->>Collector: collect_new_steps(max_path_length, num_steps)
    loop For each step
        Collector->>Collector: Interact with environment
        Collector->>Collector: Build path with PathBuilder
    end
    Collector-->>Algo: Return collected paths
    
    Algo->>Buffer: add_paths(paths)
    loop For each training step
        Algo->>Buffer: random_batch(batch_size)
        Buffer-->>Algo: batch of experiences
        Algo->>Trainer: train(data)
        Trainer-->>Algo: Updated policy
    end
    
    Note over Algo: Repeat collection and training
```

Sources: [rlkit/core/online_rl_algorithm.py:47-97]()

### Initial Data Collection

Before training begins, the algorithm typically collects an initial set of data:

```python
# From OnlineRLAlgorithm._train method
if self.min_num_steps_before_training > 0:
    self.expl_data_collector.collect_new_steps(
        self.max_path_length,
        self.min_num_steps_before_training,
        discard_incomplete_paths=False,
    )
    init_expl_paths = self.expl_data_collector.get_epoch_paths()
    self.replay_buffer.add_paths(init_expl_paths)
```

Sources: [rlkit/core/online_rl_algorithm.py:51-60]()

### Training Loop Data Collection

During training, data collection and training are interleaved:

```python
# From OnlineRLAlgorithm._train method
for _ in range(self.num_expl_steps_per_train_loop):
    self.expl_data_collector.collect_new_steps(
        self.max_path_length,
        1,  # num steps
        discard_incomplete_paths=False,
    )
    
    # Training occurs after each step
    for _ in range(num_trains_per_expl_step):
        train_data = self.replay_buffer.random_batch(self.batch_size)
        self.trainer.train(train_data)
```

Sources: [rlkit/core/online_rl_algorithm.py:76-91]()

## Practical Considerations

### Path Collection vs. Step Collection

RLkit provides two collection paradigms to support different algorithm requirements:

| Collection Type | Primary Use Case | Advantages |
|-----------------|------------------|------------|
| Path Collection | Evaluation, offline RL | Collects complete trajectories, easier to analyze |
| Step Collection | Online RL with interleaved training | More sample efficient, can train after each step |

### Common Data Collection Parameters

When working with data collectors, several key parameters control the collection process:

| Parameter | Description |
|-----------|-------------|
| `max_path_length` | Maximum number of steps in a single path/trajectory |
| `num_steps` | Number of steps to collect in total |
| `discard_incomplete_paths` | Whether to discard paths that don't reach termination or max length |
| `max_num_epoch_paths_saved` | Maximum number of paths to keep in memory per epoch |

Sources: [rlkit/samplers/data_collector/path_collector.py:37-69](), [rlkit/samplers/data_collector/step_collector.py:58-66]()

## Integration with Algorithms

The data collection and management system is integrated with algorithms through the `BaseRLAlgorithm` class. Algorithms receive:

1. Exploration data collector
2. Evaluation data collector 
3. Replay buffer

This design allows algorithms to focus on the learning process while delegating data collection and management to specialized components.

```mermaid
classDiagram
    class BaseRLAlgorithm {
        +trainer
        +exploration_env
        +evaluation_env
        +exploration_data_collector: DataCollector
        +evaluation_data_collector: DataCollector
        +replay_buffer: ReplayBuffer
        +train()
        +_train()*
    }
    
    class OnlineRLAlgorithm {
        +_train()
    }
    
    BaseRLAlgorithm <|-- OnlineRLAlgorithm
    
    BaseRLAlgorithm --> "1" DataCollector: exploration_data_collector
    BaseRLAlgorithm --> "1" DataCollector: evaluation_data_collector
    BaseRLAlgorithm --> "1" ReplayBuffer: replay_buffer
```

Sources: [rlkit/core/online_rl_algorithm.py:1-46]()

---

# Page: Data Collectors

# Data Collectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlkit/core/online_rl_algorithm.py](rlkit/core/online_rl_algorithm.py)
- [rlkit/samplers/data_collector/__init__.py](rlkit/samplers/data_collector/__init__.py)
- [rlkit/samplers/data_collector/base.py](rlkit/samplers/data_collector/base.py)
- [rlkit/samplers/data_collector/path_collector.py](rlkit/samplers/data_collector/path_collector.py)
- [rlkit/samplers/data_collector/step_collector.py](rlkit/samplers/data_collector/step_collector.py)

</details>



## Purpose and Scope

Data Collectors in RLkit are responsible for gathering experience data from environment interactions, which is essential for training reinforcement learning algorithms. This document covers the data collector architecture, available implementations, and how they integrate with the overall RL framework. 

For information about storing collected data, see [Replay Buffers](#4.2).

## Data Collector Architecture

RLkit implements a hierarchical system of data collectors with two main collection strategies:

1. **Path Collectors**: Gather complete trajectories (paths) from start to terminal state
2. **Step Collectors**: Collect individual environment steps one at a time

Both types derive from a common base class that defines the core interface.

```mermaid
classDiagram
    class DataCollector {
        <<interface>>
        +end_epoch(epoch)
        +get_diagnostics()
        +get_snapshot()
        +get_epoch_paths()*
    }
    
    class PathCollector {
        <<interface>>
        +collect_new_paths(max_path_length, num_steps, discard_incomplete_paths)*
    }
    
    class StepCollector {
        <<interface>>
        +collect_new_steps(max_path_length, num_steps, discard_incomplete_paths)*
    }
    
    DataCollector <|-- PathCollector
    DataCollector <|-- StepCollector
```

Sources: [rlkit/samplers/data_collector/base.py:1-38]()

## Path Collectors

Path collectors execute complete trajectories through the environment and store them as paths. These are particularly useful for evaluation and when full trajectories matter.

```mermaid
classDiagram
    class PathCollector {
        <<interface>>
        +collect_new_paths()*
    }
    
    class MdpPathCollector {
        -env
        -policy
        -rollout_fn
        -epoch_paths
        +collect_new_paths()
        +get_epoch_paths()
        +end_epoch()
    }
    
    class GoalConditionedPathCollector {
        -observation_key
        -desired_goal_key
        -goal_sampling_mode
        +collect_new_paths()
    }
    
    class ObsDictPathCollector {
        -observation_key
        +get_snapshot()
    }
    
    class VAEWrappedEnvPathCollector {
        -decode_goals
        +collect_new_paths()
    }
    
    PathCollector <|-- MdpPathCollector
    MdpPathCollector <|-- GoalConditionedPathCollector
    MdpPathCollector <|-- ObsDictPathCollector
    GoalConditionedPathCollector <|-- VAEWrappedEnvPathCollector
```

Sources: [rlkit/samplers/data_collector/path_collector.py:1-173]()

### Path Collector Types

| Collector Type | Purpose | Key Features |
|----------------|---------|--------------|
| `MdpPathCollector` | Standard environments | Basic path collection for standard MDPs |
| `GoalConditionedPathCollector` | Goal-based tasks | Handles goal-conditioned policies by combining observation and goal |
| `ObsDictPathCollector` | Dict observation spaces | Extracts specific observation keys for the policy |
| `VAEWrappedEnvPathCollector` | VAE-encoded environments | Optionally decodes latent goals during collection |

Sources: [rlkit/samplers/data_collector/path_collector.py:11-173]()

### How Path Collectors Work

Path collectors use a rollout function to generate complete trajectories:

```mermaid
flowchart TD
    A["collect_new_paths()"] --> B["While num_steps_collected < target:"]
    B --> C["Execute rollout_fn to generate path"]
    C --> D["Check if path is complete/valid"]
    D --> E["Add path to epoch_paths"]
    E --> B
    B --> F["Return collected paths"]
```

The core collection logic involves repeatedly generating trajectories until enough steps have been collected, while optionally discarding incomplete paths.

Sources: [rlkit/samplers/data_collector/path_collector.py:37-69]()

## Step Collectors

Step collectors gather individual steps from the environment rather than complete trajectories. They're typically used during online training to incrementally collect experience.

```mermaid
classDiagram
    class StepCollector {
        <<interface>>
        +collect_new_steps()*
    }
    
    class MdpStepCollector {
        -env
        -policy
        -current_path_builder
        -epoch_paths
        +collect_new_steps()
        +collect_one_step()
        +get_epoch_paths()
    }
    
    class GoalConditionedStepCollector {
        -observation_key
        -desired_goal_key
        +collect_one_step()
    }
    
    class ObsDictStepCollector {
        -observation_key
        +collect_one_step()
    }
    
    StepCollector <|-- MdpStepCollector
    StepCollector <|-- GoalConditionedStepCollector
    StepCollector <|-- ObsDictStepCollector
```

Sources: [rlkit/samplers/data_collector/step_collector.py:1-375]()

### Step Collector Types

| Collector Type | Purpose | Key Features |
|----------------|---------|--------------|
| `MdpStepCollector` | Standard environments | Collects individual steps for standard MDPs |
| `GoalConditionedStepCollector` | Goal-based tasks | Handles observation dictionaries with goal information |
| `ObsDictStepCollector` | Dict observation spaces | Extracts the relevant observation component |

Sources: [rlkit/samplers/data_collector/step_collector.py:10-375]()

### How Step Collectors Work

Step collectors maintain a `PathBuilder` for the current trajectory and collect steps one at a time:

```mermaid
flowchart TD
    A["collect_new_steps()"] --> B["For each step:"]
    B --> C["collect_one_step()"]
    C --> D["Get action from policy"]
    D --> E["Execute step in environment"]
    E --> F["Add step data to current_path_builder"]
    F --> G{"Terminal or\nmax length?"}
    G -- Yes --> H["Complete path and start new one"]
    G -- No --> I["Update observation"]
    H --> B
    I --> B
    B --> J["Return collected paths"]
```

When a trajectory ends (either by reaching a terminal state or maximum length), the collector finalizes the current path and starts a new one.

Sources: [rlkit/samplers/data_collector/step_collector.py:58-120]()

## Integration with RL Algorithms

Data collectors are core components in the RLkit architecture, serving as the interface between algorithms and environments.

```mermaid
flowchart TD
    subgraph "Algorithm Training Loop"
        A["BaseRLAlgorithm"] --> B["OnlineRLAlgorithm"]
        B --> C["_train() method"]
    end
    
    subgraph "Data Collection"
        D["evaluation_data_collector:PathCollector"] --> E["collect_new_paths()"]
        F["exploration_data_collector:StepCollector"] --> G["collect_new_steps()"]
    end
    
    subgraph "Data Storage"
        H["replay_buffer:ReplayBuffer"] --> I["add_paths()"]
        H --> J["random_batch()"]
    end
    
    C --> D
    C --> F
    E --> K["Evaluation Metrics"]
    G --> H
    J --> L["trainer.train()"]
```

Sources: [rlkit/core/online_rl_algorithm.py:1-98](), [rlkit/samplers/data_collector/path_collector.py:37-69](), [rlkit/samplers/data_collector/step_collector.py:58-120]()

### Exploration vs Evaluation Collection

RLkit algorithms typically use two separate data collectors:

1. **Exploration Data Collector**: Collects data for training, usually a `StepCollector` for online algorithms
2. **Evaluation Data Collector**: Assesses performance, usually a `PathCollector` for complete trajectories

This separation allows for different policies and strategies between exploration and evaluation phases.

```mermaid
flowchart LR
    subgraph "Online Algorithm"
        A["OnlineRLAlgorithm"]
    end
    
    subgraph "Data Collection"
        B["exploration_data_collector\n(StepCollector)"]
        C["evaluation_data_collector\n(PathCollector)"]
    end
    
    subgraph "Data Flow"
        D["Environment Interactions"]
        E["Replay Buffer"]
        F["Policy Training"]
        G["Performance Metrics"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> D
    D --> B
    D --> C
    B --> E
    E --> F
    F --> B
    C --> G
```

Sources: [rlkit/core/online_rl_algorithm.py:12-46]()

## Typical Data Collection Flow

The standard data collection process in an online RL algorithm follows this sequence:

1. Initial exploration to populate the buffer (if `min_num_steps_before_training > 0`)
2. For each epoch:
   - Collect evaluation paths using the `evaluation_data_collector`
   - For each training loop:
     - Collect exploration steps using the `exploration_data_collector`
     - Train on batches from the replay buffer
   - Store exploration paths in the replay buffer

This cycle of collection, training, and evaluation forms the core of the RL learning process.

Sources: [rlkit/core/online_rl_algorithm.py:50-97]()

---

# Page: Replay Buffers

# Replay Buffers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlkit/data_management/obs_dict_replay_buffer.py](rlkit/data_management/obs_dict_replay_buffer.py)
- [rlkit/data_management/replay_buffer.py](rlkit/data_management/replay_buffer.py)
- [rlkit/samplers/rollout_functions.py](rlkit/samplers/rollout_functions.py)
- [rlkit/torch/her/__init__.py](rlkit/torch/her/__init__.py)
- [rlkit/torch/her/her.py](rlkit/torch/her/her.py)

</details>



Replay buffers are a critical component in off-policy reinforcement learning algorithms, responsible for storing and sampling experiences for agent training. This document describes the replay buffer implementations in RLkit, their design, and their interaction with other components of the system.

For information about data collection mechanisms that fill these buffers, see [Data Collectors](#4.1).

## 1. Overview and Architecture

In RLkit, replay buffers store transitions (observation, action, reward, next observation, terminal) collected from environment interactions. They provide functionality to:

- Store individual transitions or complete trajectories
- Sample random batches for training
- Support specialized functionality like goal relabeling for Hindsight Experience Replay (HER)

### Replay Buffer in the RLkit Architecture

```mermaid
flowchart TD
    subgraph "Data Flow"
        A["Environment"] -->|"execute actions"| B["Transitions\n(obs, action, reward, next_obs, terminal)"]
        C["Data Collector"] -->|"collects"| B
        B -->|"add_sample()/add_path()"| D["ReplayBuffer"]
        D -->|"random_batch(batch_size)"| E["Training Loop"]
        E -->|"update networks"| F["Policy"]
        F -->|"get_action()"| A
    end
```

Sources: [rlkit/data_management/replay_buffer.py:4-95]()

## 2. Class Hierarchy

RLkit provides an abstract `ReplayBuffer` interface and several implementations, with special support for dictionary-based observations and goal-conditioned environments.

```mermaid
classDiagram
    class ReplayBuffer {
        <<interface>>
        +add_sample(obs, action, reward, next_obs, terminal)
        +terminate_episode()
        +num_steps_can_sample()
        +random_batch(batch_size)
        +add_path(path)
        +add_paths(paths)
    }
    
    ReplayBuffer <|-- SimpleReplayBuffer
    ReplayBuffer <|-- ObsDictReplayBuffer
    ObsDictReplayBuffer <|-- ObsDictRelabelingBuffer
    
    class ObsDictRelabelingBuffer {
        +goal_keys
        +observation_key
        +desired_goal_key
        +achieved_goal_key
        +fraction_goals_rollout_goals
        +fraction_goals_env_goals
        +_idx_to_future_obs_idx
        +add_path(path)
        +random_batch(batch_size)
    }
```

Sources: [rlkit/data_management/replay_buffer.py:4-95](), [rlkit/data_management/obs_dict_replay_buffer.py:7-324]()

## 3. ReplayBuffer Interface

The `ReplayBuffer` abstract base class defines the core interface that all replay buffer implementations must provide:

| Method | Description |
|--------|-------------|
| `add_sample(observation, action, reward, next_observation, terminal, **kwargs)` | Adds a single transition to the buffer |
| `terminate_episode()` | Signals that an episode has ended |
| `num_steps_can_sample()` | Returns the number of samples available in the buffer |
| `random_batch(batch_size)` | Samples a batch of transitions for training |
| `add_path(path)` | Adds an entire trajectory/path to the buffer |
| `add_paths(paths)` | Adds multiple trajectories |

The base implementation provides default functionality for `add_path` and `add_paths`, which call `add_sample` for each transition in the path(s) and then call `terminate_episode`.

Sources: [rlkit/data_management/replay_buffer.py:4-95]()

## 4. Goal-Conditioned Replay Buffers

### 4.1 ObsDictRelabelingBuffer

The `ObsDictRelabelingBuffer` is a specialized implementation for environments that use dictionary observations, particularly goal-conditioned environments. It supports:

- Storing observations as dictionaries with separate keys for different components
- Goal relabeling for Hindsight Experience Replay (HER)
- Maintaining indices to efficiently sample future states as goals

```python
def __init__(
        self,
        max_size,
        env,
        fraction_goals_rollout_goals=1.0,
        fraction_goals_env_goals=0.0,
        internal_keys=None,
        goal_keys=None,
        observation_key='observation',
        desired_goal_key='desired_goal',
        achieved_goal_key='achieved_goal',
):
    # ...
```

Key parameters:
- `max_size`: Maximum number of transitions to store
- `env`: Environment to sample goals from
- `fraction_goals_rollout_goals`: Fraction of goals to keep from original rollouts
- `fraction_goals_env_goals`: Fraction of goals to sample from environment
- `observation_key`, `desired_goal_key`, `achieved_goal_key`: Keys for accessing different parts of the observation

Sources: [rlkit/data_management/obs_dict_replay_buffer.py:7-86]()

### 4.2 Storage Structure

The `ObsDictRelabelingBuffer` uses an efficient storage structure:

```mermaid
flowchart TD
    subgraph "ObsDictRelabelingBuffer"
        A["_actions: np.array"] 
        B["_terminals: np.array"]
        C["_obs: dict of np.arrays"]
        D["_next_obs: dict of np.arrays"]
        E["_idx_to_future_obs_idx: list of np.arrays"]
    end

    F["add_path()"] -->|"store trajectory"| G["Storage Arrays"]
    G -->|"store indices for future states"| E
    H["random_batch()"] -->|"sample indices"| G
    H -->|"use to find future states"| E
```

- `_actions`: Numpy array storing actions
- `_terminals`: Binary array indicating terminal states
- `_obs` and `_next_obs`: Dictionaries of numpy arrays for observations
- `_idx_to_future_obs_idx`: List where each element stores indices of future observations

Sources: [rlkit/data_management/obs_dict_replay_buffer.py:66-89]()

### 4.3 Buffer Wrapping

When the buffer fills up, it handles "wrapping" around to overwrite old data:

```python
if self._top + path_len >= self.max_size:
    # Handle pre-wrap and post-wrap storage
    num_pre_wrap_steps = self.max_size - self._top
    # ...
    # Update future indices to account for wrap
    for i in range(self._top, self.max_size):
        self._idx_to_future_obs_idx[i] = np.hstack((
            # Pre-wrap indices
            np.arange(i, self.max_size),
            # Post-wrap indices
            np.arange(0, num_post_wrap_steps)
        ))
    # ...
```

Sources: [rlkit/data_management/obs_dict_replay_buffer.py:121-161]()

## 5. Hindsight Experience Replay (HER)

HER is a technique that works with the replay buffer to improve learning in sparse reward environments by relabeling goals in failed experiences.

### 5.1 Goal Relabeling Mechanism

The goal relabeling process occurs in the `random_batch` method:

```mermaid
flowchart TD
    A["random_batch(batch_size)"] -->|"1. Sample indices"| B["Basic batch"]
    B -->|"2. Determine goal distribution"| C["Goal distribution\n- Rollout goals: keep original\n- Env goals: sample new from env\n- Future goals: sample from future states"]
    C -->|"3. Replace goals in batch"| D["Relabeled batch"]
    D -->|"4. Recompute rewards"| E["Final batch with new rewards"]
    E -->|"5. Return for training"| F["HERTrainer"]
```

The method allocates the requested batch size among three types of goals:
1. **Original rollout goals**: Fraction determined by `fraction_goals_rollout_goals`
2. **Environment goals**: New goals sampled from environment, fraction determined by `fraction_goals_env_goals`
3. **Future goals**: Goals from future states in the same trajectory, fraction determined by remainder

Sources: [rlkit/data_management/obs_dict_replay_buffer.py:178-267]()

### 5.2 HER Trainer Integration

The `HERTrainer` class works with the relabeled batches from the replay buffer:

```python
def train_from_torch(self, data):
    obs = data['observations']
    next_obs = data['next_observations']
    goals = data['resampled_goals']
    data['observations'] = torch.cat((obs, goals), dim=1)
    data['next_observations'] = torch.cat((next_obs, goals), dim=1)
    self._base_trainer.train_from_torch(data)
```

This trainer modifies the observations to include the goals before passing the data to the base trainer.

Sources: [rlkit/torch/her/her.py:6-31]()

## 6. Usage in Training Loops

Replay buffers are integrated into training loops in algorithms. Here's how they typically function in the overall training process:

```mermaid
flowchart TD
    subgraph "Initialization"
        A["Create Replay Buffer"]
        B["Fill with initial experiences"]
    end
    
    subgraph "Training Loop"
        C["Sample batch from buffer"]
        D["Update networks via Trainer"]
        E["Collect new experiences"]
        
        C --> D
        D --> E
        E -->|"add_path()"| C
    end
    
    A --> B
    B --> C
```

For algorithms that use HER, the flow includes the goal relabeling step:

1. Sample batch with `random_batch()` from `ObsDictRelabelingBuffer`
2. Batch includes `resampled_goals` with the modified goals
3. `HERTrainer` concatenates observations with goals
4. Base trainer performs normal updates with the modified observations

Sources: [rlkit/torch/her/her.py:11-17]()

## 7. Implementation Notes

### 7.1 Future State Indexing

A key innovation in the `ObsDictRelabelingBuffer` is the maintenance of indices to future states, which enables efficient sampling of future goals:

```python
# Store pointers from each state to all future states in the same episode
for i in range(self._top, self._top + path_len):
    self._idx_to_future_obs_idx[i] = np.arange(i, self._top + path_len)
```

During sampling, these indices are used to randomly select future goals:

```python
# Select random future states as goals
future_obs_idxs = np.array([
    self._idx_to_future_obs_idx[ids][next_obs_idxs[i]]
    for i, ids in enumerate(future_indices)
])
```

Sources: [rlkit/data_management/obs_dict_replay_buffer.py:169-171](), [rlkit/data_management/obs_dict_replay_buffer.py:204-215]()

### 7.2 Image Observation Handling

The buffer has special handling for image observations to reduce memory usage:

```python
def preprocess_obs_dict(obs_dict):
    """Apply internal replay buffer representation changes: save images as bytes"""
    for obs_key, obs in obs_dict.items():
        if 'image' in obs_key and obs is not None:
            obs_dict[obs_key] = unnormalize_image(obs)
    return obs_dict
```

Images are stored as `uint8` (0-255) internally and converted to float (0-1) when sampled.

Sources: [rlkit/data_management/obs_dict_replay_buffer.py:297-314]()

## 8. Conclusion

Replay buffers in RLkit, particularly the `ObsDictRelabelingBuffer`, provide a robust foundation for off-policy learning algorithms. The specialized implementations enable advanced techniques like Hindsight Experience Replay, which can significantly improve sample efficiency in sparse reward environments.

The design prioritizes:
- Flexibility to handle different observation types
- Memory efficiency for large environments
- Integration with goal-conditioned learning
- Support for trajectory-based relabeling

These replay buffer implementations are key components that enable RLkit's support for various state-of-the-art RL algorithms.

---

# Page: Environment Interfaces

# Environment Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlkit/data_management/online_vae_replay_buffer.py](rlkit/data_management/online_vae_replay_buffer.py)
- [rlkit/data_management/shared_obs_dict_replay_buffer.py](rlkit/data_management/shared_obs_dict_replay_buffer.py)
- [rlkit/envs/goal_generation/pickup_goal_dataset.py](rlkit/envs/goal_generation/pickup_goal_dataset.py)
- [rlkit/envs/mujoco_image_env.py](rlkit/envs/mujoco_image_env.py)
- [rlkit/envs/wrappers.py](rlkit/envs/wrappers.py)

</details>



## Purpose and Scope

This document provides a technical overview of the environment interfaces in the RLkit codebase. Environment interfaces in RLkit serve as wrappers and specialized environment implementations that adapt standard environments to work with the reinforcement learning algorithms implemented in the framework. They handle tasks such as state normalization, history tracking, image processing, and goal conditioning.

For information about how these environments are used within algorithms, see [Core Framework](#2), and for information about how data is collected from these environments, see [Data Collection and Management](#4).

## Environment Wrapper Architecture

The environment wrappers in RLkit follow a composition pattern where a base wrapper class can be extended with specialized functionality. All wrappers implement the standard Gym interface.

```mermaid
classDiagram
    class Env {
        <<Gym>>
        +reset()
        +step(action)
        +render()
    }
    
    class ProxyEnv {
        +_wrapped_env
        +action_space
        +observation_space
        +reset()
        +step(action)
        +render()
        +horizon
        +terminate()
    }
    
    class HistoryEnv {
        +history_len
        +history: deque
        +_get_history()
    }
    
    class DiscretizeEnv {
        +idx_to_continuous_action
    }
    
    class NormalizedBoxEnv {
        +_reward_scale
        +_obs_mean
        +_obs_std
        +estimate_obs_stats()
        +_apply_normalize_obs()
    }
    
    class ImageMujocoEnv {
        +imsize
        +image_length
        +history_length
        +_image_observation()
        +_get_history()
    }
    
    class ImageMujocoWithObsEnv {
        +_get_obs()
    }
    
    Env <|-- ProxyEnv
    ProxyEnv <|-- HistoryEnv
    ProxyEnv <|-- DiscretizeEnv
    ProxyEnv <|-- NormalizedBoxEnv
    ProxyEnv <|-- ImageMujocoEnv
    ImageMujocoEnv <|-- ImageMujocoWithObsEnv
```

Sources: [rlkit/envs/wrappers.py:10-168](), [rlkit/envs/mujoco_image_env.py:13-148]()

## Base Environment Wrapper

### ProxyEnv

The `ProxyEnv` class is the foundation for all environment wrappers in RLkit. It forwards method calls to the wrapped environment and provides a consistent interface.

```mermaid
graph TD
    subgraph "ProxyEnv Methods"
        Reset["reset()"] --> WrappedReset["wrapped_env.reset()"]
        Step["step(action)"] --> WrappedStep["wrapped_env.step(action)"]
        Render["render()"] --> WrappedRender["wrapped_env.render()"]
        GetAttr["__getattr__(attr)"] --> WrappedGetAttr["getattr(wrapped_env, attr)"]
    end
```

Key features:
- Transparently delegates all method calls to the wrapped environment
- Preserves the action and observation spaces
- Provides access to the wrapped environment via the `wrapped_env` property
- Special handling for serialization to work with Gym's EzPickle

Sources: [rlkit/envs/wrappers.py:10-56]()

## Specialized Environment Wrappers

### HistoryEnv

`HistoryEnv` maintains a history of past observations, which is useful for handling partially observable environments or incorporating temporal dynamics.

Key features:
- Maintains a fixed-length history of observations in a deque
- Flattens the history into a single vector in the observation space
- Pads the history with zeros for the initial steps

Implementation details:
- Extends the observation space to accommodate the history (increased dimensionality)
- Automatically flattens the history when returning observations

Sources: [rlkit/envs/wrappers.py:59-92]()

### DiscretizeEnv

`DiscretizeEnv` converts a continuous action space into a discrete one by discretizing each action dimension into a fixed number of bins.

Key features:
- Creates a mapping from discrete indices to continuous actions
- Allows algorithms designed for discrete action spaces to work with continuous environments
- Handles multi-dimensional action spaces through Cartesian products of action ranges

Sources: [rlkit/envs/wrappers.py:95-111]()

### NormalizedBoxEnv

`NormalizedBoxEnv` normalizes actions, observations, and rewards, which is crucial for the stability of many reinforcement learning algorithms.

Key features:
- Normalizes actions to the range [-1, 1]
- Optionally normalizes observations using running mean and standard deviation
- Scales rewards by a configurable factor
- Provides a method to estimate observation statistics from a batch of observations

The normalization process:
```
# Action normalization (from [-1, 1] to original range)
scaled_action = lb + (action + 1) * 0.5 * (ub - lb)

# Observation normalization
normalized_obs = (obs - obs_mean) / (obs_std + epsilon)
```

Sources: [rlkit/envs/wrappers.py:114-168]()

## Image-Based Environments

RLkit provides specialized environment classes for working with image observations, particularly in the context of Mujoco environments.

### ImageMujocoEnv

`ImageMujocoEnv` wraps a Mujoco environment to provide image observations instead of or in addition to state observations.

```mermaid
graph TD
    subgraph "ImageMujocoEnv Pipeline"
        Sim["Mujoco Simulation"] --> Render["sim.render()"]
        Render --> Process["Process Image"]
        Process --> History["Add to History"]
        History --> Flatten["Flatten History"]
        Flatten --> Return["Return Observation"]
    end

    subgraph "Process Image"
        Convert["Convert to Grayscale (optional)"]
        Normalize["Normalize (optional)"]
        Transpose["Transpose (optional)"]
    end
```

Key features:
- Renders images from the Mujoco simulator at a configurable resolution
- Supports image processing operations: grayscale conversion, normalization, and transposition
- Maintains a history of recent images
- Configurable camera position and name

Sources: [rlkit/envs/mujoco_image_env.py:13-136]()

### ImageMujocoWithObsEnv

`ImageMujocoWithObsEnv` extends `ImageMujocoEnv` to include both image observations and state observations in the observation space.

Key features:
- Concatenates flattened image history with the original state observations
- Extends the observation space to accommodate both types of observations
- Useful when both visual and state information are needed for learning

Sources: [rlkit/envs/mujoco_image_env.py:137-148]()

## Goal-Conditioned Environments and VAE Integration

RLkit includes support for goal-conditioned environments, particularly those using images as goals, and integration with Variational Autoencoders (VAEs) for learning latent representations.

```mermaid
graph TD
    subgraph "Goal-Conditioned Environment Components"
        GoalEnv["Goal-Conditioned Environment"]
        ImageEnv["Image Environment"]
        VAEWrappedEnv["VAEWrappedEnv"]
        VAEDataset["VAE Dataset Generation"]
        OnlineVAEBuffer["OnlineVaeRelabelingBuffer"]
    end

    GoalEnv --> ImageEnv
    ImageEnv --> VAEWrappedEnv
    VAEDataset --> VAEWrappedEnv
    VAEWrappedEnv --> OnlineVAEBuffer
    
    subgraph "Data Flow"
        GenerateGoals["Generate Goals"] --> SampleGoal["Sample Goal"]
        SampleGoal --> EncodeGoal["Encode Goal (VAE)"]
        EncodeGoal --> SetEnvGoal["Set Environment Goal"]
        CollectTrajectory["Collect Trajectory"] --> EncodeTrajectory["Encode States (VAE)"]
        EncodeTrajectory --> RelabelGoals["Relabel Goals"]
    end
```

### VAE Dataset Generation

The framework provides utilities for generating datasets to train VAEs on environment images, which is crucial for learning compact latent representations.

Key components:
- `generate_vae_dataset_from_params()`: Generates a dataset of images from environment interactions
- `setup_pickup_image_env()`: Configures an image-based environment with presampled goals
- Support for caching datasets to disk for faster reuse

Sources: [rlkit/envs/goal_generation/pickup_goal_dataset.py:12-129]()

### Online VAE Replay Buffer

`OnlineVaeRelabelingBuffer` is a specialized replay buffer that integrates with VAE-wrapped environments:

Key features:
- Stores experiences with both raw image observations and VAE-encoded latent representations
- Supports goal relabeling in latent space
- Provides prioritization mechanisms based on VAE reconstruction probabilities
- Periodically refreshes latent encodings as the VAE is updated during training

Sources: [rlkit/data_management/online_vae_replay_buffer.py:16-310](), [rlkit/data_management/shared_obs_dict_replay_buffer.py:9-126]()

## Environment Integration with RL Algorithms

The environment interfaces in RLkit are designed to integrate seamlessly with the reinforcement learning algorithms. The diagram below shows the typical interaction flow:

```mermaid
sequenceDiagram
    participant Algorithm as "BaseRLAlgorithm"
    participant Env as "Environment Interface"
    participant Collector as "Data Collector"
    participant Buffer as "Replay Buffer"
    participant Trainer as "Trainer"
    
    Note over Algorithm,Env: Initialization Phase
    Algorithm->>Env: Initialize wrapped environment
    Algorithm->>Collector: Set exploration/evaluation collector
    Algorithm->>Buffer: Set replay buffer
    
    Note over Algorithm,Trainer: Training Loop
    loop Training Loop
        Algorithm->>Collector: collect_new_paths()
        activate Collector
        
        loop Episode
            Collector->>Env: step(action)
            Env-->>Collector: next_obs, reward, done, info
        end
        
        Collector->>Buffer: add_paths(paths)
        deactivate Collector
        
        Algorithm->>Buffer: random_batch(batch_size)
        Buffer-->>Algorithm: batch
        Algorithm->>Trainer: train_from_batch(batch)
    end
```

The environment interfaces play a critical role in:
1. Providing standardized observation and action spaces
2. Preprocessing observations (normalization, image processing, history tracking)
3. Postprocessing actions (denormalization, discretization)
4. Managing goal conditions and latent representations
5. Facilitating efficient data collection for replay buffers

Sources: [rlkit/envs/wrappers.py:10-168](), [rlkit/envs/mujoco_image_env.py:13-148](), [rlkit/data_management/online_vae_replay_buffer.py:16-310]()

## Summary

Environment interfaces in RLkit provide a flexible and extensible framework for adapting environments to the needs of different reinforcement learning algorithms. The key components include:

1. Base environment wrappers (`ProxyEnv`) for forwarding method calls
2. Specialized wrappers for state normalization, history tracking, and action discretization
3. Image-based environment wrappers for working with visual observations
4. Integration with goal-conditioned learning and VAEs for latent representations

These components enable RLkit to support a wide range of reinforcement learning scenarios, from simple state-based tasks to complex visual and goal-conditioned tasks.

---

# Page: Environment Wrappers

# Environment Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlkit/data_management/online_vae_replay_buffer.py](rlkit/data_management/online_vae_replay_buffer.py)
- [rlkit/data_management/shared_obs_dict_replay_buffer.py](rlkit/data_management/shared_obs_dict_replay_buffer.py)
- [rlkit/envs/goal_generation/pickup_goal_dataset.py](rlkit/envs/goal_generation/pickup_goal_dataset.py)
- [rlkit/envs/mujoco_image_env.py](rlkit/envs/mujoco_image_env.py)
- [rlkit/envs/wrappers.py](rlkit/envs/wrappers.py)

</details>



Environment wrappers in RLkit provide a modular way to modify environment behavior without changing the underlying environment implementation. They serve as middleware between reinforcement learning algorithms and environments, enabling preprocessing of observations, normalization of action spaces, maintenance of observation histories, and other custom behaviors.

For related environment interfaces, see [Goal-Conditioned Environments](#5.2) and [VAE-Wrapped Environments](#5.3).

## 1. Core Wrapper Classes

RLkit provides several core environment wrapper classes that serve as building blocks for more complex environment modifications.

### 1.1 ProxyEnv - Base Wrapper Class

The `ProxyEnv` class serves as the foundation for all environment wrappers in RLkit. It forwards method calls to the wrapped environment while allowing subclasses to override specific behaviors.

```mermaid
classDiagram
    class "Env (gym)" {
        +step(action)
        +reset()
        +render()
    }
    
    class "ProxyEnv" {
        -_wrapped_env
        +step(action)
        +reset()
        +render()
        +terminate()
        +wrapped_env
    }
    
    "Env (gym)" <|-- "ProxyEnv"
    "ProxyEnv" *-- "Env (gym)" : wraps
```

Sources: [rlkit/envs/wrappers.py:10-56]()

`ProxyEnv` provides:
- Transparent attribute access to the wrapped environment
- Method forwarding for standard environment methods (`step`, `reset`, `render`)
- Proper serialization support via custom `__getstate__` and `__setstate__` methods
- Access to the wrapped environment via the `wrapped_env` property

### 1.2 Wrapper Hierarchy

RLkit implements several specialized environment wrappers that build upon `ProxyEnv` to provide specific functionality:

```mermaid
classDiagram
    class "Env (gym)" {
        +step(action)
        +reset()
        +render()
    }
    
    class "ProxyEnv" {
        -_wrapped_env
        +step(action)
        +reset()
        +render()
        +terminate()
    }
    
    class "HistoryEnv" {
        -history_len
        -history: deque
        +step(action)
        +reset()
        -_get_history()
    }
    
    class "DiscretizeEnv" {
        -idx_to_continuous_action
        +step(action)
    }
    
    class "NormalizedBoxEnv" {
        -_reward_scale
        -_obs_mean
        -_obs_std
        +step(action)
        +estimate_obs_stats()
        -_apply_normalize_obs()
    }
    
    class "ImageMujocoEnv" {
        -imsize
        -history_length
        -history: deque
        +step(action)
        +reset()
        +get_image()
        -_image_observation()
    }
    
    "Env (gym)" <|-- "ProxyEnv"
    "ProxyEnv" <|-- "HistoryEnv"
    "ProxyEnv" <|-- "DiscretizeEnv"
    "ProxyEnv" <|-- "NormalizedBoxEnv"
    "ProxyEnv" <|-- "ImageMujocoEnv"
    "ImageMujocoEnv" <|-- "ImageMujocoWithObsEnv"
```

Sources: [rlkit/envs/wrappers.py](), [rlkit/envs/mujoco_image_env.py]()

## 2. Observation Modifiers

### 2.1 HistoryEnv - Maintaining Observation History

The `HistoryEnv` wrapper maintains a history of observations over multiple time steps, which is useful for environments where temporal information is important.

```mermaid
flowchart LR
    subgraph "HistoryEnv"
        E["Environment\nObservation"] --> H["History Deque\n(Fixed Length)"]
        H --> C["Concatenate\nObservations"]
        C --> F["Flattened\nHistory Vector"]
    end
    
    F --> A["Agent"]
    A --> AC["Action"]
    AC --> E
```

Sources: [rlkit/envs/wrappers.py:59-92]()

Key features:
- Maintains a fixed-length deque of recent observations
- Expands the observation space to contain multiple time steps
- Provides flattened history vectors as observations to the agent
- Pads history with zeros when insufficient observations are available

### 2.2 Image-Based Environment Wrappers

RLkit provides specialized wrappers for image-based environments, particularly for MuJoCo simulations.

#### 2.2.1 ImageMujocoEnv

`ImageMujocoEnv` renders the environment state as images and returns these as observations.

```mermaid
flowchart TD
    subgraph "ImageMujocoEnv"
        ME["MuJoCo\nEnvironment"] --> R["Render\nImage"]
        R --> P["Preprocess\n(Optional Grayscale,\nNormalize, Transpose)"]
        P --> H["History\nDeque"]
        H --> C["Concatenate\nImages"]
        C --> F["Flattened\nImage History"]
    end
    
    F --> A["Agent"]
    A --> AC["Action"]
    AC --> ME
```

Sources: [rlkit/envs/mujoco_image_env.py:13-136]()

Key features:
- Renders environment states as images using the MuJoCo renderer
- Configurable image size and camera viewpoint
- Optional image preprocessing: grayscale conversion, normalization, and transposition
- Maintains a history of recent images (similar to `HistoryEnv`)
- Provides utilities for retrieving and manipulating images

#### 2.2.2 ImageMujocoWithObsEnv

`ImageMujocoWithObsEnv` extends `ImageMujocoEnv` to include both image observations and the original state observations.

```mermaid
flowchart TD
    subgraph "ImageMujocoWithObsEnv"
        ME["MuJoCo\nEnvironment"] --> R["Render\nImage"]
        ME --> S["State\nObservation"]
        R --> P["Image\nPreprocessing"]
        P --> H["Image\nHistory"]
        H --> FI["Flattened\nImages"]
        S --> FI
        FI --> CO["Combined\nObservation"]
    end
    
    CO --> A["Agent"]
    A --> AC["Action"]
    AC --> ME
```

Sources: [rlkit/envs/mujoco_image_env.py:137-148]()

## 3. Action Space Modifiers

### 3.1 DiscretizeEnv - Discretizing Continuous Actions

`DiscretizeEnv` converts a continuous action space into a discrete one by dividing each action dimension into bins.

```mermaid
flowchart LR
    subgraph "DiscretizeEnv"
        DA["Discrete\nAction Index"] --> L["Lookup in\nMapping Table"]
        L --> CA["Continuous\nAction Vector"]
    end
    
    A["Agent"] --> DA
    CA --> E["Environment"]
    E --> O["Observation"]
    O --> A
```

Sources: [rlkit/envs/wrappers.py:95-111]()

Key features:
- Creates a discrete action space by dividing each continuous dimension into bins
- Maintains a mapping from discrete indices to continuous action vectors
- Converts agent's discrete actions to continuous actions before passing to the environment

### 3.2 NormalizedBoxEnv - Normalizing Continuous Action Spaces

`NormalizedBoxEnv` normalizes continuous action spaces to the range [-1, 1] and optionally normalizes observations and scales rewards.

```mermaid
flowchart TD
    subgraph "NormalizedBoxEnv"
        A["Agent\nAction\n[-1, 1]"] --> S["Scale to\nOriginal Range"]
        S --> C["Clip to\nAction Bounds"]
        C --> E["Environment"]
        E --> O["Raw\nObservation"]
        O --> N["Normalize\n(Optional)"]
        E --> R["Reward"]
        R --> RS["Scale\n(Optional)"]
    end
    
    N --> AG["Agent"]
    RS --> AG
    AG --> A
```

Sources: [rlkit/envs/wrappers.py:114-168]()

Key features:
- Normalizes action space to [-1, 1] range for easier learning
- Scales agent actions back to the environment's expected range
- Optionally normalizes observations using a running mean and standard deviation
- Provides a method to estimate observation statistics from a batch of observations
- Optionally scales rewards by a constant factor

## 4. Integration with Other RLkit Components

Environment wrappers are designed to work seamlessly with other components of the RLkit framework, particularly with data collection and algorithm classes.

```mermaid
flowchart TD
    subgraph "RLkit System"
        subgraph "Environment Layer"
            BE["Base\nEnvironment"]
            BW["Base\nWrapper\n(ProxyEnv)"]
            SW["Specialized\nWrappers"]
            
            BE --> BW
            BW --> SW
        end
        
        subgraph "Data Collection Layer"
            DC["Data\nCollectors"]
            PC["Path\nCollectors"]
            RB["Replay\nBuffers"]
            
            DC --> PC
            PC --> RB
        end
        
        subgraph "Algorithm Layer"
            BA["Base\nAlgorithm"]
            OA["Online\nAlgorithm"]
            TR["Trainers"]
            
            BA --> OA
            OA --> TR
        end
        
        SW --> DC
        RB --> OA
    end
```

Sources: [rlkit/envs/wrappers.py](), [rlkit/envs/mujoco_image_env.py]()

Wrappers are particularly important for:
- Image-based environments where preprocessing is required
- Environments with continuous action spaces that need normalization
- Tasks requiring temporal context through observation history
- Integration with specialized components like VAE-based representation learning

For more specialized environment wrappers related to goal-conditioned reinforcement learning, see [Goal-Conditioned Environments](#5.2), and for VAE-based wrappers, see [VAE-Wrapped Environments](#5.3).

## 5. Common Usage Patterns

### 5.1 Observation Normalization

```python
# Create a normalized environment
env = NormalizedBoxEnv(
    gym.make('HalfCheetah-v2'),
    reward_scale=1.0,
    obs_mean=None,  # Will be estimated from data
    obs_std=None    # Will be estimated from data
)

# Collect some rollouts
observations = []
for _ in range(10):
    obs = env.reset()
    done = False
    while not done:
        action = env.action_space.sample()
        next_obs, reward, done, info = env.step(action)
        observations.append(next_obs)
        obs = next_obs

# Estimate observation statistics from collected data
env.estimate_obs_stats(np.array(observations))
```

Sources: [rlkit/envs/wrappers.py:114-168]()

### 5.2 Creating Image-Based Environments

```python
# Create a base MuJoCo environment
base_env = gym.make('Ant-v2')

# Wrap it to return image observations
image_env = ImageMujocoEnv(
    base_env,
    imsize=84,
    keep_prev=2,  # Keep 2 previous frames (3 frames total)
    camera_name=None,  # Use default camera
    grayscale=True,
    normalize=True
)

# Further wrap it to include both images and state
image_with_state_env = ImageMujocoWithObsEnv(image_env)
```

Sources: [rlkit/envs/mujoco_image_env.py:13-148]()

## 6. Summary

RLkit's environment wrappers provide a flexible and modular approach to modifying environment behavior. Key wrappers include:

| Wrapper Class | Purpose | Key Features |
|---------------|---------|--------------|
| `ProxyEnv` | Base wrapper class | Method forwarding, attribute access, serialization |
| `HistoryEnv` | Maintain observation history | Fixed-length history, flattened history vectors |
| `DiscretizeEnv` | Discretize continuous actions | Binning continuous dimensions, index-to-action mapping |
| `NormalizedBoxEnv` | Normalize action/observation spaces | Action space in [-1, 1], observation normalization, reward scaling |
| `ImageMujocoEnv` | Render and process images | MuJoCo rendering, image preprocessing, image history |
| `ImageMujocoWithObsEnv` | Combine images and state | Combined image and state observations |

These wrappers can be composed to create complex environment modifications, enabling easier implementation of reinforcement learning algorithms across a variety of tasks.

Sources: [rlkit/envs/wrappers.py](), [rlkit/envs/mujoco_image_env.py]()

---

# Page: Goal-Conditioned Environments

# Goal-Conditioned Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/HER.md](docs/HER.md)
- [docs/TDMs.md](docs/TDMs.md)
- [docs/images/FetchReach-v1_HER-TD3.png](docs/images/FetchReach-v1_HER-TD3.png)
- [docs/images/SawyerReachXYZEnv-v0_HER-TD3.png](docs/images/SawyerReachXYZEnv-v0_HER-TD3.png)
- [examples/her/her_td3_multiworld_sawyer_reach.py](examples/her/her_td3_multiworld_sawyer_reach.py)
- [rlkit/exploration_strategies/base.py](rlkit/exploration_strategies/base.py)
- [rlkit/exploration_strategies/gaussian_and_epsilon_strategy.py](rlkit/exploration_strategies/gaussian_and_epsilon_strategy.py)
- [rlkit/exploration_strategies/ou_strategy.py](rlkit/exploration_strategies/ou_strategy.py)

</details>



## Purpose and Scope

This document explains goal-conditioned environments in RLkit, which are specialized environments designed for goal-oriented reinforcement learning tasks. Goal-conditioned environments allow agents to learn policies that can achieve different goals, making them suitable for tasks with sparse rewards and for algorithms like Hindsight Experience Replay (HER).

For information about HER implementation details, see [Hindsight Experience Replay](#3.4). For information about specialized VAE-wrapped environments, see [VAE-Wrapped Environments](#5.3).

## Overview of Goal-Conditioned Environments

Goal-conditioned environments in RLkit are structured to have a well-defined goal space separate from the state space. This separation enables algorithms to manipulate goals independently from states, which is essential for techniques like goal relabeling.

```mermaid
flowchart TD
    subgraph "Goal-Conditioned Environment Structure"
        StateObs["State Observation"]
        DesiredGoal["Desired Goal"]
        AchievedGoal["Achieved Goal"]
        
        EnvInterface["Environment Interface"] --> StateObs
        EnvInterface --> DesiredGoal
        EnvInterface --> AchievedGoal
        
        StateObs --> Agent["Policy Agent"]
        DesiredGoal --> Agent
        
        Agent --> Action["Action"]
        Action --> EnvInterface
        
        AchievedGoal -. "Compared for\nreward calculation" .-> DesiredGoal
    end
```

Sources: [examples/her/her_td3_multiworld_sawyer_reach.py:29-33]()

## Key Components

### Observation Dictionary Structure

In goal-conditioned environments, observations are typically structured as dictionaries with specific keys:

| Component | Description | Example Key |
|-----------|-------------|-------------|
| State Observation | The current state of the environment | `'state_observation'` or `'observation'` |
| Desired Goal | The goal that the agent should achieve | `'state_desired_goal'` or `'desired_goal'` |
| Achieved Goal | The goal that would be achieved at the current state | `'state_achieved_goal'` or `'achieved_goal'` |

These keys are used throughout the codebase to index into the observation dictionary and extract the relevant information.

Sources: [examples/her/her_td3_multiworld_sawyer_reach.py:31-33]()

### Specialized Path Collectors

RLkit provides specialized path collectors for goal-conditioned environments:

```mermaid
classDiagram
    class PathCollector {
        +collect_new_paths()
        +get_epoch_paths()
    }
    
    class GoalConditionedPathCollector {
        +observation_key
        +desired_goal_key
        +get_goal_dict()
    }
    
    PathCollector <|-- GoalConditionedPathCollector
    
    GoalConditionedPathCollector <|-- VAEWrappedEnvPathCollector
    
    note for GoalConditionedPathCollector "Handles goal-conditioned observation dictionaries"
```

The `GoalConditionedPathCollector` is designed to work with goal-conditioned environments and extracts the appropriate observation and goal information for policy evaluation.

Sources: [examples/her/her_td3_multiworld_sawyer_reach.py:94-105]()

### Specialized Replay Buffers

Goal-conditioned environments often use specialized replay buffers that can handle dictionaries of observations and perform goal relabeling:

```mermaid
classDiagram
    class ReplayBuffer {
        +add_sample()
        +random_batch()
    }
    
    class ObsDictReplayBuffer {
        +observation_key
        +desired_goal_key
        +achieved_goal_key
    }
    
    class ObsDictRelabelingBuffer {
        +fraction_goals_rollout_goals
        +fraction_goals_env_goals
        +_sample_goals()
        +_next_obs_dict_to_goal_dict()
    }
    
    ReplayBuffer <|-- ObsDictReplayBuffer
    ObsDictReplayBuffer <|-- ObsDictRelabelingBuffer
    
    note for ObsDictRelabelingBuffer "Used for HER-style goal relabeling"
```

`ObsDictRelabelingBuffer` is particularly important as it enables goal relabeling, which is crucial for algorithms like HER to learn effectively from sparse rewards.

Sources: [examples/her/her_td3_multiworld_sawyer_reach.py:77-83](), [docs/HER.md:17-18]()

## Integration with Algorithms

### Hindsight Experience Replay (HER)

HER is specifically designed to work with goal-conditioned environments. The key insight of HER is to relabel failed attempts with achieved goals, effectively turning failures into successful experiences.

```mermaid
sequenceDiagram
    participant Environment
    participant Agent
    participant ReplayBuffer as ObsDictRelabelingBuffer
    participant Trainer as HERTrainer
    
    Environment->>Agent: Observation + Desired Goal
    Agent->>Environment: Action
    Environment->>ReplayBuffer: Store (s, a, r, s', goal)
    note over ReplayBuffer: Original experience stored
    
    loop Training
        ReplayBuffer->>ReplayBuffer: Sample batch
        ReplayBuffer->>ReplayBuffer: Relabel goals
        ReplayBuffer->>Trainer: Relabeled batch
        Trainer->>Agent: Update policy
    end
```

In RLkit, HER is implemented by wrapping another trainer (like TD3Trainer) with a `HERTrainer`:

Sources: [examples/her/her_td3_multiworld_sawyer_reach.py:84-93](), [docs/HER.md:20-55]()

## Example Usage

Below is an example of setting up a goal-conditioned environment with HER in RLkit:

```python
# Set up environment
eval_env = gym.make('SawyerReachXYZEnv-v0')
expl_env = gym.make('SawyerReachXYZEnv-v0')
observation_key = 'state_observation'
desired_goal_key = 'state_desired_goal'
achieved_goal_key = desired_goal_key.replace("desired", "achieved")

# Set up replay buffer
replay_buffer = ObsDictRelabelingBuffer(
    env=eval_env,
    observation_key=observation_key,
    desired_goal_key=desired_goal_key,
    achieved_goal_key=achieved_goal_key,
    fraction_goals_rollout_goals=0.2,  # Fraction of goals from the same rollout
    fraction_goals_env_goals=0.0,      # Fraction of goals sampled from the env
)

# Set up path collectors
eval_path_collector = GoalConditionedPathCollector(
    eval_env,
    policy,
    observation_key=observation_key,
    desired_goal_key=desired_goal_key,
)
expl_path_collector = GoalConditionedPathCollector(
    expl_env,
    expl_policy,
    observation_key=observation_key,
    desired_goal_key=desired_goal_key,
)

# Set up trainer with HER
trainer = TD3Trainer(policy=policy, qf1=qf1, qf2=qf2, ...)
trainer = HERTrainer(trainer)

# Set up algorithm
algorithm = TorchBatchRLAlgorithm(
    trainer=trainer,
    exploration_env=expl_env,
    evaluation_env=eval_env,
    exploration_data_collector=expl_path_collector,
    evaluation_data_collector=eval_path_collector,
    replay_buffer=replay_buffer,
)
```

Sources: [examples/her/her_td3_multiworld_sawyer_reach.py:29-116]()

## Creating a Goal-Conditioned Environment

To create a goal-conditioned environment in RLkit, your environment should have:

1. An observation space that includes separate components for state, desired goal, and achieved goal
2. A way to compute rewards based on the achieved goal and desired goal
3. A way to sample goals for exploration

For example, the `SawyerReachXYZEnv-v0` from the multiworld package is a goal-conditioned environment where the agent must move a Sawyer robot's end effector to a target position in 3D space.

Sources: [examples/her/her_td3_multiworld_sawyer_reach.py:26-30]()

## Using Exploration Strategies with Goal-Conditioned Environments

When using goal-conditioned environments, exploration strategies need to be applied to the output of a policy that receives both state and goal inputs:

```mermaid
flowchart LR
    subgraph "Exploration With Goal-Conditioned Policies"
        State["State"] --> ConcatInput["Concatenated Input"]
        Goal["Goal"] --> ConcatInput
        ConcatInput --> Policy["Policy"]
        Policy --> RawAction["Raw Action"]
        RawAction --> ExplorationStrategy["Exploration Strategy"]
        ExplorationStrategy --> FinalAction["Final Action"]
    end
```

RLkit provides several exploration strategies that can be used with goal-conditioned environments:

| Exploration Strategy | Description |
|---------------------|-------------|
| `GaussianAndEpsilonStrategy` | Combines Gaussian noise with random actions |
| `OUStrategy` | Ornstein-Uhlenbeck process for time-correlated noise |

Sources: [examples/her/her_td3_multiworld_sawyer_reach.py:34-39](), [rlkit/exploration_strategies/base.py:28-46](), [rlkit/exploration_strategies/gaussian_and_epsilon_strategy.py:6-32](), [rlkit/exploration_strategies/ou_strategy.py:7-59]()

## Performance Expectations

When using goal-conditioned environments with appropriate algorithms like HER, you can expect learning to be more sample-efficient, especially in sparse reward settings. For example, when running HER with TD3 on the Sawyer reach environment, you can expect:

- Fast learning within ~100 epochs
- Final performance reaching an average return of ~3000
- Some performance variability between epochs

Sources: [examples/her/her_td3_multiworld_sawyer_reach.py:1-8](), [docs/HER.md:4-7]()

## Summary

Goal-conditioned environments in RLkit provide a framework for learning policies that can achieve different goals. They are designed to work with specialized components like `GoalConditionedPathCollector` and `ObsDictRelabelingBuffer`, and are especially useful with algorithms like HER that leverage goal relabeling for efficient learning from sparse rewards.

Understanding the structure and components of goal-conditioned environments is essential for implementing complex reinforcement learning tasks that involve achieving specific goals rather than just maximizing general rewards.

---

# Page: VAE-Wrapped Environments

# VAE-Wrapped Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/SkewFit.md](docs/SkewFit.md)
- [docs/images/her_dqn.png](docs/images/her_dqn.png)
- [docs/images/her_td3_sawyer_reacher.png](docs/images/her_td3_sawyer_reacher.png)
- [docs/images/skewfit_door.png](docs/images/skewfit_door.png)
- [docs/images/skewfit_pickup.png](docs/images/skewfit_pickup.png)
- [docs/images/skewfit_pusher.png](docs/images/skewfit_pusher.png)
- [rlkit/launchers/skewfit_experiments.py](rlkit/launchers/skewfit_experiments.py)
- [rlkit/samplers/data_collector/vae_env.py](rlkit/samplers/data_collector/vae_env.py)

</details>



This document describes VAE-Wrapped Environments in RLkit, which are environments that use Variational Autoencoders (VAEs) to encode observations (typically images) into a lower-dimensional latent space for reinforcement learning algorithms. For information about goal-conditioned environments in general, see [Goal-Conditioned Environments](#5.2).

## Purpose and Overview

VAE-Wrapped Environments serve as a bridge between high-dimensional observation spaces (such as images) and reinforcement learning algorithms by:

1. Encoding raw observations into a compressed latent representation
2. Enabling goal-conditioned learning in this latent space
3. Supporting visualization by decoding latent vectors back to observations
4. Providing mechanism for state-covering exploration (as used in Skew-Fit)

The core implementation is the `VAEWrappedEnv` class, which wraps an environment (typically an `ImageEnv`) and uses a trained VAE to encode observations and goals.

Sources: [rlkit/envs/vae_wrapper.py](), [rlkit/launchers/skewfit_experiments.py:302-407]()

## Architecture

VAE-Wrapped Environments fit into the overall RLkit architecture as follows:

```mermaid
graph TD
    subgraph "VAE-Wrapped Environment System"
        VAEWrappedEnv["VAEWrappedEnv"]
        VAE["VAE (ConvVAE)"]
        ImageEnv["ImageEnv"]
        BaseEnv["Base Environment (e.g., SawyerEnv)"]
        VAEPathCollector["VAEWrappedEnvPathCollector"]
        
        BaseEnv --> ImageEnv
        ImageEnv --> VAEWrappedEnv
        VAE --> VAEWrappedEnv
        VAEWrappedEnv --> VAEPathCollector
    end
    
    subgraph "Higher-Level Components"
        SkewFit["Skew-Fit Algorithm"]
        OnlineVAE["OnlineVaeAlgorithm"]
        HER["Hindsight Experience Replay"]
        ReplayBuffer["OnlineVaeRelabelingBuffer"]
        
        VAEWrappedEnv --> ReplayBuffer
        VAEPathCollector --> OnlineVAE
        ReplayBuffer --> OnlineVAE
        VAE --> OnlineVAE
        OnlineVAE --> SkewFit
        HER --> SkewFit
    end
    
    subgraph "RLkit Core"
        TorchBatchRLAlgo["TorchBatchRLAlgorithm"]
        OnlineVAE --> TorchBatchRLAlgo
    end
```

The internal structure of the VAE-Wrapped Environment consists of:

```mermaid
classDiagram
    class VAEWrappedEnv {
        +env: ImageEnv
        +vae: VAE
        +observation_key: str
        +desired_goal_key: str
        +achieved_goal_key: str
        +goal_sampling_mode: str
        +decode_goals: bool
        +render_goals: bool
        +render_rollouts: bool
        +reward_params: dict
        +presampled_goals: dict
        +goal_space: Box
        +get_diagnostics()
        +get_goal_diagnostics()
        +get_contextual_diagnostics()
        +sample_goals()
        +compute_rewards()
        +get_env_state()
        +set_env_state()
        +reset()
        +step()
    }
    
    class ImageEnv {
        +wrapped_env: GymEnv
        +imsize: int
        +transpose: bool
        +normalize: bool
        +init_camera: function
        +presampled_goals: dict
        +reset()
        +step()
        +_get_obs()
        +render()
    }
    
    class VAE {
        +encode()
        +decode()
        +forward()
        +logprob()
    }
    
    class VAEWrappedEnvPathCollector {
        +goal_sampling_mode: str
        +env: VAEWrappedEnv
        +policy
        +decode_goals: bool
        +collect_new_paths()
    }
    
    VAEWrappedEnv o-- ImageEnv
    VAEWrappedEnv o-- VAE
    VAEWrappedEnvPathCollector o-- VAEWrappedEnv
```

Sources: [rlkit/envs/vae_wrapper.py](), [rlkit/samplers/data_collector/vae_env.py](), [rlkit/launchers/skewfit_experiments.py:302-407]()

## Key Components

### VAEWrappedEnv

The `VAEWrappedEnv` is the core class that wraps an environment (typically an `ImageEnv`) and handles:

1. Encoding/decoding observations and goals using the VAE
2. Sampling goals from different distributions
3. Computing rewards based on the latent space distances
4. Converting between observation spaces and latent spaces

Key attributes include:

| Attribute | Description |
|-----------|-------------|
| `env` | The wrapped environment (typically an `ImageEnv`) |
| `vae` | The variational autoencoder model used for encoding/decoding |
| `observation_key` | Key for accessing observations in the observation dictionary |
| `desired_goal_key` | Key for accessing desired goals in the observation dictionary |
| `achieved_goal_key` | Key for accessing achieved goals in the observation dictionary |
| `goal_sampling_mode` | Method for sampling goals, e.g., `'reset_of_env'`, `'vae_prior'`, `'vae_prior_params'` |
| `decode_goals` | Whether to decode goals from latent space to observation space |
| `presampled_goals` | Dictionary of presampled goals for efficient goal sampling |

Sources: [rlkit/envs/vae_wrapper.py](), [rlkit/launchers/skewfit_experiments.py:302-407]()

### VAEWrappedEnvPathCollector

The `VAEWrappedEnvPathCollector` extends the `GoalConditionedPathCollector` class to work specifically with VAE-wrapped environments. It handles:

1. Setting the goal sampling mode for the environment
2. Configuring whether goals should be decoded
3. Collecting paths (trajectories) from the environment using a policy

Sources: [rlkit/samplers/data_collector/vae_env.py:1-21]()

## Goal Sampling Modes

VAE-Wrapped Environments support different strategies for sampling goals:

| Mode | Description |
|------|-------------|
| `'reset_of_env'` | Use the goal provided by the environment's reset function |
| `'vae_prior'` | Sample from the VAE's prior distribution (typically a standard normal) |
| `'vae_prior_params'` | Sample from a parameterized distribution over the VAE's latent space |
| `'presampled'` | Select from precomputed goals |
| `'custom_goal_sampler'` | Use a custom function to sample goals (e.g., from a replay buffer) |

The goal sampling mode can be dynamically changed during training to implement exploration strategies like Skew-Fit.

Sources: [rlkit/launchers/skewfit_experiments.py:447-564]()

## Integration with Skew-Fit

VAE-Wrapped Environments are a critical component of the Skew-Fit algorithm, which is designed for state-covering exploration. The integration works as follows:

```mermaid
graph TD
    subgraph "Skew-Fit System"
        SkewFit["Skew-Fit Algorithm"]
        OnlineVAE["OnlineVaeAlgorithm"]
        VAETrainer["ConvVAETrainer"]
        VAE["ConvVAE"]
        VAEEnv["VAEWrappedEnv"]
        ReplayBuffer["OnlineVaeRelabelingBuffer"]
        PathCollector["VAEWrappedEnvPathCollector"]
        
        VAE --> VAEEnv
        VAE --> VAETrainer
        VAEEnv --> PathCollector
        PathCollector --> OnlineVAE
        VAETrainer --> OnlineVAE
        ReplayBuffer --> OnlineVAE
        OnlineVAE --> SkewFit
    end
    
    subgraph "Data Flow"
        CollectExperience["Collect Experience"]
        UpdateVAE["Update VAE"]
        UpdatePolicy["Update Policy"]
        SampleGoals["Sample Goals with Skewed Distribution"]
        
        CollectExperience --> UpdateVAE
        UpdateVAE --> UpdatePolicy
        UpdatePolicy --> SampleGoals
        SampleGoals --> CollectExperience
    end
```

In Skew-Fit:
1. The VAE encodes high-dimensional observations into a latent space
2. Goals are sampled from this latent space using a skewed distribution to encourage exploration of rare states
3. The replay buffer stores experiences with both original goals and relabeled goals
4. The VAE is continuously updated during training to improve the latent representation

Sources: [rlkit/launchers/skewfit_experiments.py:446-565](), [docs/SkewFit.md:1-33]()

## Setting Up a VAE-Wrapped Environment

The `get_envs` function in `skewfit_experiments.py` shows how to create a VAE-wrapped environment:

1. Load a trained VAE model
2. Create a base environment (e.g., a robotic manipulation environment)
3. Wrap it with an `ImageEnv` to handle image observations
4. Wrap the `ImageEnv` with `VAEWrappedEnv`
5. Configure reward parameters and goal sampling options

```python
# Simplified example based on get_envs function
env = gym.make('SawyerPushEnv-v0')  # Base environment
image_env = ImageEnv(env, imsize=84, init_camera=init_camera)
vae_env = VAEWrappedEnv(
    image_env,
    vae,
    imsize=84,
    decode_goals=True,
    render_goals=True,
    render_rollouts=True,
    reward_params={'type': 'latent_distance'},
)
```

Sources: [rlkit/launchers/skewfit_experiments.py:300-407]()

## Usage in Training Algorithms

VAE-Wrapped Environments are typically used with the following RLkit components:

1. **OnlineVaeAlgorithm**: Manages the overall training process for algorithms like Skew-Fit
2. **VAEWrappedEnvPathCollector**: Collects trajectories from the VAE-wrapped environment
3. **OnlineVaeRelabelingBuffer**: Stores experiences and handles goal relabeling
4. **HERTrainer**: Implements Hindsight Experience Replay for efficient learning

A typical training setup using Skew-Fit with VAE-wrapped environments includes:

```python
# Simplified example based on skewfit_experiment function
algorithm = OnlineVaeAlgorithm(
    trainer=trainer,  # RL algorithm trainer (e.g., SAC)
    exploration_env=vae_env,
    evaluation_env=vae_env,
    exploration_data_collector=expl_path_collector,
    evaluation_data_collector=eval_path_collector,
    replay_buffer=replay_buffer,
    vae=vae,
    vae_trainer=vae_trainer,
    max_path_length=max_path_length,
)
```

Sources: [rlkit/launchers/skewfit_experiments.py:546-558]()

## Temporary Mode Functionality

VAE-Wrapped Environments include a `temporary_mode` context manager that allows for temporarily changing environment settings:

```python
# Example of temporary_mode usage
with temporary_mode(vae_env, mode='video_env'):
    dump_video(vae_env, policy, filename, rollout_function)
```

This is particularly useful for visualization, rendering, and evaluation where you want to temporarily modify the environment's behavior without affecting the training configuration.

Sources: [rlkit/launchers/skewfit_experiments.py:598-613](), [rlkit/envs/vae_wrapper.py]()

## Conclusion

VAE-Wrapped Environments provide a crucial interface for algorithms that need to operate in latent spaces, particularly for image-based reinforcement learning tasks. They enable:

1. Efficient representation learning through VAEs
2. Goal-conditioned reinforcement learning in latent spaces
3. State-covering exploration via methods like Skew-Fit
4. Visualization and debugging of latent space representations

These components form the foundation for algorithms like Skew-Fit and RIG (Reinforcement Learning with Imagined Goals) that have demonstrated significant advances in self-supervised reinforcement learning.

---

# Page: Policies and Exploration

# Policies and Exploration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/her/her_td3_multiworld_sawyer_reach.py](examples/her/her_td3_multiworld_sawyer_reach.py)
- [rlkit/data_management/simple_replay_buffer.py](rlkit/data_management/simple_replay_buffer.py)
- [rlkit/exploration_strategies/base.py](rlkit/exploration_strategies/base.py)
- [rlkit/exploration_strategies/gaussian_and_epsilon_strategy.py](rlkit/exploration_strategies/gaussian_and_epsilon_strategy.py)
- [rlkit/exploration_strategies/ou_strategy.py](rlkit/exploration_strategies/ou_strategy.py)
- [rlkit/torch/distributions.py](rlkit/torch/distributions.py)
- [rlkit/torch/smac/pearl.py](rlkit/torch/smac/pearl.py)

</details>



This document covers the policy implementations and exploration strategies used in RLkit. Policies are responsible for selecting actions in environments, while exploration strategies encourage agents to explore the state space effectively during training. For information about specific algorithm implementations that use these policies, see [Algorithm Implementations](#3).

## 1. Policy Architecture

In reinforcement learning, policies map observations to actions. RLkit provides several policy implementations with a flexible architecture that supports both deterministic and stochastic policies.

```mermaid
classDiagram
    class Policy {
        <<interface>>
        +get_action(observation)
        +reset()
    }
    
    class ExplorationPolicy {
        <<interface>>
        +get_action(observation)
        +reset()
    }
    
    class TorchPolicy {
        <<interface>>
        +forward(observation)
        +get_action(observation)
    }
    
    class MlpPolicy {
        +hidden_sizes
        +forward(observation)
    }
    
    class TanhMlpPolicy {
        +forward(observation)
        +get_actions(observation)
    }
    
    class PolicyWrappedWithExplorationStrategy {
        -exploration_strategy
        -policy
        -t
        +get_action(observation)
        +reset()
        +set_num_steps_total(t)
    }
    
    Policy <|-- ExplorationPolicy
    Policy <|-- TorchPolicy
    TorchPolicy <|-- MlpPolicy
    MlpPolicy <|-- TanhMlpPolicy
    ExplorationPolicy <|-- PolicyWrappedWithExplorationStrategy
```

Sources: [rlkit/exploration_strategies/base.py:28-46]()

### 1.1 Core Policy Types

RLkit implements several types of policies:

1. **Deterministic Policies**: Return a fixed action for a given state
2. **Stochastic Policies**: Return a distribution over actions
3. **MLP-Based Policies**: Implement neural networks with multi-layer perceptrons

The most common policy implementation in the examples is `TanhMlpPolicy`, which uses an MLP network followed by a tanh activation to bound the action space.

```python
# Example policy initialization from HER-TD3
policy = TanhMlpPolicy(
    input_size=obs_dim + goal_dim,
    output_size=action_dim,
    hidden_sizes=[400, 300],
)
```

Sources: [examples/her/her_td3_multiworld_sawyer_reach.py:63-67]()

## 2. Probability Distributions

RLkit provides custom probability distributions for use in stochastic policies. These distributions extend PyTorch's distribution classes with additional functionality needed for RL algorithms.

```mermaid
classDiagram
    class TorchDistribution {
        <<interface>>
        +sample()
        +log_prob(value)
        +entropy()
    }
    
    class Distribution {
        <<interface>>
        +sample_and_logprob()
        +rsample_and_logprob()
        +mle_estimate()
        +get_diagnostics()
    }
    
    class TorchDistributionWrapper {
        -distribution
        +sample()
        +rsample()
        +log_prob(value)
    }
    
    class Delta {
        -value
        +sample()
        +rsample()
        +mean
    }
    
    class TanhNormal {
        -normal_mean
        -normal_std
        -normal
        +sample()
        +rsample()
        +log_prob(value, pre_tanh_value)
    }
    
    class MultivariateDiagonalNormal {
        +get_diagnostics()
        +sample()
        +rsample()
    }
    
    TorchDistribution <|-- Distribution
    Distribution <|-- TorchDistributionWrapper
    Distribution <|-- Delta
    Distribution <|-- TanhNormal
    TorchDistributionWrapper <|-- MultivariateDiagonalNormal
```

Sources: [rlkit/torch/distributions.py:17-32](), [rlkit/torch/distributions.py:95-117](), [rlkit/torch/distributions.py:312-438]()

### 2.1 Key Distributions

The most important distributions in RLkit include:

1. **Delta**: A deterministic distribution that always returns the same value
   
2. **TanhNormal**: Represents a distribution where:
   - Z ~ Normal(mean, std)
   - X = tanh(Z)
   
   This distribution is widely used in algorithms like SAC, as it naturally bounds the action space to [-1, 1].

3. **MultivariateDiagonalNormal**: A multivariate normal with diagonal covariance matrix, commonly used in continuous action spaces.

Sources: [rlkit/torch/distributions.py:152-176]()

## 3. Exploration Strategies

Exploration strategies encourage agents to explore the state space by adding noise or randomness to the policy's actions. RLkit implements a flexible hierarchy of exploration strategies.

```mermaid
classDiagram
    class ExplorationStrategy {
        <<interface>>
        +get_action(t, observation, policy)
        +reset()
    }
    
    class RawExplorationStrategy {
        <<interface>>
        +get_action_from_raw_action(action)
        +get_action(t, policy, observation)
        +reset()
    }
    
    class OUStrategy {
        -mu
        -theta
        -sigma
        -state
        +reset()
        +evolve_state()
        +get_action_from_raw_action(action, t)
    }
    
    class GaussianAndEpsilonStrategy {
        -epsilon
        -max_sigma
        -min_sigma
        -decay_period
        +get_action_from_raw_action(action, t)
    }
    
    ExplorationStrategy <|-- RawExplorationStrategy
    RawExplorationStrategy <|-- OUStrategy
    RawExplorationStrategy <|-- GaussianAndEpsilonStrategy
```

Sources: [rlkit/exploration_strategies/base.py:6-26](), [rlkit/exploration_strategies/ou_strategy.py:7-59](), [rlkit/exploration_strategies/gaussian_and_epsilon_strategy.py:6-32]()

### 3.1 Base Exploration Classes

1. **ExplorationStrategy**: The interface for all exploration strategies
2. **RawExplorationStrategy**: Modifies raw actions from policies

Sources: [rlkit/exploration_strategies/base.py:6-26]()

### 3.2 Specific Exploration Strategies

#### 3.2.1 Ornstein-Uhlenbeck Process (OU)

The OU strategy adds time-correlated noise following the stochastic differential equation:
```
dxt = theta*(mu - xt)*dt + sigma*dWt
```

This strategy is particularly useful for continuous control tasks as it produces temporally correlated exploration, which can be more effective than uncorrelated noise.

```python
# Key parameters:
# - mu: Mean of the OU process (typically 0)
# - theta: Rate of mean reversion
# - sigma: Scale of the noise
# - decay_period: Number of steps over which to decay noise
```

Sources: [rlkit/exploration_strategies/ou_strategy.py:7-59]()

#### 3.2.2 Gaussian and Epsilon Strategy

This strategy combines two common exploration approaches:
1. With probability `epsilon`, take a completely random action
2. With probability `1-epsilon`, add Gaussian noise to the policy's action

The Gaussian noise scales down over time according to the decay period, allowing for more exploration early in training and more exploitation later.

Sources: [rlkit/exploration_strategies/gaussian_and_epsilon_strategy.py:6-32]()

## 4. Integration with RL Algorithms

Policies and exploration strategies are integrated into RL algorithms through a wrapper pattern using `PolicyWrappedWithExplorationStrategy`. This allows for separate evaluation and exploration policies.

```mermaid
flowchart TD
    subgraph "Training Loop"
        init["Initialize Networks"]
        create_policies["Create Policy and Exploration Policy"]
        collect["Collect Data with Exploration"]
        train["Train Policy"]
        evaluate["Evaluate without Exploration"]
        
        init --> create_policies
        create_policies --> collect
        collect --> train
        train --> evaluate
        evaluate --> collect
    end
    
    subgraph "Policy Creation"
        base_policy["Create Base Policy (e.g., TanhMlpPolicy)"]
        wrap["Wrap with Exploration Strategy"]
        exploration["Use for Exploration"]
        evaluation["Use Base Policy for Evaluation"]
        
        base_policy --> wrap
        wrap --> exploration
        base_policy --> evaluation
    end
```

### 4.1 Example Integration

The following example demonstrates how policies and exploration strategies are used together in the Hindsight Experience Replay (HER) implementation with TD3:

```python
# Create base policy
policy = TanhMlpPolicy(
    input_size=obs_dim + goal_dim,
    output_size=action_dim,
    hidden_sizes=[400, 300],
)

# Create exploration strategy
es = GaussianAndEpsilonStrategy(
    action_space=expl_env.action_space,
    max_sigma=.2,
    min_sigma=.2,  # constant sigma
    epsilon=.3,
)

# Wrap policy with exploration strategy
expl_policy = PolicyWrappedWithExplorationStrategy(
    exploration_strategy=es,
    policy=policy,
)

# Use exploration policy for data collection
expl_path_collector = GoalConditionedPathCollector(
    expl_env,
    expl_policy,
    observation_key=observation_key,
    desired_goal_key=desired_goal_key,
)

# Use base policy for evaluation
eval_path_collector = GoalConditionedPathCollector(
    eval_env,
    policy,  # Note: unwrapped policy
    observation_key=observation_key,
    desired_goal_key=desired_goal_key,
)
```

Sources: [examples/her/her_td3_multiworld_sawyer_reach.py:33-105]()

## 5. Advanced Policy Usage

### 5.1 Meta-Reinforcement Learning Policies

RLkit includes special policies for meta-reinforcement learning, such as those used in the PEARL algorithm. These policies condition on task embeddings learned from context data.

The PEARL policy differs from standard policies in that it:
1. Takes both observations and task embeddings as input
2. Learns to adapt to different tasks by using context information
3. Often involves more complex probabilistic modeling

Here's an example of how the PEARL policy is trained:

```python
# Training involves:
# 1. Inferring task embeddings from context
# 2. Using those embeddings to condition the policy
action_distrib, p_z, task_z_with_grad = self.agent(
    obs, context, return_latent_posterior_and_task_z=True,
)
new_actions, log_pi, pre_tanh_value = (
    action_distrib.rsample_logprob_and_pretanh()
)
```

Sources: [rlkit/torch/smac/pearl.py:168-187]()

### 5.2 Replay Buffers and Policy Interactions

Replay buffers store transitions (state, action, reward, next_state) generated by policies for later training. The interaction between policies and replay buffers is crucial for off-policy algorithms.

```python
# Simplified interaction flow:
# 1. Policy generates actions
# 2. Environment returns next states and rewards
# 3. Transitions are stored in replay buffer
# 4. Policy is trained on batches from the buffer

# Adding a sample to the replay buffer
self._observations[self._top] = observation
self._actions[self._top] = action
self._rewards[self._top] = reward
self._terminals[self._top] = terminal
self._next_obs[self._top] = next_observation
```

Sources: [rlkit/data_management/simple_replay_buffer.py:45-56]()

## 6. Summary

In RLkit, policies and exploration strategies form the core components that determine how an agent interacts with its environment:

1. **Policies** map observations to actions through various architectures (MLPs, probabilistic models)
2. **Exploration strategies** add controlled randomness to encourage state-space exploration
3. The combination of policies and exploration strategies allows for the balance between exploration and exploitation
4. Different RL algorithms use specific policies and exploration strategies suited to their needs

The modular design allows for easy swapping of components and experimentation with different configurations without changing the core algorithm structure.

---

# Page: Policy Classes

# Policy Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlkit/data_management/simple_replay_buffer.py](rlkit/data_management/simple_replay_buffer.py)
- [rlkit/torch/distributions.py](rlkit/torch/distributions.py)
- [rlkit/torch/smac/pearl.py](rlkit/torch/smac/pearl.py)

</details>



## Introduction

This page documents the policy classes in RLkit, which are central components in reinforcement learning algorithms responsible for mapping observations to actions. The policy framework in RLkit is designed to be modular and flexible, supporting various algorithms including SAC, TD3, and DQN across different types of action spaces.

For information about exploration techniques that work alongside policies, see [Exploration Strategies](#6.2).

## Policy Components and Architecture

Policies in RLkit typically interact with probability distributions to model action selection, supporting both stochastic and deterministic decision-making depending on the algorithm requirements.

**Diagram: Policy Architecture Components**
```mermaid
flowchart TD
    subgraph "Policy Framework"
        Policy["Policy Network"]
        Dist["Distribution Classes"]
        Action["Action Selection Methods"]
    end
    
    subgraph "Action Distribution Types"
        TanhNormal["TanhNormal"]
        BernoulliDist["Bernoulli"]
        DeltaDist["Delta (Deterministic)"]
        NormalDist["MultivariateDiagonalNormal"]
    end
    
    subgraph "Usage Patterns"
        Sample["Stochastic Sampling"]
        Mean["Deterministic Selection"]
        LogProb["Log Probability Calculation"]
    end
    
    Policy --- Dist
    Dist --- Action
    Dist --- TanhNormal
    Dist --- BernoulliDist
    Dist --- DeltaDist
    Dist --- NormalDist
    Action --- Sample
    Action --- Mean
    Action --- LogProb
```

Sources: [rlkit/torch/distributions.py:17-33](), [rlkit/torch/distributions.py:95-438]()

## Distribution Classes

RLkit implements several distribution classes that are used by policies to model action probabilities. These are fundamental to how policies represent and sample actions.

**Diagram: Distribution Class Hierarchy**
```mermaid
classDiagram
    class Distribution {
        <<interface>>
        +sample_and_logprob()
        +rsample_and_logprob()
        +mle_estimate()
        +get_diagnostics()
    }
    
    class TorchDistributionWrapper {
        +distribution: TorchDistribution
    }
    
    class Delta {
        +value
        +sample()
        +rsample()
        +mean
    }
    
    class Bernoulli {
        +probs
        +sample()
        +log_prob()
        +get_diagnostics()
    }
    
    class Independent {
        +base_dist
        +get_diagnostics()
    }
    
    class MultivariateDiagonalNormal {
        +loc
        +scale_diag
        +sample()
        +log_prob()
        +get_diagnostics()
    }
    
    class TanhNormal {
        +normal_mean
        +normal_std
        +normal
        +sample()
        +rsample()
        +log_prob()
        +mean
    }
    
    Distribution <|-- TorchDistributionWrapper
    Distribution <|-- Delta
    Distribution <|-- Bernoulli
    Distribution <|-- Independent
    TorchDistributionWrapper <|-- MultivariateDiagonalNormal
    Distribution <|-- TanhNormal
```

Sources: [rlkit/torch/distributions.py:17-33](), [rlkit/torch/distributions.py:95-175](), [rlkit/torch/distributions.py:312-438]()

### Key Distribution Classes

1. **`Distribution`** [rlkit/torch/distributions.py:17-33]() - Base interface extending PyTorch's distribution class with additional reinforcement learning functionality

2. **`Delta`** [rlkit/torch/distributions.py:95-117]() - A deterministic distribution that always returns the same value, used when policies need to be deterministic

3. **`Bernoulli`** [rlkit/torch/distributions.py:119-127]() - Used for discrete binary action spaces

4. **`MultivariateDiagonalNormal`** [rlkit/torch/distributions.py:152-175]() - A multivariate normal distribution with diagonal covariance, commonly used for continuous action spaces

5. **`TanhNormal`** [rlkit/torch/distributions.py:312-438]() - A specialized distribution that applies a tanh transformation to a normal distribution, ensuring actions are bounded within [-1, 1]

The `TanhNormal` distribution is particularly important for algorithms like SAC that work with bounded continuous action spaces. It provides stable numerical properties while ensuring actions remain within the required bounds:

```
action = tanh(z) where z ~ Normal(μ, σ)
```

This transformation maintains differentiability needed for gradient-based policy optimization.

## Policy Action Selection Process

The process of selecting actions using policies in RLkit typically follows this flow:

**Diagram: Policy Action Selection Flow**
```mermaid
flowchart LR
    obs["Observation"] --> policy["Policy Network"]
    policy --> params["Distribution Parameters"]
    params --> dist["Action Distribution"]
    dist --> sample["Sample Action"]
    dist --> logprob["Log Probability"]
    dist --> mean["Mean Action"]
    
    sample --> stoch["Stochastic Action"]
    mean --> det["Deterministic Action"]
```

Sources: [rlkit/torch/distributions.py:312-409](), [rlkit/torch/smac/pearl.py:179-186]()

The policy network processes observations and outputs parameters for an action distribution. Depending on the use case:
- During training, stochastic actions are typically used (via `sample()`)
- During evaluation, deterministic actions may be preferred (via `mean`)
- Log probabilities are calculated for policy optimization

## Policy Integration with Algorithms

### Action Selection Example

From PEARL implementation:

```python
# Getting action distribution from policy
action_distrib, p_z, task_z_with_grad = self.agent(
    obs, context, return_latent_posterior_and_task_z=True,
)

# Sampling action and computing log probability
new_actions, log_pi, pre_tanh_value = (
    action_distrib.rsample_logprob_and_pretanh()
)
```

Sources: [rlkit/torch/smac/pearl.py:179-186]()

This demonstrates how policies output action distributions that can be sampled to produce actions while also returning log probabilities for optimization.

### Policy Optimization Process

**Diagram: Policy Optimization Flow**
```mermaid
flowchart TD
    obs["Observations"] --> policy["Policy Network"]
    policy --> dist["Action Distribution"]
    dist --> action["Sample Actions"]
    dist --> logprob["Log Probabilities"]
    action --> qfunction["Q-Function"]
    qfunction --> qvalues["Q-Values"]
    qvalues --> loss["Policy Loss Calculation"]
    logprob --> loss
    loss --> update["Gradient Update"]
    update --> policy
```

Sources: [rlkit/torch/smac/pearl.py:255-274]()

In algorithms like SAC, the policy is optimized to maximize expected returns while maintaining an appropriate level of entropy. The policy loss typically combines:

1. Expected return maximization (via Q-values)
2. Entropy regularization (via log probabilities)
3. Additional regularization terms

Example from PEARL:

```python
# Main policy loss - maximize Q-value while maintaining entropy
log_policy_target = min_q_new_actions
policy_loss = (log_pi - log_policy_target).mean()

# Regularization losses
mean_reg_loss = self.policy_mean_reg_weight * (policy_mean**2).mean()
std_reg_loss = self.policy_std_reg_weight * (policy_log_std**2).mean()
pre_activation_reg_loss = self.policy_pre_activation_weight * (
    (pre_tanh_value**2).sum(dim=1).mean()
)

# Combined loss
policy_loss = policy_loss + mean_reg_loss + std_reg_loss + pre_activation_reg_loss
```

Sources: [rlkit/torch/smac/pearl.py:259-270]()

## Policy Types and Usage Patterns

The following table summarizes common policy types in RLkit and their typical usage:

| Policy Type | Distribution | Action Space | Common Algorithms | Key Properties |
|-------------|--------------|--------------|-------------------|----------------|
| Stochastic (TanhGaussian) | TanhNormal | Continuous | SAC, PEARL | Bounded actions with exploration |
| Deterministic | Delta | Continuous | TD3, DDPG | Maximum exploitation |
| Categorical | Bernoulli | Discrete | DQN variants | Discrete action sampling |
| Gaussian | MultivariateDiagonalNormal | Continuous | Early SAC versions | Unbounded actions |

Sources: [rlkit/torch/distributions.py:95-127](), [rlkit/torch/distributions.py:152-438]()

---

# Page: Exploration Strategies

# Exploration Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/her/her_td3_multiworld_sawyer_reach.py](examples/her/her_td3_multiworld_sawyer_reach.py)
- [rlkit/exploration_strategies/base.py](rlkit/exploration_strategies/base.py)
- [rlkit/exploration_strategies/gaussian_and_epsilon_strategy.py](rlkit/exploration_strategies/gaussian_and_epsilon_strategy.py)
- [rlkit/exploration_strategies/ou_strategy.py](rlkit/exploration_strategies/ou_strategy.py)

</details>



This page documents the exploration strategies implemented in RLkit. Exploration strategies are essential components in reinforcement learning algorithms that encourage agents to explore the environment by introducing randomness or noise into the action selection process. This document covers the architecture of exploration strategies and details the specific implementations available in the framework.

For information about policy implementations, see [Policy Classes](#6.1).

## Overview

Exploration strategies in RLkit modify the actions produced by a policy to balance exploration (trying new actions) and exploitation (using known good actions). These strategies are particularly important in the early stages of learning when the agent has limited knowledge about its environment.

```mermaid
graph TD
    subgraph "Exploration Strategy Architecture"
        ES["ExplorationStrategy"] --> RES["RawExplorationStrategy"]
        ES --> PWES["PolicyWrappedWithExplorationStrategy"]
        RES --> OUS["OUStrategy"]
        RES --> GES["GaussianAndEpsilonStrategy"]
    end

    subgraph "Integration with RL Components"
        P["Policy"]
        PWES --> |"wraps"| P
        A["Agent/Algorithm"]
        PWES --> |"used by"| A
    end
```

Sources: [rlkit/exploration_strategies/base.py](), [rlkit/exploration_strategies/ou_strategy.py](), [rlkit/exploration_strategies/gaussian_and_epsilon_strategy.py]()

## Base Classes

RLkit implements exploration strategies through a hierarchy of classes:

### ExplorationStrategy

The abstract base class that defines the interface for all exploration strategies:

```mermaid
classDiagram
    class ExplorationStrategy {
        <<abstract>>
        +get_action(t, observation, policy, **kwargs)*
        +reset()
    }
    class RawExplorationStrategy {
        <<abstract>>
        +get_action_from_raw_action(action, **kwargs)*
        +get_action(t, policy, *args, **kwargs)
        +reset()
    }
    class PolicyWrappedWithExplorationStrategy {
        -exploration_strategy: ExplorationStrategy
        -policy
        -t: int
        +set_num_steps_total(t)
        +get_action(*args, **kwargs)
        +reset()
    }
    
    ExplorationStrategy <|-- RawExplorationStrategy
    ExplorationStrategy <-- PolicyWrappedWithExplorationStrategy
```

Sources: [rlkit/exploration_strategies/base.py:1-46]()

### ExplorationStrategy

This is the most abstract class that defines the basic interface:
- **`get_action(t, observation, policy, **kwargs)`**: Takes the current timestep, observation, policy, and additional arguments to produce an exploratory action
- **`reset()`**: Resets the exploration strategy's internal state

### RawExplorationStrategy

This subclass specializes in modifying raw actions after they've been produced by a policy:
- **`get_action_from_raw_action(action, **kwargs)`**: Takes a raw action and adds exploration noise
- It implements the parent's `get_action` method by first getting the action from the policy and then modifying it

### PolicyWrappedWithExplorationStrategy

This class implements the `ExplorationPolicy` interface (from the policy module) by wrapping a regular policy with an exploration strategy:
- It stores the exploration strategy, the underlying policy, and the current timestep
- **`get_action(*args, **kwargs)`**: Delegates to the exploration strategy's `get_action` method
- **`reset()`**: Resets both the exploration strategy and the underlying policy
- **`set_num_steps_total(t)`**: Updates the internal timestep counter

Sources: [rlkit/exploration_strategies/base.py:1-46]()

## Implemented Strategies

RLkit provides two main exploration strategies:

### OUStrategy

The Ornstein-Uhlenbeck strategy adds time-correlated noise to actions:

```mermaid
classDiagram
    class RawExplorationStrategy {
        <<abstract>>
        +get_action_from_raw_action(action, **kwargs)*
        +get_action(t, policy, *args, **kwargs)
        +reset()
    }
    
    class OUStrategy {
        -mu: float
        -theta: float
        -sigma: float
        -_max_sigma: float
        -_min_sigma: float
        -_decay_period: int
        -dim: int
        -low: array
        -high: array
        -state: array
        +reset()
        +evolve_state()
        +get_action_from_raw_action(action, t=0, **kwargs)
    }
    
    RawExplorationStrategy <|-- OUStrategy
```

Key characteristics:
- Implements the stochastic differential equation: `dxt = theta*(mu - xt)*dt + sigma*dWt`
- Produces temporally correlated noise (actions tend to move in the same direction for multiple steps)
- Includes noise decay over time to transition from exploration to exploitation
- Noise parameters:
  - `mu`: Mean of the noise (default 0)
  - `theta`: Rate of mean reversion (default 0.15)
  - `sigma`: Scale of the noise (changes over time from max_sigma to min_sigma)

Sources: [rlkit/exploration_strategies/ou_strategy.py:1-59]()

### GaussianAndEpsilonStrategy

This strategy combines epsilon-greedy exploration with Gaussian noise:

```mermaid
classDiagram
    class RawExplorationStrategy {
        <<abstract>>
        +get_action_from_raw_action(action, **kwargs)*
        +get_action(t, policy, *args, **kwargs)
        +reset()
    }
    
    class GaussianAndEpsilonStrategy {
        -_max_sigma: float
        -_epsilon: float
        -_min_sigma: float
        -_decay_period: int
        -_action_space: ActionSpace
        +get_action_from_raw_action(action, t=None, **kwargs)
    }
    
    RawExplorationStrategy <|-- GaussianAndEpsilonStrategy
```

Key characteristics:
- With probability `epsilon`, takes a completely random action sampled from the action space
- Otherwise, adds Gaussian noise to the policy's action
- Noise parameters:
  - `epsilon`: Probability of taking a completely random action
  - `max_sigma`: Initial standard deviation of the Gaussian noise
  - `min_sigma`: Final standard deviation after decay
  - `decay_period`: Number of timesteps over which noise decays from max to min

Sources: [rlkit/exploration_strategies/gaussian_and_epsilon_strategy.py:1-33]()

## Usage Example

Here's how exploration strategies are typically used in RLkit algorithms:

```mermaid
flowchart TD
    subgraph "Exploration Setup Process"
        A["Create policy"]
        B["Create exploration strategy"]
        C["Wrap policy with exploration strategy"]
        D["Use wrapped policy for exploration"]
        
        A --> B
        B --> C
        C --> D
    end
```

The following code snippet from the HER-TD3 example shows how to configure and use the `GaussianAndEpsilonStrategy`:

```python
# Create the exploration strategy
es = GaussianAndEpsilonStrategy(
    action_space=expl_env.action_space,
    max_sigma=.2,
    min_sigma=.2,  # constant sigma
    epsilon=.3,
)

# Create the policy
policy = TanhMlpPolicy(
    input_size=obs_dim + goal_dim,
    output_size=action_dim,
    **variant['policy_kwargs']
)

# Wrap the policy with the exploration strategy
expl_policy = PolicyWrappedWithExplorationStrategy(
    exploration_strategy=es,
    policy=policy,
)

# Use the wrapped policy for exploration
expl_path_collector = GoalConditionedPathCollector(
    expl_env,
    expl_policy,
    observation_key=observation_key,
    desired_goal_key=desired_goal_key,
)
```

Sources: [examples/her/her_td3_multiworld_sawyer_reach.py:33-105]()

## Integration with the RL Algorithm Loop

The exploration strategy integrates with the overall RL algorithm through the exploration policy. The `set_num_steps_total` method is particularly important as it updates the timestep counter which may be used to decay exploration noise over time.

```mermaid
sequenceDiagram
    participant A as "RL Algorithm"
    participant P as "PolicyWrappedWithExplorationStrategy"
    participant ES as "Exploration Strategy"
    participant BP as "Base Policy"
    
    A->>P: set_num_steps_total(t)
    A->>P: get_action(observation)
    P->>ES: get_action(t, policy, observation)
    ES->>BP: get_action(observation)
    BP-->>ES: action, agent_info
    ES->>ES: get_action_from_raw_action(action, t)
    ES-->>P: modified_action, agent_info
    P-->>A: modified_action, agent_info
```

Sources: [rlkit/exploration_strategies/base.py:28-46](), [rlkit/exploration_strategies/ou_strategy.py:52-59](), [rlkit/exploration_strategies/gaussian_and_epsilon_strategy.py:23-32]()

## Configuration Parameters

The following table summarizes the configuration parameters for the different exploration strategies:

| Strategy | Parameter | Description | Default |
|----------|-----------|-------------|---------|
| OUStrategy | mu | Mean of the OU process | 0 |
| OUStrategy | theta | Mean reversion parameter | 0.15 |
| OUStrategy | max_sigma | Initial noise scale | 0.3 |
| OUStrategy | min_sigma | Final noise scale after decay | Same as max_sigma |
| OUStrategy | decay_period | Timesteps for noise decay | 100000 |
| GaussianAndEpsilonStrategy | epsilon | Probability of random action | N/A (must be specified) |
| GaussianAndEpsilonStrategy | max_sigma | Initial standard deviation | 1.0 |
| GaussianAndEpsilonStrategy | min_sigma | Final standard deviation | Same as max_sigma |
| GaussianAndEpsilonStrategy | decay_period | Timesteps for noise decay | 1000000 |

Sources: [rlkit/exploration_strategies/ou_strategy.py:18-36](), [rlkit/exploration_strategies/gaussian_and_epsilon_strategy.py:12-22]()

## Best Practices

1. **Noise Decay**: Configure appropriate decay periods based on the expected training duration to gradually transition from exploration to exploitation.

2. **Strategy Selection**: 
   - OUStrategy is typically better for environments with smooth, continuous dynamics (e.g., robotics tasks).
   - GaussianAndEpsilonStrategy provides a good balance for most continuous control tasks.

3. **Parameter Tuning**:
   - Larger noise values (higher sigma or epsilon) lead to more exploration, which is beneficial for complex environments.
   - Smaller noise values lead to more exploitation, which is beneficial once the agent has learned a good policy.

4. **Integration**: Always use the `PolicyWrappedWithExplorationStrategy` wrapper to ensure proper integration with the RL algorithm and to keep track of the timestep for noise decay.

Sources: [examples/her/her_td3_multiworld_sawyer_reach.py:33-76]()

---

# Page: Experiment Management

# Experiment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/simplegym/sac.py](examples/simplegym/sac.py)
- [examples/simplegym/sac_hc.py](examples/simplegym/sac_hc.py)
- [rlkit/launchers/launcher_util.py](rlkit/launchers/launcher_util.py)
- [rlkit/samplers/util.py](rlkit/samplers/util.py)
- [rlkit/torch/skewfit/video_gen.py](rlkit/torch/skewfit/video_gen.py)
- [rlkit/util/video.py](rlkit/util/video.py)
- [scripts/run_goal_conditioned_policy.py](scripts/run_goal_conditioned_policy.py)
- [scripts/run_policy.py](scripts/run_policy.py)
- [tests/regression/simplegym/test_sac.py](tests/regression/simplegym/test_sac.py)
- [tests/regression/simplegym/test_sac_progress.csv](tests/regression/simplegym/test_sac_progress.csv)

</details>



This page documents RLKit's experiment management system, which provides tools for configuring, launching, running, logging, and analyzing reinforcement learning experiments across various compute platforms. This system handles the entire lifecycle of experiments, from initial parameter configuration to the visualization of trained policies.

For information about creating different reinforcement learning algorithms, see [Algorithm Implementations](#3), and for details about data collection, see [Data Collection and Management](#4).

## 1. Experiment Workflow

RLKit's experiment management system follows a consistent workflow that begins with experiment configuration and ends with analysis of results. This section outlines the key components and steps in the experiment workflow.

### Experiment Workflow Diagram

```mermaid
flowchart TD
    subgraph "Experiment Configuration"
        variant["Experiment Variant"]
        config["Configure Parameters"]
        config --> variant
    end
    
    subgraph "Experiment Launching"
        launcher["run_experiment()"]
        variant --> launcher
        mode["Select Execution Mode\n(local/ec2/slurm/etc)"]
        mode --> launcher
        launcher --> experiment["experiment_function(variant)"]
    end
    
    subgraph "Experiment Execution"
        experiment --> init["Initialize\nEnvironments, Networks, etc."]
        init --> algorithm["Create Algorithm Instance"]
        algorithm --> train["algorithm.train()"]
    end
    
    subgraph "Logging & Output"
        train --> logger["Logger"]
        logger --> metrics["Performance Metrics"]
        logger --> models["Saved Models"]
        logger --> snapshots["Experiment Snapshots"]
    end
    
    subgraph "Analysis & Visualization"
        models --> run_policy["Run Trained Policy"]
        run_policy --> video["Generate Videos"]
    end
```

Sources: [rlkit/launchers/launcher_util.py:90-177](), [rlkit/launchers/launcher_util.py:436-516](), [examples/simplegym/sac.py:17-96]()

## 2. Experiment Configuration

Experiments in RLKit are configured through Python dictionaries called "variants" that specify all the parameters needed for an experiment. These variants are passed to experiment functions that set up and run the experiment.

### Key Configuration Parameters

```mermaid
classDiagram
    class "ExperimentVariant" {
        +algorithm: String
        +version: String
        +exp_prefix: String
        +seed: Integer
        +env_name: String
        +layer_size: Integer
        +replay_buffer_size: Integer
        +algorithm_kwargs: Dict
        +trainer_kwargs: Dict
    }
    
    class "algorithm_kwargs" {
        +num_epochs: Integer
        +num_eval_steps_per_epoch: Integer
        +num_trains_per_train_loop: Integer
        +num_expl_steps_per_train_loop: Integer
        +min_num_steps_before_training: Integer
        +max_path_length: Integer
        +batch_size: Integer
    }
    
    class "trainer_kwargs" {
        +discount: Float
        +soft_target_tau: Float
        +target_update_period: Integer
        +policy_lr: Float
        +qf_lr: Float
        +reward_scale: Float
        +use_automatic_entropy_tuning: Boolean
    }
    
    "ExperimentVariant" -- "algorithm_kwargs"
    "ExperimentVariant" -- "trainer_kwargs"
```

Sources: [examples/simplegym/sac.py:98-123](), [examples/simplegym/sac_hc.py:98-123]()

### Example Configuration

Below is an example configuration for a SAC experiment on the Pendulum environment:

```python
variant = dict(
    algorithm="SAC",
    version="normal",
    layer_size=256,
    replay_buffer_size=int(1E6),
    algorithm_kwargs=dict(
        num_epochs=21,
        num_eval_steps_per_epoch=1000,
        num_trains_per_train_loop=1000,
        num_expl_steps_per_train_loop=1000,
        min_num_steps_before_training=1000,
        max_path_length=1000,
        batch_size=256,
    ),
    trainer_kwargs=dict(
        discount=0.99,
        soft_target_tau=5e-3,
        target_update_period=1,
        policy_lr=3E-4,
        qf_lr=3E-4,
        reward_scale=1,
        use_automatic_entropy_tuning=True,
    ),
    env_name="Pendulum-v0",
    seed=random.randint(0, 100000),
)
```

Sources: [examples/simplegym/sac.py:98-123]()

## 3. Launching Experiments

RLKit provides a flexible system for launching experiments on various compute platforms through the `run_experiment()` function.

### Execution Modes

```mermaid
flowchart TD
    run_experiment["run_experiment()"]
    
    subgraph "Local Execution"
        local["mode='local'"]
        here_no_doodad["mode='here_no_doodad'"]
        local_docker["mode='local_docker'"]
        local_singularity["mode='local_singularity'"]
    end
    
    subgraph "Remote Execution"
        ec2["mode='ec2'"]
        gcp["mode='gcp'"]
        ssh["mode='ssh'"]
        slurm["mode='slurm_singularity' or 'sss'"]
    end
    
    run_experiment --> Local Execution
    run_experiment --> Remote Execution
    
    local --> doodad_local["doodad.mode.Local"]
    here_no_doodad --> run_experiment_here["run_experiment_here()"]
    local_docker --> doodad_docker["doodad.mode.LocalDocker"]
    local_singularity --> doodad_singularity["doodad.mode.LocalSingularity"]
    
    ec2 --> doodad_ec2["doodad.mode.EC2AutoconfigDocker"]
    gcp --> doodad_gcp["doodad.mode.GCPDocker"]
    ssh --> doodad_ssh["doodad.mode.SSHDocker"]
    slurm --> doodad_slurm["doodad.mode.SlurmSingularity or ScriptSlurmSingularity"]
```

Sources: [rlkit/launchers/launcher_util.py:436-840]()

### Basic Experiment Launch

To launch an experiment:

```python
from rlkit.launchers.launcher_util import run_experiment

def experiment(variant):
    # Set up environment, networks, algorithm, etc.
    # ...
    algorithm.train()

run_experiment(
    experiment,
    variant=variant,
    exp_prefix='sac-pendulum',
    mode="here_no_doodad",
    unpack_variant=True,
)
```

Sources: [examples/simplegym/sac.py:126-133]()

### Remote Execution Options

When launching experiments on remote platforms, RLKit provides additional options:

| Platform | Mode | Description | Additional Parameters |
|----------|------|-------------|----------------------|
| EC2 | `'ec2'` | Amazon EC2 | `instance_type`, `spot_price`, `region` |
| GCP | `'gcp'` | Google Cloud Platform | `gcp_kwargs` |
| SSH | `'ssh'` | Remote SSH host | `ssh_host` |
| SLURM | `'slurm_singularity'` or `'sss'` | SLURM cluster | `time_in_mins` |

Sources: [rlkit/launchers/launcher_util.py:636-767]()

## 4. Logging and Output Management

RLKit uses a structured logging system that saves experiment results, model snapshots, and performance metrics. The logging system creates organized directories for each experiment.

### Log Directory Structure

```mermaid
flowchart TD
    base_log_dir["base_log_dir/"]
    exp_prefix["exp_prefix/"]
    exp_name["YYYY_MM_DD_HH_MM_SS_XXXX--s-SEED/"]
    
    base_log_dir --> exp_prefix
    exp_prefix --> exp_name
    
    exp_name --> debug["debug.log\n(Text Log)"]
    exp_name --> progress["progress.csv\n(Tabular Data)"]
    exp_name --> variant["variant.json\n(Experiment Config)"]
    exp_name --> git_info["git_infos.txt\n(Git Info)"]
    exp_name --> experiment["experiment.pkl\n(Experiment Data)"]
    exp_name --> snapshots["itr_X.pkl\n(Algorithm Snapshots)"]
```

Sources: [rlkit/launchers/launcher_util.py:192-220](), [rlkit/launchers/launcher_util.py:223-314]()

### Key Log Files

| File | Description |
|------|-------------|
| `debug.log` | Text logs of the experiment |
| `progress.csv` | Tabular data with performance metrics |
| `variant.json` | Experiment configuration parameters |
| `git_infos.txt` | Git information for reproducibility |
| `experiment.pkl` | Pickled experiment data |
| `itr_X.pkl` | Algorithm snapshots at various iterations |

Sources: [rlkit/launchers/launcher_util.py:223-314]()

## 5. Experiment Tracking

RLKit includes several mechanisms to track and reproduce experiments.

### Git Integration

The experiment management system automatically records git information, including:
- Repository directory
- Code differences (uncommitted changes)
- Commit hash
- Branch name

This information enables exact reproduction of experiments by ensuring the code state is tracked.

```python
git_infos = get_git_infos(conf.CODE_DIRS_TO_MOUNT)
```

Sources: [rlkit/launchers/launcher_util.py:34-57](), [rlkit/launchers/launcher_util.py:261-310]()

### Experiment Reproducibility

To ensure reproducibility, RLKit tracks:

1. Random seeds for all random number generators
2. Full experiment configuration
3. Environment versions
4. Code state through git tracking

A key function for this is `set_seed()`, which sets seeds for Python's random, NumPy, and PyTorch:

```python
def set_seed(seed):
    seed = int(seed)
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
```

Sources: [rlkit/launchers/launcher_util.py:347-357]()

## 6. Visualization and Analysis

RLKit provides tools for visualizing and analyzing trained policies.

### Running Trained Policies

The repository contains scripts for running trained policies:

1. `run_policy.py`: For standard policies
2. `run_goal_conditioned_policy.py`: For goal-conditioned policies

These scripts load a trained policy from a snapshot file and run it in the environment:

```python
# Example from run_policy.py
data = torch.load(args.file)
policy = data['evaluation/policy']
env = data['evaluation/env']
```

Sources: [scripts/run_policy.py:1-40](), [scripts/run_goal_conditioned_policy.py:1-57]()

### Video Generation

RLKit includes utilities for generating videos of trained policies using the `dump_video()` function:

```mermaid
flowchart TD
    dump_video["dump_video()"]
    dump_video --> collect["Collect Rollouts"]
    collect --> render["Render Observations"]
    render --> frames["Generate Frames"]
    frames --> video["Save Video File"]
    
    subgraph "Video Options"
        rows["rows"]
        columns["columns"]
        horizon["horizon"]
        pad_length["pad_length"]
        pad_color["pad_color"]
    end
    
    Video Options --> dump_video
```

Sources: [rlkit/util/video.py:12-96](), [rlkit/torch/skewfit/video_gen.py:36-116]()

### Performance Analysis

Experiment results are saved in `progress.csv`, which can be analyzed using standard data analysis tools. This file contains performance metrics tracked during training:

```
epoch,eval/Average Returns,eval/Returns Mean,expl/Average Returns,...
0,-1399.65,-1399.65,-1460.17,...
1,-1426.61,-1426.61,-1105.45,...
```

Sources: [tests/regression/simplegym/test_sac_progress.csv:1-4]()

## 7. Execution Environments

RLKit supports various execution environments through the doodad library, which provides a unified interface for running experiments on different platforms.

### Container Support

```mermaid
flowchart LR
    subgraph "Container Support"
        docker["Docker"]
        singularity["Singularity"]
    end
    
    subgraph "Configuration"
        docker_image["docker_image"]
        singularity_image["singularity_image"]
        use_gpu["use_gpu"]
    end
    
    Configuration --> Container Support
    Container Support --> modes["Execution Modes"]
```

Sources: [rlkit/launchers/launcher_util.py:634-653]()

### Mount System

The doodad library used by RLKit provides a mount system that maps local directories to directories in containers or remote machines:

```python
# Code mounts for code directories
CODE_MOUNTS = [
    mount.MountLocal(local_dir=REPO_DIR, pythonpath=True),
]

# Non-code mounts for data directories
NON_CODE_MOUNTS = []

# Output mount for storing results
output_mount = mount.MountLocal(
    local_dir=base_log_dir,
    mount_point=None,
    output=True,
)
```

Sources: [rlkit/launchers/launcher_util.py:410-419](), [rlkit/launchers/launcher_util.py:843-917]()

## Conclusion

RLKit's experiment management system provides a comprehensive framework for configuring, launching, tracking, and analyzing reinforcement learning experiments. By standardizing these processes, it enables reproducible research across various compute platforms while maintaining flexibility for different algorithm requirements.

The system integrates with other components of RLKit, such as the algorithm implementations, data collection, and environment interfaces, to provide a complete reinforcement learning research pipeline.

---

# Page: Launcher Utilities

# Launcher Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/doodad/ec2_example.py](examples/doodad/ec2_example.py)
- [examples/doodad/gcp_example.py](examples/doodad/gcp_example.py)
- [examples/simplegym/sac.py](examples/simplegym/sac.py)
- [examples/simplegym/sac_hc.py](examples/simplegym/sac_hc.py)
- [rlkit/launchers/launcher_util.py](rlkit/launchers/launcher_util.py)
- [scripts/run_experiment_from_doodad.py](scripts/run_experiment_from_doodad.py)
- [tests/regression/simplegym/test_sac.py](tests/regression/simplegym/test_sac.py)
- [tests/regression/simplegym/test_sac_progress.csv](tests/regression/simplegym/test_sac_progress.csv)

</details>



## Purpose and Scope

The Launcher Utilities in RLkit provide a comprehensive framework for configuring, executing, and tracking reinforcement learning experiments. These utilities handle experiment configuration, logging, platform selection, resource management, and reproducibility tracking. This document covers the core functionality of the launcher system that enables researchers to run experiments locally or on various remote computing platforms.

For information about specific experiment configurations and examples, see [Example Experiments](#7.3).

Sources: [rlkit/launchers/launcher_util.py:1-918]()

## Core Experiment Launching Functionality

The launcher utilities provide two primary functions for running experiments:

1. `run_experiment()`: High-level function for launching experiments on various platforms
2. `run_experiment_here()`: Function for executing experiments locally

### Experiment Workflow

When launching an experiment, the system follows this workflow:

```mermaid
flowchart TD
    A["Experiment Configuration\n(variant dictionary)"] --> B["run_experiment()"]
    B --> C{"Platform Selection\n(mode parameter)"}
    C -- "mode='here_no_doodad'" --> D["run_experiment_here()"]
    C -- "Remote modes\n(ec2/gcp/ssh/etc.)" --> E["Doodad Launch"]
    D --> F["setup_logger()"]
    E --> |Remote| G["run_experiment_from_doodad.py"]
    G --> F
    F --> H["set_seed()"]
    H --> I["set_gpu_mode()"]
    I --> J["Execute Experiment Function"]
    J --> K["Log Results"]
```

Sources: [rlkit/launchers/launcher_util.py:90-177](), [rlkit/launchers/launcher_util.py:436-840](), [scripts/run_experiment_from_doodad.py:1-60]()

### Platform Support

The launcher supports multiple execution platforms through the `mode` parameter:

| Mode | Description |
|------|-------------|
| `here_no_doodad` | Run locally without Doodad integration |
| `local` | Run locally as a Python process managed by Doodad |
| `local_docker` | Run locally in a Docker container |
| `ec2` | Launch on Amazon EC2 |
| `gcp` | Launch on Google Cloud Platform |
| `ssh` | Run on a remote machine via SSH |
| `slurm_singularity` | Submit as a Slurm job using Singularity |
| `sss` | Script-based Slurm Singularity submission |

Sources: [rlkit/launchers/launcher_util.py:676-769]()

## Experiment Configuration Management

### Variants

Experiments are configured using "variant" dictionaries that contain all parameters needed for the experiment. The `run_experiment()` function enhances these variants with additional metadata.

```mermaid
classDiagram
    class "User Variant" {
        +algorithm_params
        +env_name
        +layer_size
        +trainer_kwargs
        +other custom parameters
    }
    
    class "Enhanced Variant" {
        +algorithm_params
        +env_name
        +layer_size
        +trainer_kwargs
        +other custom parameters
        +exp_id: str
        +seed: str
        +exp_prefix: str
        +instance_type: str
    }
    
    "User Variant" --> "Enhanced Variant": Enhanced by run_experiment()
```

Here's an example of a variant dictionary for SAC training:

```python
variant = dict(
    algorithm="SAC",
    layer_size=256,
    replay_buffer_size=int(1E6),
    algorithm_kwargs=dict(
        num_epochs=1001,
        num_eval_steps_per_epoch=1000,
        num_trains_per_train_loop=1000,
        num_expl_steps_per_train_loop=1000,
        min_num_steps_before_training=1000,
        max_path_length=1000,
        batch_size=256,
    ),
    trainer_kwargs=dict(
        discount=0.99,
        soft_target_tau=5e-3,
        target_update_period=1,
        policy_lr=3E-4,
        qf_lr=3E-4,
        reward_scale=1,
        use_automatic_entropy_tuning=True,
    ),
    env_name="HalfCheetah-v2",
    seed=67115,
)
```

Sources: [rlkit/launchers/launcher_util.py:552-565](), [examples/simplegym/sac_hc.py:98-123]()

### Experiment Function Structure

Experiment functions in RLkit typically follow this structure:

```python
def experiment(variant):
    # Extract parameters from variant
    # Set up environments
    # Configure networks and algorithm components
    # Create trainer and algorithm
    # Run training loop
```

By using the `unpack_variant=True` parameter, you can have the launcher automatically unpack the variant and pass the parameters as keyword arguments to your experiment function.

Sources: [examples/simplegym/sac.py:17-96](), [rlkit/launchers/launcher_util.py:169-177]()

## Logging and Experiment Tracking

### Directory Structure

The launcher automatically creates a structured directory hierarchy for experiment results:

```mermaid
flowchart TD
    A["base_log_dir\n(e.g., ./data)"] --> B["exp_prefix\n(e.g., sac-halfcheetah)"]
    B --> C["experiment_name\n(timestamp_exp-id_seed)"]
    C --> D["progress.csv\n(training metrics)"]
    C --> E["debug.log\n(text logs)"]
    C --> F["variant.json\n(experiment config)"]
    C --> G["git_infos.txt\n(code version info)"]
    C --> H["code_diffs\n(uncommitted changes)"]
```

Sources: [rlkit/launchers/launcher_util.py:223-314]()

### Git Integration for Reproducibility

The launcher automatically tracks Git repository information to ensure reproducibility:

```mermaid
flowchart LR
    A["Experiment Launch"] --> B["get_git_infos()"]
    B --> C["Extract Code State"]
    C --> D["Save code diffs"]
    C --> E["Save commit hash"]
    C --> F["Save branch name"]
    D & E & F --> G["Experiment Log Directory"]
```

Sources: [rlkit/launchers/launcher_util.py:34-57](), [rlkit/launchers/launcher_util.py:291-310]()

## Key Utility Functions

### Random Seed Management

The `set_seed()` function ensures consistent random number generation by setting seeds for all random generators:

```python
def set_seed(seed):
    seed = int(seed)
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
```

Sources: [rlkit/launchers/launcher_util.py:347-357]()

### Logger Setup

The `setup_logger()` function configures logging for an experiment:

```python
setup_logger(
    exp_prefix="my-experiment",
    variant=variant,
    text_log_file="debug.log",
    tabular_log_file="progress.csv",
    snapshot_mode="last",
    snapshot_gap=1,
)
```

Sources: [rlkit/launchers/launcher_util.py:223-314]()

## Remote Execution with Doodad

For remote execution modes (EC2, GCP, SSH, etc.), the launcher integrates with Doodad to handle deployment:

```mermaid
flowchart TD
    A["run_experiment()"] --> B{"Doodad Available?"}
    B -- Yes --> C["Create Mounts"]
    B -- No --> D["Run Locally"]
    C --> E["Configure Mode"]
    E --> F["Launch with Doodad"]
    F --> G["Remote Server"]
    G --> H["run_experiment_from_doodad.py"]
    H --> I["run_experiment_here()"]
    D --> I
```

The system mounts code directories and output directories to ensure proper code execution and result collection.

Sources: [rlkit/launchers/launcher_util.py:407-431](), [rlkit/launchers/launcher_util.py:843-917]()

## Example Usage

### Basic Local Experiment

```python
from rlkit.launchers.launcher_util import run_experiment

def experiment_function(variant):
    # Experiment implementation
    pass

variant = {
    'learning_rate': 0.001,
    'batch_size': 64,
    # Other parameters
}

run_experiment(
    experiment_function,
    variant=variant,
    exp_prefix='my-experiment',
    mode='here_no_doodad',
)
```

### Remote Cloud Experiment

```python
run_experiment(
    experiment_function,
    variant=variant,
    exp_prefix='ec2-experiment',
    mode='ec2',
    region='us-west-2',
    instance_type='p2.xlarge',
    use_gpu=True,
)
```

Sources: [examples/simplegym/sac.py:126-133](), [examples/doodad/ec2_example.py:49-55](), [examples/doodad/gcp_example.py:60-66]()

## Conclusion

The Launcher Utilities provide a powerful framework for managing reinforcement learning experiments across multiple platforms. By abstracting away the complexity of experiment setup, resource management, and result collection, they allow researchers to focus on algorithm development while ensuring reproducibility.

Sources: [rlkit/launchers/launcher_util.py:1-918]()

---

# Page: Visualization and Analysis

# Visualization and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlkit/samplers/util.py](rlkit/samplers/util.py)
- [rlkit/torch/skewfit/video_gen.py](rlkit/torch/skewfit/video_gen.py)
- [rlkit/util/video.py](rlkit/util/video.py)
- [scripts/run_goal_conditioned_policy.py](scripts/run_goal_conditioned_policy.py)
- [scripts/run_policy.py](scripts/run_policy.py)

</details>



This document covers the visualization and analysis tools in RLkit that enable researchers to evaluate trained policies, generate videos of policy rollouts, and analyze experimental results. For information about experiment configuration and launching, see [Launcher Utilities](#7.1), and for examples of complete experiments, see [Example Experiments](#7.3).

## 1. Overview of Visualization Tools

RLkit provides several tools for visualizing trained policies and analyzing their performance:

1. **Policy Execution Scripts** - Command-line tools to load and visualize saved policies
2. **Video Generation** - Utilities to create videos of policy rollouts 
3. **Analysis Utilities** - Functions to process and analyze rollout data

The visualization tools in RLkit are particularly useful for understanding agent behavior in goal-conditioned reinforcement learning tasks, where the agent must learn to achieve different goals.

```mermaid
flowchart TD
    subgraph "Visualization Pipeline"
        Checkpoint["Saved Policy Checkpoint"] --> PolicyLoading["Policy Loading"]
        PolicyLoading --> Execution["Policy Execution"]
        Execution --> Analysis["Analysis"]
        Execution --> VideoGeneration["Video Generation"]
    end

    subgraph "Policy Loading Components"
        LoadPolicy["load_policy"] --> PolicyObj["Policy Object"]
        LoadEnv["load_environment"] --> EnvObj["Environment Object"]
    end

    subgraph "Execution Components"
        Rollout["rollout()"] --> Trajectory["Trajectory/Path"]
        MultitaskRollout["multitask_rollout()"] --> GoalTrajectory["Goal-Conditioned Trajectory"]
    end

    subgraph "Video Generation Components"
        DumpVideo["dump_video()"] --> MP4["MP4 Video File"]
        GetImage["get_image()"] --> FrameCombination["Combined Frames"]
        AddBorder["add_border()"] --> FormattedFrame["Formatted Frame"]
    end

    PolicyObj --> Rollout
    PolicyObj --> MultitaskRollout
    EnvObj --> Rollout
    EnvObj --> MultitaskRollout
    Trajectory --> DumpVideo
    GoalTrajectory --> DumpVideo
    FrameCombination --> FormattedFrame
    FormattedFrame --> MP4
```

Sources: [scripts/run_policy.py](), [scripts/run_goal_conditioned_policy.py](), [rlkit/util/video.py](), [rlkit/torch/skewfit/video_gen.py]()

## 2. Policy Execution Scripts

RLkit provides two main scripts for running and visualizing trained policies:

1. **Standard Policy Execution** (`run_policy.py`) - For running standard RL policies
2. **Goal-Conditioned Policy Execution** (`run_goal_conditioned_policy.py`) - For running policies trained with goal-conditioning

### 2.1 Standard Policy Execution

The `run_policy.py` script loads a saved policy and environment from a checkpoint file and executes the policy while visualizing the environment:

```
python scripts/run_policy.py path/to/checkpoint_file.pkl --H 300 [--gpu]
```

Parameters:
- `path/to/checkpoint_file.pkl`: Path to the saved policy checkpoint
- `--H`: Maximum trajectory length (default: 300)
- `--gpu`: Flag to use GPU for policy execution

The script continuously runs the policy and logs diagnostic information until manually stopped.

Sources: [scripts/run_policy.py:20-28]()

### 2.2 Goal-Conditioned Policy Execution

For goal-conditioned policies, the `run_goal_conditioned_policy.py` script provides similar functionality with additional options for goal-conditioned environments:

```
python scripts/run_goal_conditioned_policy.py path/to/checkpoint_file.pkl --H 300 [--gpu] [--mode video_env] [--enable_render] [--hide]
```

Additional parameters:
- `--mode`: Environment mode (default: `video_env`)
- `--enable_render`: Enable environment rendering
- `--hide`: Hide rendering during execution

This script is particularly useful for visualizing policies trained with algorithms like HER (Hindsight Experience Replay) and SkewFit.

Sources: [scripts/run_goal_conditioned_policy.py:25-38]()

## 3. Video Generation

RLkit provides tools to generate videos of policy rollouts, which are particularly useful for documenting results and qualitative analysis. The main video generation function is `dump_video()`, which executes a policy multiple times and compiles the resulting trajectories into a grid-based video.

### 3.1 Video Generation Process

The video generation process follows these steps:

```mermaid
flowchart TD
    Start["Start Video Generation"] --> Execute["Execute Policy N Times"]
    Execute --> Collect["Collect Frames"]
    Collect --> Process["Process Frames"]
    Process --> GridFormat["Format in Grid"]
    GridFormat --> Save["Save as MP4"]

    subgraph "Frame Processing"
        GetGoal["Get Goal Image"] --> GetObs["Get Observation Image"]
        GetObs --> GetRecon["Get Reconstruction\n(if VAE environment)"]
        GetRecon --> Combine["Combine Images"]
        Combine --> AddPadding["Add Padding/Border"]
    end

    Collect --> GetGoal
    AddPadding --> Process
```

Sources: [rlkit/util/video.py:12-96]()

### 3.2 Video Generation Functions

The main video generation function is `dump_video()` in `rlkit/util/video.py`, which provides the following features:

| Parameter | Description |
|-----------|-------------|
| `env` | Environment to execute policy in |
| `policy` | Policy to execute |
| `filename` | Path to save the video |
| `rollout_function` | Function to use for generating rollouts |
| `rows`, `columns` | Grid dimensions for the video (default: 3×6) |
| `horizon` | Maximum length of each rollout (default: 100) |
| `pad_length`, `pad_color` | Parameters for visual formatting |
| `dirname_to_save_images` | Optional directory to save individual frames |

For goal-conditioned environments, especially those using VAE-wrapped environments, the video shows:
1. The goal image
2. The current observation
3. The reconstructed observation (if using VAE)

Sources: [rlkit/util/video.py:12-96](), [rlkit/torch/skewfit/video_gen.py:36-116]()

### 3.3 Image Processing Utilities

Supporting the video generation are several image processing utilities:

- `get_image()`: Combines goal, observation, and reconstruction images into a single frame
- `add_border()`: Adds borders around images for better visualization

These functions handle various image formats and transformations needed for creating coherent videos from environment observations.

Sources: [rlkit/util/video.py:99-118](), [rlkit/torch/skewfit/video_gen.py:15-33]()

## 4. Data Processing for Analysis

RLkit provides utilities for processing rollout data for analysis in `rlkit/samplers/util.py`:

### 4.1 Path Processing Functions

- `split_paths()`: Transforms a list of rollout paths into batches of rewards, terminals, observations, actions, and next observations
- `split_paths_to_dict()`: Similar to `split_paths()` but returns the data as a dictionary

These functions are useful for post-processing rollout data for analysis, visualization, or further training.

```mermaid
flowchart TD
    Paths["List of Paths"] --> SplitPaths["split_paths()"]
    SplitPaths --> Rewards["Rewards (N×1)"]
    SplitPaths --> Terminals["Terminals (N×1)"]
    SplitPaths --> Obs["Observations (N×dim_obs)"]
    SplitPaths --> Actions["Actions (N×dim_act)"]
    SplitPaths --> NextObs["Next Observations (N×dim_obs)"]
    
    Paths --> SplitPathsDict["split_paths_to_dict()"]
    SplitPathsDict --> Dict["Dictionary with keys:\n- rewards\n- terminals\n- observations\n- actions\n- next_observations"]
```

Sources: [rlkit/samplers/util.py:3-37]()

## 5. Algorithm-Specific Visualization

Some algorithms in RLkit have specialized visualization tools. For example, SkewFit has a specific video generation module in `rlkit/torch/skewfit/video_gen.py` that handles the unique aspects of VAE-wrapped environments used in SkewFit.

### 5.1 Visualization for VAE-Wrapped Environments

For algorithms that use VAE-wrapped environments (like SkewFit), the visualization shows:

1. **Goal Image**: The target state the agent should reach
2. **Current Observation**: The current state of the environment
3. **Reconstructed Observation**: The VAE's reconstruction of the current observation

This three-part visualization helps diagnose both the policy's behavior and the quality of the VAE's encoding-decoding process.

```mermaid
flowchart TD
    subgraph "VAE-Wrapped Environment Visualization"
        direction TB
        GoalImage["Goal Image"] --> CombinedFrame["Combined Frame"]
        CurrentObs["Current Observation"] --> CombinedFrame
        VAERecon["VAE Reconstruction"] --> CombinedFrame
    end

    RolloutPath["Rollout Path"] --> ExtractGoal["Extract Goal\nfrom Path"]
    RolloutPath --> ExtractObs["Extract Observation\nfrom Path"]
    ExtractGoal --> GoalImage
    ExtractObs --> CurrentObs
    ExtractObs --> VAEEncode["VAE Encode"]
    VAEEncode --> VAEDecode["VAE Decode"]
    VAEDecode --> VAERecon
    CombinedFrame --> VideoFrame["Video Frame"]
```

Sources: [rlkit/util/video.py:40-57](), [rlkit/torch/skewfit/video_gen.py:65-81]()

## 6. Integration with Experiment Workflow

The visualization and analysis tools integrate with the broader experiment workflow in RLkit. After training a policy, researchers can:

1. Save the policy and environment using the logging system (see [Logging and Evaluation](#2.4))
2. Load and visualize the policy using the scripts described above
3. Generate videos for documentation and presentations
4. Analyze rollout data for quantitative evaluation

This integration enables a complete workflow from training to analysis and presentation.

Sources: [scripts/run_policy.py:11-15](), [scripts/run_goal_conditioned_policy.py:10-14]()

---

# Page: Example Experiments

# Example Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/awac/README.md](examples/awac/README.md)
- [examples/awac/hand/awac1.py](examples/awac/hand/awac1.py)
- [examples/awac/mujoco/awac1.py](examples/awac/mujoco/awac1.py)
- [examples/ddpg.py](examples/ddpg.py)
- [examples/dqn_and_double_dqn.py](examples/dqn_and_double_dqn.py)
- [examples/her/her_dqn_gridworld.py](examples/her/her_dqn_gridworld.py)
- [examples/iql/mujoco_finetune.py](examples/iql/mujoco_finetune.py)
- [examples/sac.py](examples/sac.py)
- [rlkit/policies/argmax.py](rlkit/policies/argmax.py)
- [rlkit/samplers/in_place.py](rlkit/samplers/in_place.py)
- [rlkit/testing/debug_util.py](rlkit/testing/debug_util.py)
- [rlkit/torch/core.py](rlkit/torch/core.py)
- [rlkit/torch/data_management/normalizer.py](rlkit/torch/data_management/normalizer.py)
- [rlkit/torch/ddpg/ddpg.py](rlkit/torch/ddpg/ddpg.py)
- [rlkit/torch/sac/iql_trainer.py](rlkit/torch/sac/iql_trainer.py)
- [tests/regression/iql/halfcheetah_offline_progress.csv](tests/regression/iql/halfcheetah_offline_progress.csv)
- [tests/regression/iql/halfcheetah_online_progress.csv](tests/regression/iql/halfcheetah_online_progress.csv)
- [tests/regression/iql/test_iql_offline.py](tests/regression/iql/test_iql_offline.py)
- [tests/regression/iql/test_iql_online.py](tests/regression/iql/test_iql_online.py)

</details>



This page provides practical examples of configuring and running experiments with the various reinforcement learning algorithms implemented in RLkit. These examples serve as starting points for users to understand the typical experiment structure and customize it for their specific needs. For general information about experiment management, see [Experiment Management](#7), and for visualization tools to analyze experiment results, see [Visualization and Analysis](#7.2).

## Common Experiment Structure

All RLkit examples follow a similar structure that combines the various components of the framework to create a complete experiment. The diagram below illustrates this common pattern:

```mermaid
flowchart TD
    A["Define Experiment Function"] --> B["Setup Environments"]
    B --> C["Create Networks"]
    C --> D["Initialize Policies"]
    D --> E["Setup Path Collectors"]
    E --> F["Configure Replay Buffer"]
    F --> G["Create Trainer"]
    G --> H["Initialize Algorithm"]
    H --> I["Call algorithm.train()"]
    
    J["Define Variant Dictionary\n(hyperparameters)"] --> K["Setup Logger"]
    K --> L["Call Experiment Function"]
```

The key components that appear in most examples include:

1. **Environments**: Both exploration and evaluation environments
2. **Networks**: Policy networks, Q-function networks, value networks
3. **Path Collectors**: Components that collect data from the environment
4. **Replay Buffer**: Storage for collected transitions
5. **Trainer**: Algorithm-specific trainer that implements the learning logic
6. **Algorithm**: Orchestrates the interaction between all components
7. **Variant Dictionary**: Contains all hyperparameters for the experiment

Sources: [examples/sac.py](), [examples/ddpg.py](), [examples/dqn_and_double_dqn.py](), [examples/her/her_dqn_gridworld.py]()

## Basic Algorithm Examples

### SAC (Soft Actor-Critic)

Soft Actor-Critic is an off-policy maximum entropy deep reinforcement learning algorithm that provides sample-efficient learning while maintaining exploration.

```mermaid
graph TD
    subgraph "SAC Example Components"
        E1["NormalizedBoxEnv(HalfCheetahEnv)"] 
        P1["TanhGaussianPolicy"]
        QF1["ConcatMlp (Q-function 1)"]
        QF2["ConcatMlp (Q-function 2)"]
        TQF1["Target Q-function 1"]
        TQF2["Target Q-function 2"]
        PC1["MdpPathCollector"]
        RB1["EnvReplayBuffer"]
        T1["SACTrainer"]
        A1["TorchBatchRLAlgorithm"]
    end
    
    E1 --> |"observation/action spaces"| P1
    E1 --> |"observation/action spaces"| QF1
    E1 --> |"observation/action spaces"| QF2
    P1 --> |"exploration policy"| PC1
    QF1 --> T1
    QF2 --> T1
    TQF1 --> T1
    TQF2 --> T1
    P1 --> T1
    PC1 --> A1
    RB1 --> A1
    T1 --> A1
    E1 --> |"environments"| A1
```

Key configuration parameters for SAC:

```python
variant = dict(
    algorithm="SAC",
    version="normal",
    layer_size=256,
    replay_buffer_size=int(1E6),
    algorithm_kwargs=dict(
        num_epochs=3000,
        num_eval_steps_per_epoch=5000,
        num_trains_per_train_loop=1000,
        num_expl_steps_per_train_loop=1000,
        min_num_steps_before_training=1000,
        max_path_length=1000,
        batch_size=256,
    ),
    trainer_kwargs=dict(
        discount=0.99,
        soft_target_tau=5e-3,
        target_update_period=1,
        policy_lr=3E-4,
        qf_lr=3E-4,
        reward_scale=1,
        use_automatic_entropy_tuning=True,
    ),
)
```

To run the SAC example:
```
python examples/sac.py
```

Sources: [examples/sac.py]()

### DDPG (Deep Deterministic Policy Gradient)

DDPG is an off-policy algorithm that combines DQN with deterministic policy gradients for continuous control tasks.

```mermaid
graph TD
    subgraph "DDPG Example Components"
        E2["NormalizedBoxEnv(HalfCheetahEnv)"]
        P2["TanhMlpPolicy"]
        TP2["Target Policy"]
        QF["ConcatMlp (Q-function)"]
        TQF["Target Q-function"]
        ES["OUStrategy"]
        EP2["PolicyWrappedWithExplorationStrategy"]
        PC2["MdpPathCollector"]
        RB2["EnvReplayBuffer"]
        T2["DDPGTrainer"]
        A2["TorchBatchRLAlgorithm"]
    end
    
    E2 --> |"observation/action spaces"| P2
    E2 --> |"observation/action spaces"| QF
    P2 --> TP2
    QF --> TQF
    P2 --> |"policy"| EP2
    ES --> |"exploration strategy"| EP2
    EP2 --> |"exploration policy"| PC2
    QF --> T2
    TQF --> T2
    P2 --> T2
    TP2 --> T2
    PC2 --> A2
    RB2 --> A2
    T2 --> A2
    E2 --> |"environments"| A2
```

Key configuration parameters for DDPG:

```python
variant = dict(
    algorithm_kwargs=dict(
        num_epochs=1000,
        num_eval_steps_per_epoch=1000,
        num_trains_per_train_loop=1000,
        num_expl_steps_per_train_loop=1000,
        min_num_steps_before_training=10000,
        max_path_length=1000,
        batch_size=128,
    ),
    trainer_kwargs=dict(
        use_soft_update=True,
        tau=1e-2,
        discount=0.99,
        qf_learning_rate=1e-3,
        policy_learning_rate=1e-4,
    ),
    qf_kwargs=dict(
        hidden_sizes=[400, 300],
    ),
    policy_kwargs=dict(
        hidden_sizes=[400, 300],
    ),
    replay_buffer_size=int(1E6),
)
```

To run the DDPG example:
```
python examples/ddpg.py
```

Sources: [examples/ddpg.py](), [rlkit/torch/ddpg/ddpg.py]()

### DQN (Deep Q-Network)

DQN is a value-based reinforcement learning algorithm that uses neural networks to learn the Q-function, suitable for discrete action spaces.

```mermaid
graph TD
    subgraph "DQN Example Components"
        E3["CartPole-v0"]
        QN["Mlp (Q-network)"]
        TQN["Target Q-network"]
        EP3["PolicyWrappedWithExplorationStrategy"]
        EPS["EpsilonGreedy"]
        AP["ArgmaxDiscretePolicy"]
        PC3["MdpPathCollector"]
        RB3["EnvReplayBuffer"]
        T3["DQNTrainer"]
        A3["TorchBatchRLAlgorithm"]
    end
    
    E3 --> |"observation/action spaces"| QN
    QN --> TQN
    QN --> |"q-values"| AP
    AP --> |"policy"| EP3
    EPS --> |"exploration strategy"| EP3
    EP3 --> |"exploration policy"| PC3
    AP --> |"evaluation policy"| PC3
    QN --> T3
    TQN --> T3
    PC3 --> A3
    RB3 --> A3
    T3 --> A3
    E3 --> |"environments"| A3
```

Key configuration parameters for DQN:

```python
variant = dict(
    algorithm="DQN",
    version="normal",
    layer_size=256,
    replay_buffer_size=int(1E6),
    algorithm_kwargs=dict(
        num_epochs=3000,
        num_eval_steps_per_epoch=5000,
        num_trains_per_train_loop=1000,
        num_expl_steps_per_train_loop=1000,
        min_num_steps_before_training=1000,
        max_path_length=1000,
        batch_size=256,
    ),
    trainer_kwargs=dict(
        discount=0.99,
        learning_rate=3E-4,
    ),
)
```

To run the DQN example:
```
python examples/dqn_and_double_dqn.py
```

Sources: [examples/dqn_and_double_dqn.py]()

## Advanced Algorithm Examples

### HER (Hindsight Experience Replay)

HER is a technique for learning from sparse rewards by relabeling goal states, particularly useful in goal-conditioned environments.

```mermaid
graph TD
    subgraph "HER Example Components"
        E4["GoalGridworld-v0"]
        QFH["ConcatMlp (Q-function)"]
        TQFH["ConcatMlp (Target Q-function)"]
        APH["ArgmaxDiscretePolicy"]
        EPH["PolicyWrappedWithExplorationStrategy"]
        EPSH["EpsilonGreedy"]
        PCH["GoalConditionedPathCollector"]
        RBH["ObsDictRelabelingBuffer"]
        T4["DQNTrainer"]
        TH["HERTrainer"]
        A4["TorchBatchRLAlgorithm"]
    end
    
    E4 --> |"observation/goal spaces"| QFH
    QFH --> TQFH
    QFH --> |"q-values"| APH
    APH --> |"policy"| EPH
    EPSH --> |"exploration strategy"| EPH
    APH --> |"evaluation policy"| PCH
    EPH --> |"exploration policy"| PCH
    PCH --> |"collected paths"| RBH
    RBH --> |"relabeled data"| T4
    QFH --> T4
    TQFH --> T4
    T4 --> TH
    TH --> A4
    PCH --> A4
    RBH --> A4
    E4 --> |"environments"| A4
```

Key configuration parameters for HER:

```python
variant = dict(
    algo_kwargs=dict(
        num_epochs=100,
        max_path_length=50,
        num_eval_steps_per_epoch=1000,
        num_expl_steps_per_train_loop=1000,
        num_trains_per_train_loop=1000,
        min_num_steps_before_training=1000,
        batch_size=128,
    ),
    trainer_kwargs=dict(
        discount=0.99,
    ),
    replay_buffer_kwargs=dict(
        max_size=100000,
        fraction_goals_rollout_goals=0.2,  # equal to k = 4 in HER paper
        fraction_goals_env_goals=0.0,
    ),
)
```

To run the HER example:
```
python examples/her/her_dqn_gridworld.py
```

Sources: [examples/her/her_dqn_gridworld.py]()

### IQL (Implicit Q-Learning)

IQL is an offline reinforcement learning algorithm that learns from fixed datasets without additional environment interaction.

```mermaid
graph TD
    subgraph "IQL Example Components"
        E5["D4RL Environment"]
        P5["GaussianPolicy"]
        QF1I["ConcatMlp (Q-function 1)"]
        QF2I["ConcatMlp (Q-function 2)"]
        TQF1I["Target Q-function 1"]
        TQF2I["Target Q-function 2"]
        VF["Value Function"]
        PL["HDF5PathLoader"]
        PC5["MdpPathCollector"]
        RB5["EnvReplayBuffer"]
        T5["IQLTrainer"]
        A5["TorchBatchRLAlgorithm"]
    end
    
    E5 --> |"observation/action spaces"| P5
    E5 --> |"observation/action spaces"| QF1I
    E5 --> |"observation/action spaces"| QF2I
    E5 --> |"observation space"| VF
    QF1I --> TQF1I
    QF2I --> TQF2I
    PL --> |"offline data"| RB5
    P5 --> |"policy"| PC5
    QF1I --> T5
    QF2I --> T5
    TQF1I --> T5
    TQF2I --> T5
    VF --> T5
    P5 --> T5
    PC5 --> A5
    RB5 --> A5
    T5 --> A5
    E5 --> |"environments"| A5
```

Key configuration parameters for IQL:

```python
variant = dict(
    algo_kwargs=dict(
        start_epoch=-1000, # offline epochs
        num_epochs=1001, # online epochs
        batch_size=256,
        num_eval_steps_per_epoch=1000,
        num_trains_per_train_loop=1000,
        num_expl_steps_per_train_loop=1000,
        min_num_steps_before_training=1000,
    ),
    max_path_length=1000,
    replay_buffer_size=int(2E6),
    layer_size=256,
    policy_class=GaussianPolicy,
    policy_kwargs=dict(
        hidden_sizes=[256, 256, ],
        max_log_std=0,
        min_log_std=-6,
        std_architecture="values",
    ),
    qf_kwargs=dict(
        hidden_sizes=[256, 256, ],
    ),
    algorithm="SAC",
    version="normal",
    collection_mode='batch',
    trainer_class=IQLTrainer,
    trainer_kwargs=dict(
        discount=0.99,
        policy_lr=3E-4,
        qf_lr=3E-4,
        reward_scale=1,
        soft_target_tau=0.005,
        beta=1.0 / 3,
        quantile=0.7,
        clip_score=100,
    ),
    load_demos=False,
    load_env_dataset_demos=True,
    env_id='halfcheetah-medium-v2',
    normalize_rewards_by_return_range=True,
)
```

To run the IQL example:
```
python examples/iql/mujoco_finetune.py
```

Sources: [examples/iql/mujoco_finetune.py](), [rlkit/torch/sac/iql_trainer.py]()

### AWAC (Advantage Weighted Actor Critic)

AWAC is a hybrid algorithm that combines the sample efficiency of off-policy RL with the stability of policy gradients by using a weighted maximum likelihood.

Key configuration parameters for AWAC:

```python
variant = dict(
    num_epochs=501,
    num_eval_steps_per_epoch=1000,
    num_trains_per_train_loop=1000,
    num_expl_steps_per_train_loop=1000,
    min_num_steps_before_training=1000,
    max_path_length=1000,
    batch_size=1024,
    algorithm="AWAC",
    replay_buffer_size=int(1E6),
    policy_class=GaussianPolicy,
    policy_kwargs=dict(
        hidden_sizes=[256, 256, ],
        max_log_std=0,
        min_log_std=-6,
        std_architecture="values",
    ),
    qf_kwargs=dict(
        hidden_sizes=[256, 256, ],
    ),
    trainer_kwargs=dict(
        discount=0.99,
        soft_target_tau=5e-3,
        target_update_period=1,
        policy_lr=3E-4,
        qf_lr=3E-4,
        reward_scale=1,
        beta=1,
        use_automatic_entropy_tuning=False,
        alpha=0,
        compute_bc=False,
        awr_min_q=True,
    ),
    load_demos=True,
    pretrain_policy=True,
    pretrain_rl=True,
)
```

For dexterous manipulation tasks, AWAC requires additional environment setup as detailed in the README file.

Sources: [examples/awac/README.md](), [examples/awac/hand/awac1.py](), [examples/awac/mujoco/awac1.py]()

## Comparative Parameter Guide

The table below summarizes key hyperparameters across different algorithm examples:

| Parameter | SAC | DDPG | DQN | HER | IQL | AWAC |
|-----------|-----|------|-----|-----|-----|------|
| `num_epochs` | 3000 | 1000 | 3000 | 100 | 1001 | 501 |
| `batch_size` | 256 | 128 | 256 | 128 | 256 | 1024 |
| `replay_buffer_size` | 1E6 | 1E6 | 1E6 | 1E5 | 2E6 | 1E6 |
| `discount` | 0.99 | 0.99 | 0.99 | 0.99 | 0.99 | 0.99 |
| `policy_lr` | 3E-4 | 1E-4 | - | - | 3E-4 | 3E-4 |
| `q_lr/qf_lr` | 3E-4 | 1E-3 | 3E-4 | - | 3E-4 | 3E-4 |
| `soft_target_tau` | 5E-3 | 1E-2 | - | - | 5E-3 | 5E-3 |
| `environment` | HalfCheetah | HalfCheetah | CartPole | GoalGridworld | D4RL | Various |
| `algorithm_class` | TorchBatchRLAlgorithm | TorchBatchRLAlgorithm | TorchBatchRLAlgorithm | TorchBatchRLAlgorithm | TorchBatchRLAlgorithm | TorchBatchRLAlgorithm |

Sources: [examples/sac.py](), [examples/ddpg.py](), [examples/dqn_and_double_dqn.py](), [examples/her/her_dqn_gridworld.py](), [examples/iql/mujoco_finetune.py](), [examples/awac/mujoco/awac1.py]()

## Experiment Execution Pattern

All example experiments follow a similar execution pattern, illustrated below:

```mermaid
sequenceDiagram
    participant User
    participant Launcher as Launcher Utility
    participant Logger as Setup Logger
    participant Exp as Experiment Function
    participant Algo as TorchBatchRLAlgorithm
    participant Trainer as Algorithm Trainer
    participant Env as Environment
    
    User->>Launcher: Run script with variant
    Launcher->>Logger: Setup experiment logging
    Launcher->>Exp: Call experiment function
    Exp->>Env: Initialize environments
    Exp->>Trainer: Create trainer with networks
    Exp->>Algo: Initialize algorithm
    Algo->>Algo: Move to specified device (CPU/GPU)
    Algo->>Trainer: Collect initial data
    loop Training Loop
        Algo->>Env: Collect evaluation data
        Algo->>Env: Collect exploration data
        Algo->>Trainer: Train from collected data
        Trainer->>Trainer: Update networks
        Algo->>Logger: Log statistics
    end
    Algo->>Logger: Save final results
    Launcher->>User: Return experiment results
```

Sources: [examples/sac.py:80-98](), [examples/ddpg.py:69-98](), [examples/dqn_and_double_dqn.py:74-97]()

## Customizing Experiments

To adapt these examples for your own use cases:

1. **Environment**: Replace the environment with your own environment implementation that follows the gym interface
2. **Network Architecture**: Adjust the network sizes and structures in the policy and Q-function kwargs
3. **Training Parameters**: Modify the algorithm_kwargs and trainer_kwargs dictionaries
4. **Logging and Evaluation**: Configure logging via the setup_logger function
5. **Execution Mode**: Set up for local or distributed execution via launcher configuration

The modular design of RLkit makes it easy to mix and match components while keeping the overall experiment structure intact.

Sources: All example files