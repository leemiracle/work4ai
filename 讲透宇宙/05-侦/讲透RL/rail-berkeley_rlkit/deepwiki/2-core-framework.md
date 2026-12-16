<!-- source: DeepWiki mcp.deepwiki.com · repo rail-berkeley/rlkit · page 2 Core Framework · fetched 2026-11-13 -->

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

