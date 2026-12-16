<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-engine · page 3 Environment System · fetched 2026-11-13 -->

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ding/bonus/config.py](ding/bonus/config.py)
- [ding/bonus/ppof.py](ding/bonus/ppof.py)
- [ding/data/level_replay/level_sampler.py](ding/data/level_replay/level_sampler.py)
- [ding/envs/env/default_wrapper.py](ding/envs/env/default_wrapper.py)
- [ding/envs/env/ding_env_wrapper.py](ding/envs/env/ding_env_wrapper.py)
- [ding/envs/env/tests/test_ding_env_wrapper.py](ding/envs/env/tests/test_ding_env_wrapper.py)
- [ding/envs/env_manager/base_env_manager.py](ding/envs/env_manager/base_env_manager.py)
- [ding/envs/env_manager/gym_vector_env_manager.py](ding/envs/env_manager/gym_vector_env_manager.py)
- [ding/envs/env_manager/subprocess_env_manager.py](ding/envs/env_manager/subprocess_env_manager.py)
- [ding/envs/env_manager/tests/conftest.py](ding/envs/env_manager/tests/conftest.py)
- [ding/envs/env_manager/tests/test_base_env_manager.py](ding/envs/env_manager/tests/test_base_env_manager.py)
- [ding/envs/env_manager/tests/test_env_supervisor.py](ding/envs/env_manager/tests/test_env_supervisor.py)
- [ding/envs/env_manager/tests/test_gym_vector_env_manager.py](ding/envs/env_manager/tests/test_gym_vector_env_manager.py)
- [ding/envs/env_manager/tests/test_subprocess_env_manager.py](ding/envs/env_manager/tests/test_subprocess_env_manager.py)
- [ding/envs/env_wrappers/env_wrappers.py](ding/envs/env_wrappers/env_wrappers.py)
- [ding/example/dqn_nstep_gymnasium.py](ding/example/dqn_nstep_gymnasium.py)
- [ding/framework/middleware/functional/__init__.py](ding/framework/middleware/functional/__init__.py)
- [ding/framework/middleware/functional/logger.py](ding/framework/middleware/functional/logger.py)
- [ding/framework/middleware/tests/test_logger.py](ding/framework/middleware/tests/test_logger.py)
- [ding/model/template/hpt.py](ding/model/template/hpt.py)
- [ding/model/template/tests/test_hpt.py](ding/model/template/tests/test_hpt.py)
- [ding/torch_utils/loss/tests/test_contrastive_loss.py](ding/torch_utils/loss/tests/test_contrastive_loss.py)
- [ding/torch_utils/optimizer_helper.py](ding/torch_utils/optimizer_helper.py)
- [ding/torch_utils/tests/test_optimizer.py](ding/torch_utils/tests/test_optimizer.py)
- [ding/worker/collector/tests/speed_test/fake_env.py](ding/worker/collector/tests/speed_test/fake_env.py)
- [ding/worker/collector/tests/test_marine_parallel_collector.py](ding/worker/collector/tests/test_marine_parallel_collector.py)

</details>



The Environment System in DI-engine is responsible for managing and interfacing with reinforcement learning environments. It provides a standardized way to interact with various environments, handle environment parallelization, and implement custom wrappers to modify environment behavior.

This page covers the core architecture and components of the environment system, explaining how environments are wrapped, managed, and used in reinforcement learning training pipelines. For information about configuring environments, see [Configuration System](#2.1), and for details on how environments integrate with the training pipeline, see [Pipeline System](#6).

## Architecture Overview

```mermaid
classDiagram
    direction TB
    class BaseEnv {
        <<Interface>>
        +reset()
        +step(action)
        +close()
        +seed(seed)
        +observation_space
        +action_space
        +reward_space
    }
    
    class DingEnvWrapper {
        -_env
        -_cfg
        +reset()
        +step(action)
        +close()
        +seed(seed, dynamic_seed)
        +random_action()
        +create_collector_env_cfg()
        +create_evaluator_env_cfg()
        +enable_save_replay(replay_path)
    }
    
    class BaseEnvManager {
        -_env_states
        -_env_seed
        +reset(reset_param)
        +step(actions)
        +seed(seed, dynamic_seed)
        +launch(reset_param)
        +close()
        +ready_obs
        +ready_obs_id
        +enable_save_replay(replay_path)
    }
    
    class AsyncSubprocessEnvManager {
        -_env_fn
        -_shared_memory
        -_conn
        -_pipe_parents
        -_pipe_children
        +reset(reset_param)
        +step(actions)
        +~worker_fn_robust()
        +~wait()
    }
    
    class SyncSubprocessEnvManager {
        +step(actions)
    }
    
    BaseEnvManager <|-- AsyncSubprocessEnvManager
    AsyncSubprocessEnvManager <|-- SyncSubprocessEnvManager
    
    DingEnvWrapper --> BaseEnv : implements
    
    BaseEnvManager o-- DingEnvWrapper : manages
```

The Environment System consists of three main components:

1. **Environment Interface (BaseEnv)**: The base interface that all environments must implement
2. **Environment Wrapper (DingEnvWrapper)**: A wrapper that standardizes environment interfaces
3. **Environment Managers**: Components that manage multiple environments for parallel execution

Sources: [ding/envs/env_manager/base_env_manager.py:19-91](), [ding/envs/env/ding_env_wrapper.py:17-24](), [ding/envs/env_manager/subprocess_env_manager.py:34-42]()

## Environment States

```mermaid
stateDiagram-v2
    direction LR
    [*] --> VOID: Initial state
    VOID --> INIT: Create
    INIT --> RESET: launch/reset
    RESET --> RUN: Environment ready
    RUN --> DONE: Episode limit reached
    RUN --> NEED_RESET: Episode done (auto_reset=False)
    RUN --> RESET: Episode done (auto_reset=True)
    NEED_RESET --> RESET: Manual reset
    RUN --> ERROR: Exception occurred
    ERROR --> RESET: Retry (retry_type='reset')
    ERROR --> INIT: Retry (retry_type='renew')
    DONE --> [*]
```

Environments in DI-engine are managed through a state machine that tracks the status of each environment. The possible states are:

- **VOID**: Initial state, environment resources not allocated
- **INIT**: Environment initialized but not reset
- **RESET**: Environment currently resetting
- **RUN**: Environment active and ready for interaction
- **DONE**: Environment completed all episodes
- **ERROR**: Error occurred in the environment
- **NEED_RESET**: Environment needs a manual reset

Sources: [ding/envs/env_manager/base_env_manager.py:20-27]()

## Environment Interface

### BaseEnv

`BaseEnv` is the core interface that all environments must implement. It defines methods for interaction with reinforcement learning algorithms:

```python
class BaseEnv:
    def reset(self) -> Any:
        """Reset the environment and return the initial observation"""
        pass

    def step(self, action: Any) -> BaseEnvTimestep:
        """Take an action and return (observation, reward, done, info)"""
        pass

    def close(self) -> None:
        """Close the environment and release resources"""
        pass

    def seed(self, seed: int, dynamic_seed: bool = True) -> None:
        """Set the random seed for the environment"""
        pass

    @property
    def observation_space(self) -> gym.spaces.Space:
        """Return the observation space of the environment"""
        pass

    @property
    def action_space(self) -> gym.spaces.Space:
        """Return the action space of the environment"""
        pass

    @property
    def reward_space(self) -> gym.spaces.Space:
        """Return the reward space of the environment"""
        pass
```

`BaseEnvTimestep` is a namedtuple that contains the result of a step in the environment:
- `obs`: The observation after taking the action
- `reward`: The reward received from the action
- `done`: Whether the episode is done
- `info`: Additional information provided by the environment

Sources: [ding/envs/env/ding_env_wrapper.py:17-24]()

### DingEnvWrapper

`DingEnvWrapper` is a concrete implementation of `BaseEnv` that wraps both gym and gymnasium environments to provide a consistent interface. It handles various environment-specific details and provides additional functionality:

```python
class DingEnvWrapper(BaseEnv):
    def __init__(
        self,
        env: Union[gym.Env, gymnasium.Env] = None,
        cfg: dict = None,
        seed_api: bool = True,
        caller: str = 'collector',
        is_gymnasium: bool = False
    ) -> None:
        """Initialize the DingEnvWrapper"""
        
    def reset(self) -> np.ndarray:
        """Reset the environment and return the initial observation"""
        
    def step(self, action: Union[np.int64, np.ndarray]) -> BaseEnvTimestep:
        """Take an action and return the timestep"""
        
    def random_action(self) -> np.ndarray:
        """Return a random action from the action space"""
        
    def enable_save_replay(self, replay_path: Optional[str] = None) -> None:
        """Enable saving replay videos"""
        
    def clone(self, caller: str = 'collector') -> BaseEnv:
        """Clone the environment with the same settings"""
```

Key features of `DingEnvWrapper`:
- Supports both gym and gymnasium environments
- Handles action scaling and reward clipping
- Manages environment wrappers for preprocessing observations or modifying environment behavior
- Creates separate environment configurations for collectors and evaluators
- Supports saving replay videos for visualization

Sources: [ding/envs/env/ding_env_wrapper.py:26-370]()

## Environment Managers

Environment managers in DI-engine handle multiple environments for parallel execution, which is essential for efficient data collection in reinforcement learning.

### BaseEnvManager

`BaseEnvManager` is an abstract class that defines the interface for environment managers. It handles environment creation, reset, step, seed, and close operations for multiple environments.

```python
class BaseEnvManager:
    def __init__(self, env_fn: List[Callable], cfg: EasyDict = EasyDict({})) -> None:
        """Initialize the environment manager"""
        
    def reset(self, reset_param: Optional[Dict] = None) -> None:
        """Reset the environments"""
        
    def step(self, actions: Dict[int, Any]) -> Dict[int, BaseEnvTimestep]:
        """Take actions in the environments"""
        
    def seed(self, seed: Union[Dict[int, int], List[int], int], dynamic_seed: bool = None) -> None:
        """Set seeds for the environments"""
        
    def close(self) -> None:
        """Close the environments"""
        
    @property
    def ready_obs(self) -> Dict[int, Any]:
        """Get the next ready observations"""
        
    @property
    def ready_obs_id(self) -> List[int]:
        """Get the ids of environments with ready observations"""
```

Key features of `BaseEnvManager`:
- Manages multiple environments with unique IDs
- Tracks environment states
- Handles environment resets and seeds
- Provides access to ready observations for action selection
- Supports automatic environment reset when episodes are done

Sources: [ding/envs/env_manager/base_env_manager.py:63-564]()

### AsyncSubprocessEnvManager

`AsyncSubprocessEnvManager` runs environments in separate subprocesses for true parallel execution. It communicates with environment processes through pipes and can use shared memory for efficient data transfer.

```python
class AsyncSubprocessEnvManager(BaseEnvManager):
    def __init__(self, env_fn: List[Callable], cfg: EasyDict = EasyDict({})) -> None:
        """Initialize the AsyncSubprocessEnvManager"""
        
    def reset(self, reset_param: Optional[Dict] = None) -> None:
        """Reset the environments"""
        
    def step(self, actions: Dict[int, Any]) -> Dict[int, BaseEnvTimestep]:
        """Take actions in the environments asynchronously"""
        
    @staticmethod
    def worker_fn_robust(parent, child, env_fn_wrapper, obs_buffer, method_name_list, 
                         reset_timeout=None, step_timeout=None, reset_inplace=False) -> None:
        """Worker function for each environment subprocess"""
```

Key features of `AsyncSubprocessEnvManager`:
- Runs environments in separate subprocesses for true parallelism
- Uses pipes for communication between main process and subprocesses
- Can use shared memory for efficient observation transfer
- Supports environment timeouts to handle hanging environments
- Provides robust error handling and environment recovery

Sources: [ding/envs/env_manager/subprocess_env_manager.py:34-651]()

### SyncSubprocessEnvManager

`SyncSubprocessEnvManager` is a synchronous version of the subprocess environment manager. It also runs environments in separate processes but steps through them synchronously.

```python
class SyncSubprocessEnvManager(AsyncSubprocessEnvManager):
    def step(self, actions: Dict[int, Any]) -> Dict[int, BaseEnvTimestep]:
        """Take actions in the environments synchronously"""
```

The main difference between `AsyncSubprocessEnvManager` and `SyncSubprocessEnvManager` is in the `step` method:
- `AsyncSubprocessEnvManager` allows collecting data from ready environments without waiting for all environments
- `SyncSubprocessEnvManager` steps through all environments in lockstep

Sources: [ding/envs/env_manager/subprocess_env_manager.py:677-776]()

## Environment Wrappers

DI-engine includes a variety of environment wrappers that modify environment behavior for different purposes. These wrappers can be composed to create complex preprocessing pipelines.

### Common Environment Wrappers

```mermaid
graph TD
    subgraph "Observation Wrappers"
        WarpFrame["WarpFrameWrapper<br>Resizes observations"]
        ScaledFloat["ScaledFloatFrameWrapper<br>Normalizes to [0,1]"]
        ObsTranspose["ObsTransposeWrapper<br>Rearranges dimensions"]
        ObsNorm["ObsNormWrapper<br>Normalizes observations"]
        FrameStack["FrameStackWrapper<br>Stacks recent frames"]
    end

    subgraph "Action Wrappers"
        ActionRepeat["ActionRepeatWrapper<br>Repeats actions"]
        GymHybridDict["GymHybridDictActionWrapper<br>Converts action spaces"]
    end

    subgraph "Reward Wrappers"
        ClipReward["ClipRewardWrapper<br>Clips rewards to {-1,0,1}"]
        DelayReward["DelayRewardWrapper<br>Delays reward return"]
        RewardNorm["RewardNormWrapper<br>Normalizes rewards"]
    end

    subgraph "Episode Wrappers"
        EpisodicLife["EpisodicLifeWrapper<br>Life = episode"]
        FireReset["FireResetWrapper<br>Fire on reset"]
        MaxAndSkip["MaxAndSkipWrapper<br>Frame skipping"]
        NoopReset["NoopResetWrapper<br>Random noop on reset"]
        EvalEpisodeReturn["EvalEpisodeReturnWrapper<br>Tracks episode return"]
    end

    Environment --> WarpFrame
    WarpFrame --> ScaledFloat
    ScaledFloat --> ObsTranspose
    ObsTranspose --> FrameStack
    FrameStack --> ActionRepeat
    ActionRepeat --> ClipReward
    ClipReward --> EpisodicLife
    EpisodicLife --> NoopReset
    NoopReset --> FireReset
    FireReset --> EvalEpisodeReturn
```

Common environment wrappers in DI-engine include:

1. **Observation processing wrappers**:
   - `WarpFrameWrapper`: Resizes frames to a standard size (usually 84x84)
   - `ScaledFloatFrameWrapper`: Normalizes observations to [0,1]
   - `FrameStackWrapper`: Stacks multiple frames as a single observation
   - `ObsTransposeWrapper`: Transposes observation dimensions

2. **Reward processing wrappers**:
   - `ClipRewardWrapper`: Clips rewards to {-1, 0, +1}
   - `DelayRewardWrapper`: Accumulates rewards and returns them at intervals

3. **Episode management wrappers**:
   - `MaxAndSkipWrapper`: Skips frames for faster execution
   - `NoopResetWrapper`: Executes random no-ops on reset
   - `EpisodicLifeWrapper`: Treats loss of life as end of episode
   - `FireResetWrapper`: Executes 'fire' action on reset
   - `EvalEpisodeReturnWrapper`: Evaluates the episode return

4. **Compatibility wrappers**:
   - `GymToGymnasiumWrapper`: Adapts Gym environments to Gymnasium interface

Sources: [ding/envs/env_wrappers/env_wrappers.py:44-423](), [ding/envs/env/default_wrapper.py:7-47]()

### Default Wrapper Configurations

DI-engine provides default wrapper configurations for common environment types:

1. **Atari environments**:
   - NoopReset → MaxAndSkip → EpisodicLife → FireReset → WarpFrame → ScaledFloat → ClipReward → FrameStack

2. **Mujoco environments**:
   - EvalEpisodeReturn

3. **Gymnasium environments**:
   - GymToGymnasium

These default configurations can be accessed through the `get_default_wrappers` function:

```python
wrappers = get_default_wrappers(env_wrapper_name='atari_default', env_id='PongNoFrameskip-v4', caller='collector')
```

Sources: [ding/envs/env/default_wrapper.py:8-43]()

## Usage Examples

### Creating and Using Environments

```python
# Create a basic environment
env = DingEnvWrapper(gym.make('CartPole-v0'))

# Create an environment with custom wrappers
env_cfg = {
    'env_id': 'PongNoFrameskip-v4',
    'env_wrapper': 'atari_default',
}
env = DingEnvWrapper(cfg=env_cfg)

# Basic interaction with an environment
obs = env.reset()
while True:
    action = env.random_action()  # Replace with your policy's action
    timestep = env.step(action)
    obs, reward, done, info = timestep
    if done:
        break
env.close()
```

### Using Environment Managers for Parallel Execution

```python
# Create environment functions
env_fn = [lambda: DingEnvWrapper(gym.make('CartPole-v0')) for _ in range(4)]

# Create an environment manager
env_manager = AsyncSubprocessEnvManager(
    env_fn=env_fn,
    cfg={'episode_num': 10, 'auto_reset': True}
)

# Launch the environment manager
env_manager.launch()

# Interact with environments
while not env_manager.done:
    # Get observations from ready environments
    obs_dict = env_manager.ready_obs
    
    # Generate actions for ready environments (replace with your policy's actions)
    action_dict = {env_id: env_manager.random_action() for env_id in obs_dict.keys()}
    
    # Step the environments with actions
    timesteps = env_manager.step(action_dict)
    
    # Process the results
    for env_id, timestep in timesteps.items():
        obs, reward, done, info = timestep
        # Process the data...

# Close the environment manager
env_manager.close()
```

Sources: [ding/bonus/ppof.py:239-266](), [ding/example/dqn_nstep_gymnasium.py:21-29]()

## Integration with Training Pipeline

The Environment System integrates with the Training Pipeline through environment managers and specialized middleware components. The typical workflow is:

1. Create an environment wrapper (`DingEnvWrapper`) for the target environment
2. Create environment manager(s) for collector and evaluator
3. Use middleware components like `StepCollector` and `interaction_evaluator` to interact with the environments
4. Process the collected data through the policy and update the model

```mermaid
sequenceDiagram
    participant Policy
    participant EnvManager
    participant Middleware
    participant Buffer
    
    Note over EnvManager: Initialize environments
    EnvManager->>EnvManager: launch()
    
    loop Training Loop
        Middleware->>EnvManager: Get ready_obs
        EnvManager-->>Middleware: Observations
        Middleware->>Policy: Forward observations
        Policy-->>Middleware: Actions
        Middleware->>EnvManager: step(actions)
        EnvManager-->>Middleware: Timesteps (obs, reward, done, info)
        Middleware->>Buffer: Push experience
        
        alt Evaluation
            Middleware->>EnvManager: reset()
            EnvManager-->>Middleware: Initial observations
        end
    end
    
    EnvManager->>EnvManager: close()
```

Sources: [ding/bonus/ppof.py:240-266](), [ding/framework/middleware/functional/__init__.py:3-15]()

## Best Practices

1. **Environment Selection**: Choose the appropriate environment for your task, ensuring it has the right observation and action spaces.

2. **Environment Wrappers**: Use environment wrappers to preprocess observations, modify rewards, or change episode termination conditions. Combine multiple wrappers to create a custom preprocessing pipeline.

3. **Environment Managers**: Use `AsyncSubprocessEnvManager` for efficient data collection with true parallelism. Use `SyncSubprocessEnvManager` when synchronization between environments is important.

4. **Reproducibility**: Set seeds for environments to ensure reproducible results using the `seed` method.

5. **Resource Management**: Always close environments and environment managers when they are no longer needed to free up resources.

6. **Visualization**: Use `enable_save_replay` to save videos of environment interactions for visualization and debugging.

## Advanced Features

### Shared Memory for Efficient Observation Transfer

The subprocess environment managers support using shared memory for efficient observation transfer between processes, which can significantly improve performance for environments with large observations (like images).

```python
env_manager = AsyncSubprocessEnvManager(
    env_fn=env_fn,
    cfg={'shared_memory': True, 'copy_on_get': True}
)
```

Sources: [ding/envs/env_manager/subprocess_env_manager.py:106-122]()

### Error Handling and Recovery

The environment managers include robust error handling and recovery mechanisms, including:
- Timeout handling for environment steps and resets
- Error recovery through environment reset or recreation
- Detection of abnormal timesteps

```python
env_manager = AsyncSubprocessEnvManager(
    env_fn=env_fn,
    cfg={
        'max_retry': 3,           # Maximum retry attempts
        'retry_type': 'reset',    # 'reset' or 'renew'
        'step_timeout': 10,       # Timeout for step operations (seconds)
        'reset_timeout': 10,      # Timeout for reset operations (seconds)
    }
)
```

Sources: [ding/envs/env_manager/subprocess_env_manager.py:403-444](), [ding/envs/env_manager/base_env_manager.py:30-62]()

---

