<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/agents · page 5 Environment Wrappers · fetched 2026-11-13 -->

# Environment Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/environments/batched_py_environment.py](tf_agents/environments/batched_py_environment.py)
- [tf_agents/environments/batched_py_environment_test.py](tf_agents/environments/batched_py_environment_test.py)
- [tf_agents/environments/gym_wrapper.py](tf_agents/environments/gym_wrapper.py)
- [tf_agents/environments/gym_wrapper_test.py](tf_agents/environments/gym_wrapper_test.py)
- [tf_agents/environments/parallel_py_environment.py](tf_agents/environments/parallel_py_environment.py)
- [tf_agents/environments/parallel_py_environment_test.py](tf_agents/environments/parallel_py_environment_test.py)
- [tf_agents/environments/py_environment.py](tf_agents/environments/py_environment.py)
- [tf_agents/environments/py_environment_test.py](tf_agents/environments/py_environment_test.py)
- [tf_agents/environments/random_py_environment.py](tf_agents/environments/random_py_environment.py)
- [tf_agents/environments/test_envs.py](tf_agents/environments/test_envs.py)
- [tf_agents/environments/test_envs_test.py](tf_agents/environments/test_envs_test.py)
- [tf_agents/environments/tf_py_environment.py](tf_agents/environments/tf_py_environment.py)
- [tf_agents/environments/tf_py_environment_test.py](tf_agents/environments/tf_py_environment_test.py)
- [tf_agents/environments/wrappers.py](tf_agents/environments/wrappers.py)
- [tf_agents/environments/wrappers_test.py](tf_agents/environments/wrappers_test.py)
- [tf_agents/examples/cql_sac/kumar20/dataset/dataset_generator.py](tf_agents/examples/cql_sac/kumar20/dataset/dataset_generator.py)
- [tf_agents/examples/cql_sac/kumar20/dataset/dataset_utils.py](tf_agents/examples/cql_sac/kumar20/dataset/dataset_utils.py)
- [tf_agents/examples/cql_sac/kumar20/dataset/file_utils.py](tf_agents/examples/cql_sac/kumar20/dataset/file_utils.py)

</details>



Environment wrappers in TF-Agents provide a powerful mechanism to modify the behavior of reinforcement learning environments while maintaining a consistent interface. These wrappers follow a decorator pattern, allowing you to incrementally add, modify, or filter functionality of environments in a composable way. This document describes the environment wrapper architecture and the various wrappers available in TF-Agents.

For information about Python environments directly, see [PyEnvironment](#2.2), and for TensorFlow environments, see [TFEnvironment](#2.2).

## Wrapper Architecture

At the foundation of TF-Agents' wrapper system is the `PyEnvironmentBaseWrapper` class. This base class implements the `PyEnvironment` interface and forwards calls to the wrapped environment.

```mermaid
classDiagram
    class PyEnvironment {
        +observation_spec()
        +action_spec()
        +time_step_spec()
        +reset()
        +step(action)
        +close()
        #_reset()
        #_step(action)
    }
    
    class PyEnvironmentBaseWrapper {
        -_env: PyEnvironment
        +__getattr__(name)
        +_reset()
        +_step(action)
        +wrapped_env()
    }
    
    PyEnvironment <|-- PyEnvironmentBaseWrapper
    PyEnvironmentBaseWrapper --> PyEnvironment : wraps
    
    class TimeLimit {
        -_duration: int
        -_num_steps: int
        +_reset()
        +_step(action)
    }
    
    class ActionRepeat {
        -_times: int
        +_step(action)
    }
    
    class FlattenObservationsWrapper {
        -_observations_allowlist: List[str]
        -_flattened_observation_spec: ArraySpec
        +observation_spec()
        +_reset()
        +_step(action)
    }
    
    PyEnvironmentBaseWrapper <|-- TimeLimit
    PyEnvironmentBaseWrapper <|-- ActionRepeat
    PyEnvironmentBaseWrapper <|-- FlattenObservationsWrapper
```

Sources: [tf_agents/environments/wrappers.py:45-96](tf_agents/environments/wrappers.py:45-96), [tf_agents/environments/py_environment.py:38-363](tf_agents/environments/py_environment.py:38-363)

The key method in `PyEnvironmentBaseWrapper` is `__getattr__`, which forwards all undefined attribute access to the wrapped environment:

```python
def __getattr__(self, name: Text):
  """Forward all other calls to the base environment."""
  return getattr(self._env, name)
```

## Time and Episode Management Wrappers

### TimeLimit

The `TimeLimit` wrapper ends episodes after a specified number of steps, regardless of whether the environment would naturally terminate.

```mermaid
sequenceDiagram
    participant Agent
    participant TimeLimit as "TimeLimit Wrapper"
    participant Env as "Wrapped Environment"
    
    Agent->>TimeLimit: step(action)
    TimeLimit->>Env: step(action)
    Env->>TimeLimit: time_step
    
    alt _num_steps >= _duration
        TimeLimit->>TimeLimit: time_step._replace(step_type=LAST)
    end
    
    TimeLimit->>Agent: time_step
```

Sources: [tf_agents/environments/wrappers.py:98-134](tf_agents/environments/wrappers.py:98-134)

### FixedLength

The `FixedLength` wrapper ensures all episodes have the same length by truncating long episodes and padding short episodes (by repeating the last step with a discount of 0).

Sources: [tf_agents/environments/wrappers.py:136-188](tf_agents/environments/wrappers.py:136-188)

## Action Manipulation Wrappers

### ActionRepeat

The `ActionRepeat` wrapper repeats the same action multiple times and accumulates the rewards. This can reduce the effective number of decisions an agent needs to make.

```python
def _step(self, action):
  total_reward = 0

  for _ in range(self._times):
    time_step = self._env.step(action)
    total_reward += time_step.reward
    if time_step.is_first() or time_step.is_last():
      break

  return ts.TimeStep(
      time_step.step_type,
      total_reward,
      time_step.discount,
      time_step.observation,
  )
```

Sources: [tf_agents/environments/wrappers.py:249-295](tf_agents/environments/wrappers.py:249-295)

### FlattenActionWrapper

The `FlattenActionWrapper` converts nested or multi-dimensional actions into a flat array, which is useful for algorithms that expect a simple action structure.

Sources: [tf_agents/environments/wrappers.py:298-387](tf_agents/environments/wrappers.py:298-387)

### ActionDiscretizeWrapper

The `ActionDiscretizeWrapper` converts continuous actions into discrete actions by dividing the continuous space into a specified number of discrete values.

```mermaid
flowchart TD
    A["Agent selects discrete action
    (e.g., 2 from range [0,4])"] --> B["ActionDiscretizeWrapper maps
    to continuous value 
    (e.g., 0.0 from range [-1.0, 1.0])"]
    B --> C["Wrapped environment 
    receives continuous action"]
    
    subgraph "Discretization Example"
        D["Discrete: 0"] --> E["Continuous: -1.0"]
        F["Discrete: 1"] --> G["Continuous: -0.5"]
        H["Discrete: 2"] --> I["Continuous: 0.0"]
        J["Discrete: 3"] --> K["Continuous: 0.5"]
        L["Discrete: 4"] --> M["Continuous: 1.0"]
    end
```

Sources: [tf_agents/environments/wrappers.py:508-644](tf_agents/environments/wrappers.py:508-644)

### ActionClipWrapper

The `ActionClipWrapper` ensures actions stay within the bounds defined by the action spec, clipping any out-of-range values.

Sources: [tf_agents/environments/wrappers.py:647-672](tf_agents/environments/wrappers.py:647-672)

### ActionOffsetWrapper

The `ActionOffsetWrapper` shifts actions to be zero-based by subtracting the minimum value from the action, which is particularly useful for DQN agents that don't support negative-valued actions.

Sources: [tf_agents/environments/wrappers.py:677-711](tf_agents/environments/wrappers.py:677-711)

### OneHotActionWrapper

The `OneHotActionWrapper` converts discrete integer actions to one-hot format, which can be useful for certain neural network architectures.

Sources: [tf_agents/environments/wrappers.py:1124-1162](tf_agents/environments/wrappers.py:1124-1162)

## Observation Manipulation Wrappers

### ObservationFilterWrapper

The `ObservationFilterWrapper` selects only specific elements from the observation array based on provided indices.

Sources: [tf_agents/environments/wrappers.py:390-449](tf_agents/environments/wrappers.py:390-449)

### FlattenObservationsWrapper

The `FlattenObservationsWrapper` converts nested or multi-dimensional observations into a flat array.

```mermaid
flowchart TD
    A["Original Observation:
    {
      'position': [1,2,3,4],
      'target': [5,6,7,8,9]
    }"] --> B["FlattenObservationsWrapper"]
    B --> C["Flattened Observation:
    [1,2,3,4,5,6,7,8,9]"]
    
    subgraph "Observation Spec Transformation"
        D["Original Spec:
        {
          'position': ArraySpec(shape=(4,)),
          'target': ArraySpec(shape=(5,))
        }"] --> E["Flattened Spec:
        ArraySpec(shape=(9,))"]
    end
```

Sources: [tf_agents/environments/wrappers.py:714-938](tf_agents/environments/wrappers.py:714-938)

### HistoryWrapper

The `HistoryWrapper` maintains a history of observations and optionally actions, appending them to the current observation. This is useful for environments where the agent benefits from temporal context.

```python
def _add_history(self, time_step, action):
  self._observation_history.append(time_step.observation)
  self._action_history.append(action)

  if self._include_actions:
    observation = {
        'observation': nest_utils.stack_nested_arrays(self._observation_history),
        'action': nest_utils.stack_nested_arrays(self._action_history),
    }
  else:
    observation = nest_utils.stack_nested_arrays(self._observation_history)
  return time_step._replace(observation=observation)
```

Sources: [tf_agents/environments/wrappers.py:1020-1121](tf_agents/environments/wrappers.py:1020-1121)

## Utility Wrappers

### RunStats

The `RunStats` wrapper tracks statistics about environment interaction, such as episode count, step count, and reset count.

```python
@property
def episodes(self) -> int:
  return self._episodes

@property
def episode_steps(self) -> int:
  return self._episode_steps

@property
def total_steps(self) -> int:
  return self._total_steps

@property
def resets(self) -> int:
  return self._resets
```

Sources: [tf_agents/environments/wrappers.py:452-506](tf_agents/environments/wrappers.py:452-506)

### PerformanceProfiler

The `PerformanceProfiler` wrapper uses Python's `cProfile` module to profile the performance of the environment, allowing you to identify bottlenecks in environment execution.

Sources: [tf_agents/environments/wrappers.py:190-247](tf_agents/environments/wrappers.py:190-247)

### GoalReplayEnvWrapper

The `GoalReplayEnvWrapper` is an abstract base class for implementing Hindsight Experience Replay (HER). It requires subclassing to implement environment-specific goal manipulation.

Sources: [tf_agents/environments/wrappers.py:941-1017](tf_agents/environments/wrappers.py:941-1017)

## Gym Integration

### GymWrapper

The `GymWrapper` adapts OpenAI Gym environments to the TF-Agents `PyEnvironment` interface, converting between the two APIs.

```mermaid
flowchart TD
    A["OpenAI Gym Environment"] --> B["GymWrapper"]
    B --> C["TF-Agents Compatible Environment"]
    
    subgraph "API Translation"
        D["Gym Action Space"] --> E["TF-Agents Action Spec"]
        F["Gym Observation Space"] --> G["TF-Agents Observation Spec"]
        H["Gym step(action) → observation, reward, done, info"] --> I["TF-Agents TimeStep"]
        J["Gym reset() → observation"] --> K["TF-Agents restart TimeStep"]
    end
    
    L["Agent"] --> M["step(action)"]
    M --> B
    B --> N["TimeStep"]
    N --> L
```

Sources: [tf_agents/environments/gym_wrapper.py:153-293](tf_agents/environments/gym_wrapper.py:153-293)

The `GymWrapper` handles:
- Converting gym spaces to TF-Agents specs using `spec_from_gym_space`
- Translating gym step method to TF-Agents time steps
- Managing auto-reset behavior
- Preserving additional gym environment methods like `render` and `seed`

## Batching and Parallelization

### BatchedPyEnvironment

The `BatchedPyEnvironment` combines multiple environments into a single batched environment, which is useful for vectorized operations.

```mermaid
flowchart TD
    A["Environment 1"] --> B["BatchedPyEnvironment"]
    C["Environment 2"] --> B
    D["Environment 3"] --> B
    
    B --> E["Agent"]
    E --> F["Batched Action"]
    F --> B
    
    subgraph "Batched Operations"
        G["Unbatch actions"] --> H["Apply to each environment"]
        H --> I["Stack results"]
    end
```

Sources: [tf_agents/environments/batched_py_environment.py:40-215](tf_agents/environments/batched_py_environment.py:40-215)

### ParallelPyEnvironment

The `ParallelPyEnvironment` runs multiple environments in parallel processes, offering better performance for computationally intensive environments.

```mermaid
flowchart TD
    A["Environment Constructor 1"] --> B["ParallelPyEnvironment"]
    C["Environment Constructor 2"] --> B
    D["Environment Constructor 3"] --> B
    
    B --> E["ProcessPyEnvironment 1"]
    B --> F["ProcessPyEnvironment 2"]
    B --> G["ProcessPyEnvironment 3"]
    
    E --> H["Process 1"]
    F --> I["Process 2"]
    G --> J["Process 3"]
    
    H --> K["IPC Communication"]
    I --> K
    J --> K
    
    K --> B
    B --> L["Agent"]
```

Sources: [tf_agents/environments/parallel_py_environment.py:47-196](tf_agents/environments/parallel_py_environment.py:47-196), [tf_agents/environments/parallel_py_environment.py:230-503](tf_agents/environments/parallel_py_environment.py:230-503)

## TF-Agents Environment Path

This diagram shows the typical path from a raw environment to a TensorFlow-compatible environment:

```mermaid
flowchart LR
    A["Raw Environment
    (e.g., Gym)"] --> B["GymWrapper"]
    B --> C["Environment Wrappers
    (e.g., TimeLimit, ActionRepeat)"]
    C --> D["BatchedPyEnvironment or
    ParallelPyEnvironment"]
    D --> E["TFPyEnvironment"]
    E --> F["TF-Agents Agent"]
```

Sources: [tf_agents/environments/gym_wrapper.py:153-293](tf_agents/environments/gym_wrapper.py:153-293), [tf_agents/environments/wrappers.py:45-96](tf_agents/environments/wrappers.py:45-96), [tf_agents/environments/tf_py_environment.py:68-388](tf_agents/environments/tf_py_environment.py:68-388)

## Wrapper Selection Guide

| When You Need To... | Use This Wrapper | Key Method to Override |
|---------------------|------------------|------------------------|
| Limit episode length | `TimeLimit` | `_step` |
| Make all episodes the same length | `FixedLength` | `_step` |
| Repeat actions multiple times | `ActionRepeat` | `_step` |
| Flatten nested actions | `FlattenActionWrapper` | `action_spec`, `_step` |
| Convert continuous to discrete actions | `ActionDiscretizeWrapper` | `action_spec`, `_step` |
| Ensure actions are within bounds | `ActionClipWrapper` | `_step` |
| Offset actions to be non-negative | `ActionOffsetWrapper` | `action_spec`, `_step` |
| Convert to one-hot actions | `OneHotActionWrapper` | `action_spec`, `_step` |
| Filter observation features | `ObservationFilterWrapper` | `observation_spec`, `_step`, `_reset` |
| Flatten nested observations | `FlattenObservationsWrapper` | `observation_spec`, `_step`, `_reset` |
| Add history to observations | `HistoryWrapper` | `observation_spec`, `_step`, `_reset` |
| Track environment statistics | `RunStats` | `_step`, `_reset` |
| Profile environment performance | `PerformanceProfiler` | `_step`, `_reset` |
| Implement Hindsight Experience Replay | `GoalReplayEnvWrapper` | `get_trajectory_with_goal`, `get_goal_from_trajectory` |
| Use OpenAI Gym environments | `GymWrapper` | N/A (not a wrapper) |
| Batch multiple environments | `BatchedPyEnvironment` | N/A (not a wrapper) |
| Run environments in parallel | `ParallelPyEnvironment` | N/A (not a wrapper) |

## Best Practices

1. **Wrapper Order Matters**: The order in which wrappers are applied impacts behavior. For example, applying a `TimeLimit` wrapper after a `HistoryWrapper` will limit the number of steps including the history.

2. **Choose Wrapper Combinations Carefully**: Different combinations of wrappers can interact in complex ways. Test your environment stack to ensure it behaves as expected.

3. **Custom Wrappers**: Create custom wrappers by inheriting from `PyEnvironmentBaseWrapper` and overriding the `_step` and/or `_reset` methods. Ensure you maintain the time step structure.

4. **Debugging**: Use the `RunStats` wrapper to track environment metrics during development and debugging.

5. **Performance Optimization**: 
   - Use `BatchedPyEnvironment` when running on a single machine with multiple environments
   - Use `ParallelPyEnvironment` when environments are computationally intensive
   - Consider using `ActionRepeat` to reduce the effective number of decisions the agent needs to make

By effectively using environment wrappers, you can tailor environments to your specific reinforcement learning needs, potentially improving learning efficiency and algorithm performance.

---

