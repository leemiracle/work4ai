<!-- source: DeepWiki mcp.deepwiki.com · repo openai/gym · page 4 Advanced Features · fetched 2026-11-13 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym/vector/async_vector_env.py](gym/vector/async_vector_env.py)
- [gym/vector/sync_vector_env.py](gym/vector/sync_vector_env.py)
- [gym/vector/vector_env.py](gym/vector/vector_env.py)
- [gym/wrappers/README.md](gym/wrappers/README.md)
- [gym/wrappers/__init__.py](gym/wrappers/__init__.py)
- [gym/wrappers/monitoring/video_recorder.py](gym/wrappers/monitoring/video_recorder.py)
- [gym/wrappers/record_video.py](gym/wrappers/record_video.py)
- [gym/wrappers/vector_list_info.py](gym/wrappers/vector_list_info.py)
- [tests/vector/test_async_vector_env.py](tests/vector/test_async_vector_env.py)
- [tests/vector/test_sync_vector_env.py](tests/vector/test_sync_vector_env.py)
- [tests/vector/test_vector_env.py](tests/vector/test_vector_env.py)
- [tests/vector/test_vector_env_info.py](tests/vector/test_vector_env_info.py)
- [tests/wrappers/test_record_episode_statistics.py](tests/wrappers/test_record_episode_statistics.py)
- [tests/wrappers/test_record_video.py](tests/wrappers/test_record_video.py)
- [tests/wrappers/test_vector_list_info.py](tests/wrappers/test_vector_list_info.py)

</details>



This page documents advanced features in OpenAI Gym that extend its functionality for specialized use cases. These features provide additional capabilities beyond the basic environment interface, enabling more complex experimental setups and enhancing research workflows. We'll cover parallel environment execution with vector environments, video recording, environment checking, and other utilities for advanced usage patterns.

For basic usage of environments, see [Core API](#2). For information about creating custom environments, see [Development Guide](#5).

## Vector Environments

Vector environments allow running multiple environment instances in parallel, either synchronously or asynchronously. This is particularly useful for:

1. Training agents on multiple environments simultaneously, improving sample efficiency
2. Running multiple environment configurations for hyperparameter tuning
3. Collecting diverse experience from parallel environments

```mermaid
classDiagram
    class VectorEnv {
        +num_envs: int
        +single_observation_space: Space
        +single_action_space: Space
        +observation_space: BatchedSpace
        +action_space: BatchedSpace
        +reset() → batch_obs, infos
        +step(batch_actions) → batch_obs, batch_rewards, batch_terminateds, batch_truncateds, infos
        +reset_async()
        +reset_wait()
        +step_async(batch_actions)
        +step_wait()
    }
    
    class SyncVectorEnv {
        +envs: List[Env]
        +reset()
        +step(batch_actions)
        +call(name, *args, **kwargs)
    }
    
    class AsyncVectorEnv {
        +parent_pipes: List[Pipe]
        +processes: List[Process]
        +shared_memory: bool
        +reset_async()
        +reset_wait()
        +step_async(batch_actions)
        +step_wait()
    }
    
    VectorEnv <|-- SyncVectorEnv
    VectorEnv <|-- AsyncVectorEnv
```

Sources: [gym/vector/vector_env.py:12-276](), [gym/vector/sync_vector_env.py:15-236](), [gym/vector/async_vector_env.py:42-684]()

### VectorEnv Base Class

The `VectorEnv` is the abstract base class for all vector environments. It provides the interface for batched operations across multiple environments.

Key components of the `VectorEnv` class:
- **Batched spaces**: Both observation and action spaces are batched versions of the single environment spaces
- **Asynchronous API**: Provides both synchronous methods (`reset()`, `step()`) and asynchronous methods (`reset_async()`, `reset_wait()`, `step_async()`, `step_wait()`)
- **Utility methods**: `call()`, `set_attr()`, and `get_attr()` for interacting with underlying environments

Sources: [gym/vector/vector_env.py:12-276]()

### SyncVectorEnv

`SyncVectorEnv` runs multiple environments serially (one after another) within a single process.

```python
env = gym.vector.SyncVectorEnv([
    lambda: gym.make("CartPole-v1", g=9.81),
    lambda: gym.make("CartPole-v1", g=1.62)
])
observations, infos = env.reset()
```

Characteristics:
- Simpler implementation, easier to debug
- No concurrency or inter-process communication
- Lower performance for computationally expensive environments
- No shared memory overhead

Sources: [gym/vector/sync_vector_env.py:15-236]()

### AsyncVectorEnv

`AsyncVectorEnv` runs multiple environments in parallel using Python's multiprocessing, improving performance for CPU-bound environments.

```python
env = gym.vector.AsyncVectorEnv([
    lambda: gym.make("CartPole-v1", g=9.81),
    lambda: gym.make("CartPole-v1", g=1.62)
])
observations, infos = env.reset()
```

```mermaid
flowchart TD
    subgraph "Main Process"
        MainEnv["AsyncVectorEnv"]
        AsyncReset["reset_async()"]
        AsyncStep["step_async()"]
        SyncReset["reset()"]
        SyncStep["step()"]
        ResetWait["reset_wait()"]
        StepWait["step_wait()"]
    end
    
    subgraph "Worker Processes"
        Worker1["Worker Process 1"]
        Worker2["Worker Process 2"]
        Worker3["Worker Process 3"]
        Env1["Environment 1"]
        Env2["Environment 2"]
        Env3["Environment 3"]
    end
    
    subgraph "Communication"
        Pipes["Parent/Child Pipes"]
        SharedMem["Shared Memory\n(for observations)"]
    end
    
    SyncReset --> AsyncReset
    SyncReset --> ResetWait
    SyncStep --> AsyncStep
    SyncStep --> StepWait
    
    AsyncReset --> Pipes
    AsyncStep --> Pipes
    Pipes --> Worker1
    Pipes --> Worker2
    Pipes --> Worker3
    
    Worker1 --> Env1
    Worker2 --> Env2
    Worker3 --> Env3
    
    Worker1 -.-> SharedMem
    Worker2 -.-> SharedMem
    Worker3 -.-> SharedMem
    
    SharedMem -.-> ResetWait
    SharedMem -.-> StepWait
    Pipes --> ResetWait
    Pipes --> StepWait
```

Characteristics:
- Improved performance through parallelism
- Optional shared memory for efficient observation handling
- More complex implementation with process communication
- Requires careful error handling across processes

Key parameters:
- `shared_memory`: When `True`, uses shared memory for observations instead of pipes (more efficient for large observations)
- `daemon`: Controls whether worker processes are daemonic (quit when main process quits)
- `context`: Multiprocessing context to use (e.g., 'spawn', 'fork', 'forkserver')

Sources: [gym/vector/async_vector_env.py:42-684]()

### Vector Environment Info Format

Vector environments use a special format for the `info` dictionaries to handle batched environments:

```
{
    "key": np.array([val1, val2, val3, ...]),
    "_key": np.array([True, False, True, ...])  # Boolean mask indicating which environments provided this info
}
```

This format allows for efficient batching of heterogeneous information. The `VectorListInfo` wrapper can convert this to a more familiar list format if needed:

```python
env = gym.vector.make("CartPole-v1", num_envs=3)
env = gym.wrappers.VectorListInfo(env)  # Converts to list format: [{}, {}, {}]
```

Sources: [gym/vector/vector_env.py:208-258](), [gym/wrappers/vector_list_info.py:1-112]()

## Video Recording

Gym includes a video recording framework that allows capturing videos of environment renderings, useful for analysis, debugging, and visualization of agent behavior.

```mermaid
flowchart TD
    subgraph "RecordVideo Wrapper"
        RecordVideo["RecordVideo Wrapper"]
        VideoTrigger["Episode/Step Trigger"]
        Configure["Configure Recording Settings"]
        Start["start_video_recorder()"]
        CaptureFrame["capture_frame()"]
        Close["close_video_recorder()"]
    end
    
    subgraph "VideoRecorder"
        VideoRecorder["VideoRecorder"]
        Frames["recorded_frames: List"]
        WriteVideo["write_videofile()"]
        MoviePy["MoviePy Library"]
    end
    
    subgraph "Environment"
        EnvRender["env.render()"]
        RGBArray["RGB Array Output"]
    end
    
    RecordVideo --> Configure
    VideoTrigger --> Start
    Start --> VideoRecorder
    EnvRender --> RGBArray
    RGBArray --> CaptureFrame
    CaptureFrame --> Frames
    Close --> WriteVideo
    WriteVideo --> MoviePy
```

Sources: [gym/wrappers/record_video.py:1-212](), [gym/wrappers/monitoring/video_recorder.py:1-179]()

### RecordVideo Wrapper

The `RecordVideo` wrapper allows automatic recording of episodes based on triggers:

```python
env = gym.make("CartPole-v1", render_mode="rgb_array")
env = gym.wrappers.RecordVideo(
    env,
    video_folder="videos",
    episode_trigger=lambda episode_id: episode_id % 10 == 0  # Record every 10th episode
)
```

Key features:
- Can trigger recording based on episode number or step number
- Configurable video length
- Automatically adds metadata to recordings

Sources: [gym/wrappers/record_video.py:27-212]()

### Recording Triggers

Two types of triggers are supported:

1. **Episode Trigger**: Function that takes episode ID and returns True when recording should start
2. **Step Trigger**: Function that takes step ID and returns True when recording should start

The default trigger uses a capped cubic schedule that captures episodes 0, 1, 8, 27, ..., k³, ..., 1000, 2000, 3000, etc.

```python
def capped_cubic_video_schedule(episode_id):
    if episode_id < 1000:
        return int(round(episode_id ** (1.0 / 3))) ** 3 == episode_id
    else:
        return episode_id % 1000 == 0
```

Sources: [gym/wrappers/record_video.py:10-24]()

### Technical Implementation

The implementation uses:

1. `RecordVideo` wrapper that handles when to start/stop recording
2. `VideoRecorder` class that handles the actual frame capture and video writing
3. MoviePy as the backend for encoding frames into video files

Requirements:
- Environment must use a render mode of `"rgb_array"` or `"rgb_array_list"`
- MoviePy must be installed (`pip install moviepy`)

Sources: [gym/wrappers/monitoring/video_recorder.py:11-179]()

## Environment Checking

Environment checkers validate environment implementations to ensure they conform to the Gym API specifications. These are valuable for both environment developers and users to catch common mistakes.

The `PassiveEnvChecker` wrapper is automatically applied by `gym.make()` and performs runtime checks on:
- Observation and action space adherence
- Return value formats
- Action space sampling
- Reset and step API compliance

This can be disabled by passing `disable_env_checker=True` to `gym.make()`.

Sources: None provided in the excerpts, but referenced in the documentation

## Composing Advanced Features

Advanced features can be composed to create sophisticated experimental setups. Here's a visualization of how these components can be combined:

```mermaid
flowchart TD
    subgraph "Environment Creation"
        Make["gym.make()"]
        Env["Base Environment"]
    end
    
    subgraph "Vector Environment Layer"
        VecMake["gym.vector.make()"]
        AsyncVec["AsyncVectorEnv"]
        SyncVec["SyncVectorEnv"]
    end
    
    subgraph "Recording Layer"
        RecordVideo["RecordVideo"]
        RecordStats["RecordEpisodeStatistics"]
    end
    
    subgraph "Info Formatting Layer"
        VectorListInfo["VectorListInfo"]
    end
    
    Make --> Env
    VecMake --> AsyncVec
    VecMake --> SyncVec
    AsyncVec --> RecordStats
    SyncVec --> RecordStats
    RecordStats --> RecordVideo
    RecordVideo --> VectorListInfo
    
    classDef important fill:#f9f,stroke:#333,stroke-width:2px;
    class VectorListInfo,RecordVideo,AsyncVec important
```

Sources: [gym/wrappers/__init__.py:1-24](), [tests/wrappers/test_record_video.py:57-87](), [tests/wrappers/test_vector_list_info.py:1-59]()

### Wrapper Ordering Considerations

When composing multiple wrappers, the order matters:

1. `VectorListInfo` should be the outermost wrapper if used with other wrappers that operate on info dictionaries
2. `RecordEpisodeStatistics` should be applied before `VectorListInfo` but after vector environment creation
3. `RecordVideo` can be applied at various levels depending on recording needs

Incorrect wrapper order can lead to errors or unexpected behavior:

```python
# Correct order
env = gym.vector.make("CartPole-v1", num_envs=3)
env = gym.wrappers.RecordEpisodeStatistics(env)
env = gym.wrappers.VectorListInfo(env)

# Incorrect order - will raise an error
env = gym.vector.make("CartPole-v1", num_envs=3)
env = gym.wrappers.VectorListInfo(env)
env = gym.wrappers.RecordEpisodeStatistics(env)  # Error!
```

Sources: [tests/wrappers/test_record_episode_statistics.py:69-76](), [tests/wrappers/test_vector_list_info.py:40-58]()

## Advanced Monitoring and Metrics

The `RecordEpisodeStatistics` wrapper tracks episode statistics (returns, lengths, times) and is especially useful with vector environments:

```python
env = gym.vector.make("CartPole-v1", num_envs=4)
env = gym.wrappers.RecordEpisodeStatistics(env)
```

This provides metrics in the info dictionary with episode returns, lengths, and times:

```
{
    "episode": {
        "r": np.array([100.0, 0.0, 42.5, 0.0]),  # episode returns
        "l": np.array([45.0, 0.0, 12.0, 0.0]),   # episode lengths
        "t": np.array([12.3, 0.0, 3.2, 0.0])     # episode times
    },
    "_episode": np.array([True, False, True, False])  # mask
}
```

When using `VectorListInfo`, this becomes:
```
[
    {"episode": {"r": 100.0, "l": 45.0, "t": 12.3}},
    {},
    {"episode": {"r": 42.5, "l": 12.0, "t": 3.2}},
    {}
]
```

Sources: [tests/wrappers/test_record_episode_statistics.py:1-103](), [gym/wrappers/vector_list_info.py:80-111]()

## Summary of Advanced Features

The table below summarizes the key advanced features available in Gym:

| Feature | Purpose | Key Classes | Common Use Cases |
|---------|---------|-------------|------------------|
| Vector Environments | Run multiple environments in parallel | `AsyncVectorEnv`, `SyncVectorEnv` | Distributed training, sample efficiency |
| Video Recording | Capture environment visualizations | `RecordVideo`, `VideoRecorder` | Visualization, debugging, demonstrations |
| Vector Info Handling | Format information from vector environments | `VectorListInfo` | Simplify info processing, compatibility |
| Episode Statistics | Track performance metrics | `RecordEpisodeStatistics` | Monitoring, evaluation, logging |
| Environment Checking | Validate environment implementations | `PassiveEnvChecker` | Development, debugging |

These advanced features can dramatically simplify complex reinforcement learning workflows and provide powerful tools for research and development.

---

