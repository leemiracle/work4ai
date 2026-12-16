<!-- source: DeepWiki mcp.deepwiki.com · repo openai/gym · page 6 API Reference · fetched 2026-11-13 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym/__init__.py](gym/__init__.py)
- [gym/core.py](gym/core.py)
- [gym/envs/__init__.py](gym/envs/__init__.py)
- [gym/envs/registration.py](gym/envs/registration.py)
- [gym/envs/toy_text/utils.py](gym/envs/toy_text/utils.py)
- [gym/spaces/__init__.py](gym/spaces/__init__.py)
- [gym/spaces/box.py](gym/spaces/box.py)
- [gym/spaces/dict.py](gym/spaces/dict.py)
- [gym/spaces/discrete.py](gym/spaces/discrete.py)
- [gym/spaces/graph.py](gym/spaces/graph.py)
- [gym/spaces/multi_binary.py](gym/spaces/multi_binary.py)
- [gym/spaces/multi_discrete.py](gym/spaces/multi_discrete.py)
- [gym/spaces/space.py](gym/spaces/space.py)
- [gym/spaces/tuple.py](gym/spaces/tuple.py)
- [gym/spaces/utils.py](gym/spaces/utils.py)
- [gym/utils/seeding.py](gym/utils/seeding.py)
- [tests/spaces/test_spaces.py](tests/spaces/test_spaces.py)
- [tests/spaces/test_utils.py](tests/spaces/test_utils.py)
- [tests/test_core.py](tests/test_core.py)

</details>



This document provides a comprehensive technical reference for the OpenAI Gym library API. It covers the core classes, interfaces, and functions that are essential for developing with Gym. For information about creating custom environments, see [Creating Custom Environments](#5.1), and for basic usage examples, see [Quickstart Guide](#1.2).

## Core API Classes

Gym's architecture is built around a few key classes that define the reinforcement learning interface. The following diagram shows the inheritance hierarchy of these classes:

```mermaid
classDiagram
    class Space {
        +shape: Optional[Tuple[int, ...]]
        +dtype: np.dtype
        +sample(mask: Optional[Any]): T_cov
        +contains(x): bool
        +seed(seed: Optional[int]): list
        +is_np_flattenable: bool
    }

    class Env {
        +observation_space: Space
        +action_space: Space
        +reward_range: Tuple
        +metadata: Dict
        +render_mode: Optional[str]
        +step(action: ActType) → Tuple[ObsType, float, bool, bool, dict]
        +reset(seed: Optional[int], options: Optional[dict]) → Tuple[ObsType, dict]
        +render() → Optional[Union[RenderFrame, List[RenderFrame]]]
        +close()
        +unwrapped: Env
    }

    class Wrapper {
        +env: Env
        +step(action: ActType) → Tuple[ObsType, float, bool, bool, dict]
        +reset(seed: Optional[int], options: Optional[dict]) → Tuple[ObsType, dict]
        +render() → Optional[Union[RenderFrame, List[RenderFrame]]]
        +close()
        +unwrapped: Env
    }

    class ObservationWrapper {
        +observation(observation): ObsType
    }

    class ActionWrapper {
        +action(action): ActType
    }

    class RewardWrapper {
        +reward(reward): float
    }

    Env <|-- Wrapper
    Wrapper <|-- ObservationWrapper
    Wrapper <|-- ActionWrapper
    Wrapper <|-- RewardWrapper
```

Sources: [gym/core.py:35-469](https://github.com/openai/gym/blob/main/gym/core.py)

### Env Class

The `Env` class is the core interface of the library. It defines the standard API that all environments must implement.

```python
class Env(Generic[ObsType, ActType]):
    """The main OpenAI Gym class."""
    
    # Key methods that must be implemented by subclasses
    def step(self, action: ActType) -> Tuple[ObsType, float, bool, bool, dict]:
        """Run one timestep of the environment's dynamics."""
        
    def reset(self, *, seed: Optional[int] = None, options: Optional[dict] = None) -> Tuple[ObsType, dict]:
        """Reset the environment to an initial state."""
        
    def render(self) -> Optional[Union[RenderFrame, List[RenderFrame]]]:
        """Render the environment."""
        
    def close(self):
        """Clean up the environment."""
```

**Key Properties:**
- `action_space`: Defines the format and range of valid actions
- `observation_space`: Defines the format and range of observations
- `reward_range`: A tuple of `(min_reward, max_reward)`
- `metadata`: Contains information about the environment like render modes
- `spec`: Environment specification from registration
- `np_random`: Random number generator for the environment

**About `step()` method:**
The `step()` method takes an action and returns a tuple of five elements:
- `observation`: The new state observation
- `reward`: Scalar reward value
- `terminated`: Whether the episode is terminated (terminal state reached)
- `truncated`: Whether the episode is truncated (time limit or other constraint)
- `info`: Additional information useful for debugging or analysis

**About `reset()` method:**
The `reset()` method initializes a new episode and returns:
- `observation`: The initial state observation
- `info`: Additional information for the initial state

Sources: [gym/core.py:35-210](https://github.com/openai/gym/blob/main/gym/core.py)

### Wrapper Classes

Wrappers allow for modifying environment behavior through composition rather than inheritance.

```python
class Wrapper(Env[ObsType, ActType]):
    """Base wrapper class for modifying environment behavior."""
    
    def __init__(self, env: Env):
        """Initialize with an environment to wrap."""
        self.env = env
```

**Specialized Wrappers:**

1. **ObservationWrapper**: Modifies observations
   ```python
   def observation(self, observation):
       """Transform the observation returned by the environment."""
       raise NotImplementedError
   ```

2. **ActionWrapper**: Modifies actions before they are passed to the environment
   ```python
   def action(self, action):
       """Transform the action before it is passed to the environment."""
       raise NotImplementedError
   ```

3. **RewardWrapper**: Modifies rewards
   ```python
   def reward(self, reward):
       """Transform the reward returned by the environment."""
       raise NotImplementedError
   ```

Sources: [gym/core.py:213-469](https://github.com/openai/gym/blob/main/gym/core.py)

## Spaces

Spaces define the format of valid observations and actions in Gym. All space types inherit from the abstract `Space` class.

```mermaid
classDiagram
    class Space {
        +shape: Optional[Tuple[int, ...]]
        +dtype: np.dtype
        +sample(mask: Optional[Any]): T_cov
        +contains(x): bool
        +seed(seed: Optional[int]): list
        +is_np_flattenable: bool
    }
    
    class Box {
        +low: np.ndarray
        +high: np.ndarray
        +shape: Tuple[int, ...]
        +is_bounded(manner): bool
    }
    
    class Discrete {
        +n: int
        +start: int
    }
    
    class MultiDiscrete {
        +nvec: np.ndarray
    }
    
    class MultiBinary {
        +n: Union[int, Tuple]
    }
    
    class Dict {
        +spaces: Dict[str, Space]
    }
    
    class Tuple {
        +spaces: List[Space]
    }
    
    class Graph {
        +node_space: Space
        +edge_space: Space
    }
    
    class Text {
        +min_length: int
        +max_length: int
        +character_set: str
    }
    
    Space <|-- Box
    Space <|-- Discrete
    Space <|-- MultiDiscrete
    Space <|-- MultiBinary
    Space <|-- Dict
    Space <|-- Tuple
    Space <|-- Graph
    Space <|-- Text
```

Sources: [gym/spaces/space.py:24-150](https://github.com/openai/gym/blob/main/gym/spaces/space.py), [gym/spaces/__init__.py:1-39](https://github.com/openai/gym/blob/main/gym/spaces/__init__.py)

### Space Base Class

The abstract base class for all spaces:

```python
class Space(Generic[T_cov]):
    """Superclass that is used to define observation and action spaces."""
    
    def sample(self, mask: Optional[Any] = None) -> T_cov:
        """Randomly sample a value from this space."""
        raise NotImplementedError
        
    def contains(self, x) -> bool:
        """Return boolean specifying if x is a valid member of this space."""
        raise NotImplementedError
        
    def seed(self, seed: Optional[int] = None) -> list:
        """Seed the PRNG of this space."""
        self._np_random, seed = seeding.np_random(seed)
        return [seed]
```

Sources: [gym/spaces/space.py:24-150](https://github.com/openai/gym/blob/main/gym/spaces/space.py)

### Box

Represents a continuous space with specified lower and upper bounds:

```python
class Box(Space[np.ndarray]):
    """A (possibly unbounded) box in R^n."""
    
    def __init__(
        self,
        low: Union[SupportsFloat, np.ndarray],
        high: Union[SupportsFloat, np.ndarray],
        shape: Optional[Sequence[int]] = None,
        dtype: Type = np.float32,
        seed: Optional[Union[int, np.random.Generator]] = None,
    ):
        """Initialize a Box space."""
```

Examples:
- `Box(low=-1.0, high=1.0, shape=(3,))` - 3D space with same bounds for each dimension
- `Box(low=np.array([-1.0, 0.0]), high=np.array([1.0, 2.0]))` - 2D space with different bounds for each dimension

Sources: [gym/spaces/box.py:33-338](https://github.com/openai/gym/blob/main/gym/spaces/box.py)

### Discrete

Represents a discrete space with a finite number of possible values:

```python
class Discrete(Space[int]):
    """A discrete space with values {start, start+1, ..., start+n-1}."""
    
    def __init__(
        self,
        n: int,
        seed: Optional[Union[int, np.random.Generator]] = None,
        start: int = 0,
    ):
        """Initialize a Discrete space."""
```

Examples:
- `Discrete(3)` - Space with values {0, 1, 2}
- `Discrete(5, start=1)` - Space with values {1, 2, 3, 4, 5}

Sources: [gym/spaces/discrete.py:9-126](https://github.com/openai/gym/blob/main/gym/spaces/discrete.py)

### MultiDiscrete

Represents a multi-dimensional discrete space:

```python
class MultiDiscrete(Space[np.ndarray]):
    """A multi-dimensional discrete space."""
    
    def __init__(
        self,
        nvec: Union[np.ndarray, list],
        dtype=np.int64,
        seed: Optional[Union[int, np.random.Generator]] = None,
    ):
        """Initialize a MultiDiscrete space."""
```

Example:
- `MultiDiscrete([3, 2, 2])` - 3D space where the first dimension has 3 possible values and the other two have 2 possible values

Sources: [gym/spaces/multi_discrete.py:11-175](https://github.com/openai/gym/blob/main/gym/spaces/multi_discrete.py)

### MultiBinary

Represents a space of binary arrays:

```python
class MultiBinary(Space[np.ndarray]):
    """An n-shape binary space."""
    
    def __init__(
        self,
        n: Union[np.ndarray, Sequence[int], int],
        seed: Optional[Union[int, np.random.Generator]] = None,
    ):
        """Initialize a MultiBinary space."""
```

Examples:
- `MultiBinary(5)` - Space of 1D binary arrays of length 5
- `MultiBinary([2, 3])` - Space of 2×3 binary arrays

Sources: [gym/spaces/multi_binary.py:9-119](https://github.com/openai/gym/blob/main/gym/spaces/multi_binary.py)

### Dict

Represents a dictionary of spaces:

```python
class Dict(Space[TypingDict[str, Space]], Mapping):
    """A dictionary of spaces."""
    
    def __init__(
        self,
        spaces: Optional[Union[TypingDict[str, Space], TypingSequence[Tuple[str, Space]]]] = None,
        seed: Optional[Union[dict, int, np.random.Generator]] = None,
        **spaces_kwargs: Space,
    ):
        """Initialize a Dict space."""
```

Example:
```python
Dict({
    "position": Box(-1, 1, shape=(2,)),
    "velocity": Box(-2, 2, shape=(2,)),
    "is_valid": MultiBinary(1)
})
```

Sources: [gym/spaces/dict.py:15-245](https://github.com/openai/gym/blob/main/gym/spaces/dict.py)

### Tuple

Represents a tuple of spaces:

```python
class Tuple(Space[tuple], CollectionSequence):
    """A tuple of spaces."""
    
    def __init__(
        self,
        spaces: Iterable[Space],
        seed: Optional[Union[int, TypingSequence[int], np.random.Generator]] = None,
    ):
        """Initialize a Tuple space."""
```

Example:
```python
Tuple((Discrete(3), Box(-1, 1, shape=(2,))))
```

Sources: [gym/spaces/tuple.py:13-162](https://github.com/openai/gym/blob/main/gym/spaces/tuple.py)

### Graph

Represents a graph structure with nodes and edges:

```python
class Graph(Space):
    """A space representing graph information."""
    
    def __init__(
        self,
        node_space: Union[Box, Discrete],
        edge_space: Union[None, Box, Discrete],
        seed: Optional[Union[int, np.random.Generator]] = None,
    ):
        """Initialize a Graph space."""
```

Example:
```python
Graph(
    node_space=Box(low=0, high=1, shape=(3,)),
    edge_space=Discrete(5)
)
```

Sources: [gym/spaces/graph.py:26-238](https://github.com/openai/gym/blob/main/gym/spaces/graph.py)

### Text

Represents a space of text strings:

```python
class Text(Space):
    """A space of text strings."""
```

Sources: [gym/spaces/__init__.py:18](https://github.com/openai/gym/blob/main/gym/spaces/__init__.py)

### Space Utilities

Gym provides utility functions for working with spaces:

```python
def flatdim(space: Space) -> int:
    """Return the number of dimensions a flattened equivalent of this space would have."""
    
def flatten(space: Space[T], x: T) -> FlatType:
    """Flatten a data point from a space."""
    
def unflatten(space: Space[T], x: FlatType) -> T:
    """Unflatten a data point from a space."""
    
def flatten_space(space: Space) -> Union[Dict, Sequence, Tuple, Graph]:
    """Flatten a space into a space that is as flat as possible."""
```

Sources: [gym/spaces/utils.py:29-450](https://github.com/openai/gym/blob/main/gym/spaces/utils.py)

## Environment Registration and Creation

Gym provides a registry system that allows environments to be registered and created using string identifiers.

```mermaid
flowchart TD
    subgraph "Environment Registration"
        A["register()"] -->|"Creates"| B["EnvSpec"]
        B -->|"Stored in"| C["registry"]
    end
    
    subgraph "Environment Creation"
        D["make()"] -->|"Looks up"| C
        C -->|"Returns"| E["EnvSpec"]
        E -->|"Creates"| F["Environment"]
        F -->|"Applies wrappers"| G["Wrapped Environment"]
    end
    
    subgraph "Applied Wrappers"
        W1["TimeLimit"]
        W2["OrderEnforcing"]
        W3["PassiveEnvChecker"]
        W4["AutoReset"]
        W5["HumanRendering"]
    end
    
    F --> W1 --> W2 --> W3 --> W4 --> W5 --> G
```

Sources: [gym/envs/registration.py:51-703](https://github.com/openai/gym/blob/main/gym/envs/registration.py)

### EnvSpec

```python
@dataclass
class EnvSpec:
    """A specification for creating environments with gym.make."""
    id: str
    entry_point: Union[Callable, str]
    reward_threshold: Optional[float] = field(default=None)
    nondeterministic: bool = field(default=False)
    max_episode_steps: Optional[int] = field(default=None)
    order_enforce: bool = field(default=True)
    autoreset: bool = field(default=False)
    disable_env_checker: bool = field(default=False)
    apply_api_compatibility: bool = field(default=False)
    kwargs: dict = field(default_factory=dict)
```

The `EnvSpec` class holds the specification for an environment, including:
- `id`: The string ID used with `gym.make()`
- `entry_point`: The environment class or import path
- `reward_threshold`: The reward threshold for solving the environment
- `max_episode_steps`: Maximum number of steps before truncation
- Various wrapper configuration options

Sources: [gym/envs/registration.py:117-160](https://github.com/openai/gym/blob/main/gym/envs/registration.py)

### Environment Registration

```python
def register(
    id: str,
    entry_point: Union[Callable, str],
    reward_threshold: Optional[float] = None,
    nondeterministic: bool = False,
    max_episode_steps: Optional[int] = None,
    order_enforce: bool = True,
    autoreset: bool = False,
    disable_env_checker: bool = False,
    apply_api_compatibility: bool = False,
    **kwargs,
):
    """Register an environment with gym."""
```

The `register()` function adds an environment to the global registry. The environment ID should follow the pattern `namespace/name-vVersion` (namespace is optional).

Example:
```python
register(
    id="CustomEnv-v0",
    entry_point="my_module:CustomEnv",
    max_episode_steps=1000,
    reward_threshold=100.0,
)
```

Sources: [gym/envs/registration.py:434-499](https://github.com/openai/gym/blob/main/gym/envs/registration.py)

### Environment Creation

```python
def make(
    id: Union[str, EnvSpec],
    max_episode_steps: Optional[int] = None,
    autoreset: bool = False,
    apply_api_compatibility: Optional[bool] = None,
    disable_env_checker: Optional[bool] = None,
    **kwargs,
) -> Env:
    """Create an environment according to the given ID."""
```

The `make()` function creates an environment instance from an ID or spec. It handles:
1. Looking up the environment in the registry
2. Creating the environment instance
3. Applying standard wrappers (TimeLimit, OrderEnforcing, etc.)
4. Passing additional kwargs to the environment constructor

Example:
```python
env = gym.make("CartPole-v1", render_mode="human")
```

Sources: [gym/envs/registration.py:502-690](https://github.com/openai/gym/blob/main/gym/envs/registration.py)

### Environment Spec Retrieval

```python
def spec(env_id: str) -> EnvSpec:
    """Retrieve the spec for the given environment from the global registry."""
```

The `spec()` function returns the specification for an environment without creating it.

Example:
```python
spec = gym.spec("CartPole-v1")
print(spec.max_episode_steps)  # 500
```

Sources: [gym/envs/registration.py:694-703](https://github.com/openai/gym/blob/main/gym/envs/registration.py)

## Registration Format and Available Environments

### Environment ID Format

The Gym environment ID follows the format: `[namespace/]name-v{version}`

- `namespace` (optional): Identifies the provider/package of the environment
- `name`: The environment name
- `version`: An integer version number

Example IDs:
- `CartPole-v1` (no namespace)
- `ALE/Breakout-v5` (with namespace)

### Built-in Environments

Below is a table of some of the built-in environments in Gym:

| ID | Description | Action Space | Observation Space |
|----|-------------|--------------|------------------|
| `CartPole-v1` | A pole balanced on a cart | `Discrete(2)` | `Box(4,)` |
| `MountainCar-v0` | A car climbing a mountain | `Discrete(3)` | `Box(2,)` |
| `Pendulum-v1` | A swinging pendulum | `Box(1,)` | `Box(3,)` |
| `Acrobot-v1` | A double pendulum | `Discrete(3)` | `Box(6,)` |
| `LunarLander-v2` | A spacecraft landing on the moon | `Discrete(4)` | `Box(8,)` |
| `BipedalWalker-v3` | A 2D biped walker | `Box(4,)` | `Box(24,)` |
| `HalfCheetah-v4` | A 2D cheetah robot | `Box(6,)` | `Box(17,)` |
| `Ant-v4` | A 3D ant robot | `Box(8,)` | `Box(27,)` |
| `Humanoid-v4` | A 3D humanoid robot | `Box(17,)` | `Box(376,)` |

Sources: [gym/envs/__init__.py:11-320](https://github.com/openai/gym/blob/main/gym/envs/__init__.py)

## Utility Functions

### Random Number Generation

```python
def np_random(seed: Optional[int] = None) -> Tuple[np.random.Generator, Any]:
    """Generates a random number generator from the seed and returns the Generator and seed."""
```

The `np_random()` function creates a random number generator with the given seed. This is used internally by environments and spaces to ensure reproducible random behavior.

Example:
```python
from gym.utils import seeding
rng, seed = seeding.np_random(42)
```

Sources: [gym/utils/seeding.py:9-30](https://github.com/openai/gym/blob/main/gym/utils/seeding.py)

### Categorical Sampling

```python
def categorical_sample(prob_n, np_random: np.random.Generator):
    """Sample from categorical distribution where each row specifies class probabilities."""
```

The `categorical_sample()` function samples from a categorical distribution. This is commonly used in stochastic environments.

Sources: [gym/envs/toy_text/utils.py:4-8](https://github.com/openai/gym/blob/main/gym/envs/toy_text/utils.py)

## Typical Usage Pattern

The following diagram illustrates the typical usage pattern for Gym:

```mermaid
sequenceDiagram
    participant A as Agent
    participant E as Environment
    
    Note over A,E: Environment Creation
    A->>E: gym.make("EnvID")
    
    Note over A,E: Episode Loop
    loop Until done
        A->>E: env.reset() (first iteration)
        E->>A: observation, info
        
        loop Until terminated or truncated
            A->>A: Select action
            A->>E: env.step(action)
            E->>A: observation, reward, terminated, truncated, info
        end
    end
    
    A->>E: env.close()
```

This diagram shows:
1. Creating an environment using `gym.make()`
2. Starting an episode with `env.reset()`
3. Running the agent-environment loop with `env.step()`
4. Cleaning up with `env.close()`

Sources: [gym/__init__.py:1-43](https://github.com/openai/gym/blob/main/gym/__init__.py), [gym/core.py:35-210](https://github.com/openai/gym/blob/main/gym/core.py)

---

