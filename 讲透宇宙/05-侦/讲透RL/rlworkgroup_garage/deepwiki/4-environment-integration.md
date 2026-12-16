<!-- source: DeepWiki mcp.deepwiki.com · repo rlworkgroup/garage · page 4 Environment Integration · fetched 2026-11-13 -->

# Environment Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Makefile](docs/Makefile)
- [docs/conf.py](docs/conf.py)
- [docs/user/custom_worker.md](docs/user/custom_worker.md)
- [docs/user/experiments.rst](docs/user/experiments.rst)
- [docs/user/implement_algo.md](docs/user/implement_algo.md)
- [docs/user/implement_env.md](docs/user/implement_env.md)
- [docs/user/implement_env.rst](docs/user/implement_env.rst)
- [docs/user/implement_worker.md](docs/user/implement_worker.md)
- [docs/user/installation.rst](docs/user/installation.rst)
- [docs/user/setting_up_your_development_environment.md](docs/user/setting_up_your_development_environment.md)
- [docs/user/testing.md](docs/user/testing.md)
- [docs/user/training_a_policy.md](docs/user/training_a_policy.md)
- [readthedocs.yml](readthedocs.yml)
- [src/garage/envs/bullet/__init__.py](src/garage/envs/bullet/__init__.py)
- [src/garage/envs/bullet/bullet_env.py](src/garage/envs/bullet/bullet_env.py)
- [src/garage/envs/gym_env.py](src/garage/envs/gym_env.py)
- [tests/garage/envs/bullet/__init__.py](tests/garage/envs/bullet/__init__.py)
- [tests/garage/envs/bullet/test_bullet_env.py](tests/garage/envs/bullet/test_bullet_env.py)
- [tests/garage/envs/test_gym_env.py](tests/garage/envs/test_gym_env.py)
- [tests/garage/tf/envs/test_gym_base.py](tests/garage/tf/envs/test_gym_base.py)
- [tests/helpers.py](tests/helpers.py)

</details>



This page explains how Garage integrates with external reinforcement learning environments and how to use different environment types within the framework. Environment integration is a critical component of Garage, as it provides the interface between reinforcement learning algorithms and the simulation environments they interact with.

Garage abstracts environment interfaces using the `Environment` class, which provides a uniform API for all supported environment types. This allows algorithms to work consistently regardless of the underlying environment implementation.

For information about creating custom environments, see [Custom Environments](#4.2). For details on environment wrappers, see [Environment Wrappers](#4.1).

## Environment Interface

At the core of Garage's environment integration is the `Environment` interface, which standardizes how algorithms interact with environments.

```mermaid
classDiagram
    class Environment {
        +observation_space
        +action_space
        +spec
        +render_modes
        +reset() Observation, Dict
        +step(action) EnvStep
        +render(mode) Object
        +visualize() None
        +close() None
    }
```

All environment implementations in Garage must adhere to this interface, which consists of:

- **Properties**:
  - `observation_space`: Defines the structure and bounds of observations
  - `action_space`: Defines the structure and bounds of actions
  - `spec`: Environment specifications (combining the spaces and max episode length)
  - `render_modes`: Supported visualization modes

- **Methods**:
  - `reset()`: Resets the environment to an initial state, returning the first observation and episode info
  - `step(action)`: Takes an action and returns an `EnvStep` (observation, reward, done, info)
  - `render(mode)`: Renders the environment in the specified mode
  - `visualize()`: Creates a visualization of the environment
  - `close()`: Closes the environment and releases resources

Sources: [src/garage/envs/gym_env.py:62-394]()

## Supported Environment Types

Garage integrates with several popular environment libraries through environment wrapper classes.

```mermaid
graph TD
    subgraph "Environment Interface"
        Environment["garage.Environment"]
    end
    
    subgraph "Environment Wrappers"
        GymEnv["garage.envs.GymEnv"]
        BulletEnv["garage.envs.bullet.BulletEnv"]
        DmControlEnv["garage.envs.DmControlEnv"]
        MetaWorldEnv["garage.envs.MetaWorldEnv"]
    end
    
    subgraph "External Environments"
        Gym["OpenAI Gym"]
        Bullet["PyBullet"]
        DmControl["DeepMind Control"]
        MetaWorld["Meta-World"]
    end
    
    Environment --> GymEnv
    Environment --> DmControlEnv
    Environment --> MetaWorldEnv
    GymEnv --> BulletEnv
    
    GymEnv -.-> Gym
    BulletEnv -.-> Bullet
    DmControlEnv -.-> DmControl
    MetaWorldEnv -.-> MetaWorld
```

### Gym Environments

The most common environment type is the OpenAI Gym environment, which is wrapped using the `GymEnv` class. This wrapper provides compatibility with the vast ecosystem of Gym-based environments.

```python
from garage.envs import GymEnv

# Create from environment name
env = GymEnv('CartPole-v1')

# Or directly from a gym.Env instance
import gym
gym_env = gym.make('CartPole-v1')
env = GymEnv(gym_env)
```

Sources: [src/garage/envs/gym_env.py:62-394](), [docs/user/implement_env.rst:10-21]()

### PyBullet Environments

PyBullet environments, which are physics-based simulation environments, are supported through the `BulletEnv` class, which extends `GymEnv` with PyBullet-specific functionality.

```python
from garage.envs import GymEnv

# GymEnv automatically detects Bullet environments and returns a BulletEnv
env = GymEnv('HalfCheetahBulletEnv-v0')
```

When you create a `GymEnv` with a PyBullet environment, the `GymEnv` class automatically detects it and returns a `BulletEnv` instance instead.

Sources: [src/garage/envs/gym_env.py:83-113](), [src/garage/envs/bullet/bullet_env.py:22-147]()

### DeepMind Control Environments

DeepMind Control Suite environments are supported through the `DmControlEnv` wrapper.

```python
from garage.envs.dm_control import DmControlEnv

env = DmControlEnv(domain_name='cartpole', task_name='balance')
```

### MetaWorld Environments

Garage also supports MetaWorld environments for meta-reinforcement learning research.

## Environment Integration Flow

The following diagram illustrates how environments are integrated into the reinforcement learning training loop in Garage:

```mermaid
sequenceDiagram
    participant Trainer as "Trainer"
    participant Algorithm as "RL Algorithm"
    participant Sampler as "Sampler"
    participant Worker as "Worker"
    participant Policy as "Policy"
    participant Environment as "Environment"
    
    Trainer->>Algorithm: train_once()
    Algorithm->>Sampler: obtain_samples()
    Sampler->>Worker: rollout()
    Worker->>Environment: reset()
    Environment-->>Worker: initial_observation, episode_info
    
    loop Each Step in Episode
        Worker->>Policy: get_action(observation)
        Policy-->>Worker: action
        Worker->>Environment: step(action)
        Environment-->>Worker: EnvStep(observation, reward, step_type, env_info)
        alt if step_type is TERMINAL or TIMEOUT
            Worker->>Sampler: Return EpisodeBatch
            Sampler->>Algorithm: Return samples
            break
        end
    end
    
    Algorithm->>Policy: Update policy using samples
    Algorithm->>Trainer: Return training metrics
```

Sources: [docs/user/experiments.rst:20-28]()

## Environment Spaces and Specs

Garage uses a library called `akro` to represent action and observation spaces, which is an extension of OpenAI Gym's space API. When you wrap an environment, the Gym spaces are automatically converted to `akro` spaces.

```mermaid
graph TD
    subgraph "Garage Specs"
        EnvSpec["EnvSpec"]
    end
    
    subgraph "Akro Spaces"
        AkroBox["akro.Box"]
        AkroDiscrete["akro.Discrete"]
        AkroTuple["akro.Tuple"]
        AkroDictSpace["akro.Dict"]
        AkroImage["akro.Image"]
    end
    
    subgraph "Gym Spaces"
        GymBox["gym.spaces.Box"]
        GymDiscrete["gym.spaces.Discrete"]
        GymTuple["gym.spaces.Tuple"]
        GymDict["gym.spaces.Dict"]
    end
    
    EnvSpec --> AkroBox
    EnvSpec --> AkroDiscrete
    EnvSpec --> AkroTuple
    EnvSpec --> AkroDictSpace
    
    GymBox -.->|converted to| AkroBox
    GymDiscrete -.->|converted to| AkroDiscrete
    GymTuple -.->|converted to| AkroTuple
    GymDict -.->|converted to| AkroDictSpace
    GymBox -.->|with is_image=True| AkroImage
```

The `EnvSpec` class combines the action and observation spaces with other environment specifications, such as the maximum episode length.

Key points about environment spaces:
- `akro.Box`: Represents continuous spaces with lower and upper bounds
- `akro.Discrete`: Represents discrete spaces with a finite number of possible values
- `akro.Image`: Represents image observations (normalized pixel values)
- Spaces define the structure of both observations and actions

Sources: [src/garage/envs/gym_env.py:155-160]()

## Using Environments in Experiments

Here's a typical pattern for using environments in Garage experiments:

```python
from garage import wrap_experiment
from garage.envs import GymEnv
from garage.experiment import Trainer
from garage.sampler import LocalSampler

@wrap_experiment
def my_experiment(ctxt=None):
    trainer = Trainer(ctxt)
    env = GymEnv('CartPole-v1')
    
    # Create policy, algorithm, etc.
    policy = ...
    sampler = LocalSampler(
        agents=policy,
        envs=env,
        max_episode_length=env.spec.max_episode_length
    )
    algo = ...
    
    trainer.setup(algo, env)
    trainer.train(n_epochs=100, batch_size=4000)
```

When using TensorFlow, you would use `TFTrainer` instead:

```python
with TFTrainer(ctxt) as trainer:
    # Same as above
```

Sources: [docs/user/experiments.rst:30-90](), [docs/user/training_a_policy.md:37-41]()

## Environment Serialization

Garage implements serialization (pickling) support for environments to enable experiment snapshots and resuming training. This requires special handling for environments with non-serializable components (like rendering viewers or physics server connections).

The `GymEnv` and `BulletEnv` classes implement custom `__getstate__` and `__setstate__` methods to handle serialization and deserialization properly.

For `GymEnv`:
- When serialized, rendering viewers are temporarily removed
- When deserialized, the environment is recreated from its parameters

For `BulletEnv`:
- Serialization stores constructor arguments
- Deserialization creates a new connection to the PyBullet physics server

Sources: [src/garage/envs/gym_env.py:337-371](), [src/garage/envs/bullet/bullet_env.py:81-147]()

## Time Limits and Episode Termination

Garage enhances the environment interface with standardized handling of episode termination, including:

- Natural termination (the environment reaches a terminal state)
- Time limit termination (the maximum episode length is reached)

The `StepType` enum is used to indicate the type of step:
- `FIRST`: First step after reset
- `MID`: Middle step of an episode
- `TERMINAL`: Terminal step (environment termination)
- `TIMEOUT`: Time limit reached

This information is included in the `EnvStep` returned by the `step()` method, allowing algorithms to distinguish between natural termination and timeout.

Sources: [src/garage/envs/gym_env.py:204-274]()

## Creating Custom Environment Wrappers

If you need to integrate a new environment type with Garage, you can create a custom environment wrapper. The most common approach is to:

1. Inherit from `garage.Environment` or `garage.envs.GymEnv`
2. Implement the required properties and methods
3. Handle serialization if needed

Key points for implementation:
- Convert native spaces to `akro` spaces
- Implement the `reset()` and `step()` methods
- Manage environment resources properly in `close()`
- Implement `__getstate__` and `__setstate__` if needed for serialization

Sources: [docs/user/implement_env.rst:21-48](), [docs/user/implement_env.md:48-94]()

## Implementing a New Environment from Scratch

You can also implement a completely new environment for Garage from scratch:

1. Create a class that inherits from `garage.Environment`
2. Define observation and action spaces using `akro`
3. Implement the required methods and properties
4. Implement the environment dynamics in `step()`

```python
import akro
import numpy as np
from garage import Environment, EnvSpec, EnvStep, StepType

class MyCustomEnv(Environment):
    def __init__(self, max_episode_length=100):
        self._step_cnt = None
        self._state = None
        self._max_episode_length = max_episode_length
        
    @property
    def observation_space(self):
        return akro.Box(low=-np.inf, high=np.inf, shape=(4,))
        
    @property
    def action_space(self):
        return akro.Discrete(2)
        
    @property
    def spec(self):
        return EnvSpec(
            action_space=self.action_space,
            observation_space=self.observation_space,
            max_episode_length=self._max_episode_length
        )
        
    @property
    def render_modes(self):
        return ['human', 'rgb_array']
        
    def reset(self):
        self._step_cnt = 0
        self._state = np.random.uniform(-0.1, 0.1, size=(4,))
        return np.copy(self._state), {}
        
    def step(self, action):
        # Implement environment dynamics
        # ...
        
        reward = ...
        done = ...
        
        self._step_cnt += 1
        
        if done:
            step_type = StepType.TERMINAL
        elif self._step_cnt >= self._max_episode_length:
            step_type = StepType.TIMEOUT
        else:
            step_type = StepType.MID
            
        return EnvStep(
            env_spec=self.spec,
            action=action,
            reward=reward,
            observation=np.copy(self._state),
            env_info={},
            step_type=step_type
        )
        
    def render(self, mode):
        if mode == 'human':
            # Render to screen
            pass
        elif mode == 'rgb_array':
            # Return RGB array
            pass
            
    def visualize(self):
        # Enable visualization
        pass
        
    def close(self):
        # Clean up resources
        pass
```

Sources: [docs/user/implement_env.rst:51-159](), [docs/user/implement_env.md:96-276]()

## Testing Environments

When developing custom environments or environment wrappers, it's important to test them thoroughly. Garage provides helper functions for testing environments:

- `step_env`: Simulates stepping through an environment
- `step_env_with_gym_quirks`: Handles gym-specific testing behaviors

Example test:

```python
from tests.helpers import step_env

def test_my_environment():
    env = MyCustomEnv()
    step_env(env, n=10, visualize=True)
    env.close()
```

For integrating with the testing system, environment tests should be placed in the `tests/garage/envs/` directory.

Sources: [tests/helpers.py:11-63](), [tests/garage/envs/test_gym_env.py:1-161](), [docs/user/testing.md:1-250]()

## Common Issues and Solutions

### 1. Environment Rendering and Visualization

Some environments have issues with rendering, especially when used in headless environments or when multiple environments are rendered simultaneously:

- Gym environments from certain packages don't close their viewer windows properly
- PyBullet environments allow only one GUI connection at a time
- Some environments don't implement all render modes

Garage includes workarounds for these issues in the environment wrappers.

Sources: [src/garage/envs/gym_env.py:275-335](), [src/garage/envs/bullet/bullet_env.py:57-79]()

### 2. Time Limit Handling

Environments wrapped with `TimeLimit` in Gym have specific behaviors for episode termination:

- `done=True` can indicate either natural termination or time limit reached
- Garage adds `GymEnv.TimeLimitTerminated` to `info` to distinguish these cases

Sources: [src/garage/envs/gym_env.py:236-250]()

### 3. Environment Observation Space Compatibility

Ensure that your environment's observations match its declared observation space:

- Discrete observations can be either in the space directly or one-hot encoded
- Image observations may need normalization
- Garage checks that observations conform to the observation space

Sources: [src/garage/envs/gym_env.py:258-267]()

## Conclusion

Garage's environment integration system provides a flexible and extensible way to work with various environment types. By standardizing the environment interface and handling common issues, it allows algorithms to work seamlessly with different environments.

Whether you're using built-in environment wrappers, adapting existing environments, or creating new ones from scratch, understanding these integration patterns will help you effectively use environments in your reinforcement learning experiments with Garage.

---

