<!-- source: DeepWiki mcp.deepwiki.com · repo rail-berkeley/rlkit · page 4 Data Collection and Management · fetched 2026-11-13 -->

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

