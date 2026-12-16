<!-- source: DeepWiki mcp.deepwiki.com · repo HumanCompatibleAI/imitation · page 4 Data Management · fetched 2026-11-13 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tutorials/5a_train_preference_comparisons_with_cnn.ipynb](docs/tutorials/5a_train_preference_comparisons_with_cnn.ipynb)
- [docs/tutorials/6_train_mce.ipynb](docs/tutorials/6_train_mce.ipynb)
- [src/imitation/data/buffer.py](src/imitation/data/buffer.py)
- [src/imitation/data/rollout.py](src/imitation/data/rollout.py)
- [src/imitation/data/types.py](src/imitation/data/types.py)
- [src/imitation/policies/exploration_wrapper.py](src/imitation/policies/exploration_wrapper.py)
- [tests/data/test_rollout.py](tests/data/test_rollout.py)
- [tests/data/test_types.py](tests/data/test_types.py)
- [tests/policies/test_exploration_wrapper.py](tests/policies/test_exploration_wrapper.py)

</details>



This document covers the data management system in the imitation learning library, including core data types, trajectory generation, data storage, and data transformations. The system handles the flow of demonstration data from expert policies through various processing stages to training algorithms.

For information about training scripts that consume this data, see [Training and Execution](#5). For details about specific algorithm implementations, see [Core Algorithms](#3).

## Core Data Types and Structures

The library defines a hierarchy of data types to represent observations, trajectories, and transitions in a structured way.

### Primary Data Types

**Core Data Type Hierarchy**
```mermaid
classDiagram
    class Observation {
        <<union>>
        np.ndarray | DictObs
    }
    
    class DictObs {
        -Dict[str, np.ndarray] _d
        +from_obs_list(obs_list)
        +stack(dictobs_list)
        +concatenate(dictobs_list)
        +map_arrays(fn)
        +unwrap()
    }
    
    class Trajectory {
        +Observation obs
        +np.ndarray acts
        +Optional[np.ndarray] infos
        +bool terminal
        +__len__()
        +__eq__(other)
    }
    
    class TrajectoryWithRew {
        +np.ndarray rews
    }
    
    class TransitionsMinimal {
        +Observation obs
        +np.ndarray acts
        +np.ndarray infos
        +__len__()
        +__getitem__(key)
    }
    
    class Transitions {
        +Observation next_obs
        +np.ndarray dones
    }
    
    class TransitionsWithRew {
        +np.ndarray rews
    }
    
    Observation <|-- DictObs
    Trajectory <|-- TrajectoryWithRew
    TransitionsMinimal <|-- Transitions
    Transitions <|-- TransitionsWithRew
    
    Trajectory --> Observation : contains
    TransitionsMinimal --> Observation : contains
    Transitions --> Observation : contains next_obs
```

The `DictObs` class handles dictionary-based observations from environments with complex observation spaces, providing array-like operations while maintaining the dictionary structure. `Trajectory` objects represent complete episodes, while `Transitions` represent individual state-action-next_state tuples.

Sources: [src/imitation/data/types.py:37-441]()

### Data Validation and Constraints

All data types include comprehensive input validation to ensure shape consistency and proper data types:

| Data Type | Key Constraints |
|-----------|----------------|
| `Trajectory` | `len(obs) == len(acts) + 1`, `len(infos) == len(acts)` if infos present |
| `TrajectoryWithRew` | `rews.shape == (len(acts),)`, `rews.dtype` must be float |
| `Transitions` | All arrays same length, `obs.shape == next_obs.shape`, `dones` must be boolean |
| `DictObs` | All constituent arrays must have same first dimension |

Sources: [src/imitation/data/types.py:393-440](), [src/imitation/data/types.py:515-621]()

## Trajectory Generation System

The rollout system converts policies into demonstration data through environment interaction.

**Rollout Generation Pipeline**
```mermaid
flowchart TD
    Policy["policy: AnyPolicy"] --> PolicyCallable["policy_to_callable()"]
    VecEnv["venv: VecEnv"] --> PolicyCallable
    PolicyCallable --> GenerateTrajectories["generate_trajectories()"]
    
    SampleUntil["sample_until: GenTrajTerminationFn"] --> GenerateTrajectories
    RNG["rng: np.random.Generator"] --> GenerateTrajectories
    
    GenerateTrajectories --> TrajectoryAccumulator["TrajectoryAccumulator"]
    TrajectoryAccumulator --> AddSteps["add_steps_and_auto_finish()"]
    AddSteps --> FinishTrajectory["finish_trajectory()"]
    FinishTrajectory --> TrajectoryList["List[TrajectoryWithRew]"]
    
    TrajectoryList --> Rollout["rollout()"]
    Rollout --> UnwrapTraj["unwrap_traj()"]
    Rollout --> ExcludeInfos["exclude_infos"]
    Rollout --> FinalTrajectories["Final Trajectories"]
```

### Policy Conversion System

The `policy_to_callable()` function normalizes different policy types into a consistent interface:

- `BaseAlgorithm`/`BasePolicy` objects → uses `.predict()` method
- Callable functions → used directly  
- `None` → random policy using `action_space.sample()`

Sources: [src/imitation/data/rollout.py:287-379]()

### Trajectory Accumulation

The `TrajectoryAccumulator` class builds trajectories step-by-step during environment interaction:

```python
# Key methods from TrajectoryAccumulator
def add_step(self, step_dict, key=None)  # Add single step
def finish_trajectory(self, key, terminal)  # Complete trajectory
def add_steps_and_auto_finish(self, acts, obs, rews, dones, infos)  # Batch processing
```

This handles the complexity of vectorized environments where multiple episodes may complete simultaneously.

Sources: [src/imitation/data/rollout.py:57-188]()

### Termination Conditions

The system provides flexible termination conditions through `GenTrajTerminationFn`:

| Function | Purpose |
|----------|---------|
| `make_min_episodes(n)` | Collect at least n complete episodes |
| `make_min_timesteps(n)` | Collect at least n timesteps |
| `make_sample_until(min_timesteps, min_episodes)` | Combined conditions |

Sources: [src/imitation/data/rollout.py:193-271]()

## Data Storage and Buffering

The library provides buffering mechanisms for efficient data storage and sampling during training.

**Buffer Architecture**
```mermaid
classDiagram
    class Buffer {
        +int capacity
        +Mapping[str, Tuple] sample_shapes  
        -Mapping[str, np.ndarray] _arrays
        -int _n_data
        -int _idx
        +from_data(data, capacity)
        +store(data, truncate_ok)
        +sample(n_samples)
        +size()
    }
    
    class ReplayBuffer {
        +int capacity
        -Buffer _buffer
        +from_data(transitions, capacity)
        +store(transitions, truncate_ok)
        +sample(n_samples)
        +size()
    }
    
    class TransitionsWithRew {
        +Observation obs
        +np.ndarray acts
        +Observation next_obs
        +np.ndarray dones
        +np.ndarray rews
        +np.ndarray infos
    }
    
    Buffer <-- ReplayBuffer : contains
    ReplayBuffer --> TransitionsWithRew : stores/samples
```

### Buffer Implementation Details

The `Buffer` class implements a FIFO ring buffer with these characteristics:

- **Fixed capacity**: Prevents memory overflow during long training runs
- **FIFO replacement**: Old data is overwritten when capacity is exceeded  
- **Uniform sampling**: Supports random sampling with replacement
- **Flexible schemas**: Handles arbitrary combinations of array types

Key operations:
- `store()`: Add new data with optional truncation
- `sample()`: Randomly sample n examples  
- `from_data()`: Factory method to create pre-populated buffers

Sources: [src/imitation/data/buffer.py:30-238]()

### ReplayBuffer Specialization

`ReplayBuffer` wraps the generic `Buffer` class specifically for transition data:

- Automatically infers shapes from environment or explicit parameters
- Handles `Transitions` dataclass conversion
- Validates observation and action space compatibility

Sources: [src/imitation/data/buffer.py:240-417]()

## Data Transformations

The system provides utilities to convert between different data representations.

**Data Transformation Pipeline**
```mermaid
flowchart LR
    Trajectories["List[Trajectory]"] --> FlattenTrajectories["flatten_trajectories()"]
    FlattenTrajectories --> Transitions["Transitions"]
    
    TrajectoryWithRew["List[TrajectoryWithRew]"] --> FlattenWithRew["flatten_trajectories_with_rew()"]
    FlattenWithRew --> TransitionsWithRew["TransitionsWithRew"]
    
    Policy["AnyPolicy"] --> GenerateTransitions["generate_transitions()"]
    VecEnv["VecEnv"] --> GenerateTransitions
    GenerateTransitions --> TransitionsWithRew
    
    GenerateTransitions --> GenerateTrajectories["generate_trajectories()"]
    GenerateTrajectories --> FlattenWithRew
```

### Trajectory Flattening

The `flatten_trajectories()` function converts episode data into individual transitions by:

1. Extracting `(obs[t], acts[t], obs[t+1])` tuples from trajectories
2. Setting `dones[t] = trajectory.terminal` for final timesteps  
3. Preserving info dictionaries for each transition
4. Concatenating data from multiple trajectories

This transformation enables algorithms that work on individual transitions rather than complete episodes.

Sources: [src/imitation/data/rollout.py:563-621]()

### Direct Transition Generation

For algorithms requiring transition data, `generate_transitions()` provides a direct path:

```python
def generate_transitions(
    policy: AnyPolicy,
    venv: VecEnv, 
    n_timesteps: int,
    rng: np.random.Generator,
    truncate: bool = True
) -> TransitionsWithRew
```

This combines trajectory generation with flattening and optional truncation to exact sample counts.

Sources: [src/imitation/data/rollout.py:624-666]()

## Integration with Training Systems

The data management system integrates with the broader training infrastructure through standardized interfaces.

**Data Flow Integration**
```mermaid
flowchart TB
    subgraph "Data Generation"
        ExpertPolicy["Expert Policy"] --> GenerateTrajectories
        Environment["VecEnv"] --> GenerateTrajectories
        GenerateTrajectories --> Trajectories["Trajectories"]
    end
    
    subgraph "Data Storage"
        Trajectories --> ReplayBuffer
        ReplayBuffer --> SampledTransitions["Sampled Transitions"]
    end
    
    subgraph "Training Algorithms"
        SampledTransitions --> BC["Behavioral Cloning"]
        SampledTransitions --> GAIL["GAIL/AIRL"]
        SampledTransitions --> DAgger["DAgger"]
        Trajectories --> PreferenceComparisons["Preference Comparisons"]
    end
    
    subgraph "Evaluation"
        Trajectories --> RolloutStats["rollout_stats()"]
        RolloutStats --> Metrics["Performance Metrics"]
    end
```

### Statistics and Analysis

The `rollout_stats()` function computes comprehensive statistics from trajectory data:

- Episode returns (min, mean, std, max)
- Trajectory lengths  
- Monitor-based metrics (when available)
- Sample counts

This provides standardized evaluation metrics across different algorithms and environments.

Sources: [src/imitation/data/rollout.py:509-561]()

### Unwrapping and Preprocessing

The system supports environment wrapper unwrapping through `unwrap_traj()`, which uses `RolloutInfoWrapper`-captured data to retrieve original observations and rewards, bypassing wrapper modifications during evaluation.

Sources: [src/imitation/data/rollout.py:30-54]()

---

