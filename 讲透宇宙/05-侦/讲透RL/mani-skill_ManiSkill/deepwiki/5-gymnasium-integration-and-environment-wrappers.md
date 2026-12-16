<!-- source: DeepWiki mcp.deepwiki.com · repo mani-skill/ManiSkill · page 5 Gymnasium Integration and Environment Wrappers · fetched 2026-11-13 -->

# Gymnasium Integration and Environment Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/user_guide/wrappers/action_repeat.md](docs/source/user_guide/wrappers/action_repeat.md)
- [docs/source/user_guide/wrappers/cached_reset.md](docs/source/user_guide/wrappers/cached_reset.md)
- [docs/source/user_guide/wrappers/images/action_repeat.svg](docs/source/user_guide/wrappers/images/action_repeat.svg)
- [docs/source/user_guide/wrappers/index.md](docs/source/user_guide/wrappers/index.md)
- [mani_skill/agents/robots/panda/panda.py](mani_skill/agents/robots/panda/panda.py)
- [mani_skill/agents/robots/panda/panda_stick.py](mani_skill/agents/robots/panda/panda_stick.py)
- [mani_skill/agents/robots/xarm6/xarm6_nogripper.py](mani_skill/agents/robots/xarm6/xarm6_nogripper.py)
- [mani_skill/agents/robots/xarm6/xarm6_robotiq.py](mani_skill/agents/robots/xarm6/xarm6_robotiq.py)
- [mani_skill/utils/gym_utils.py](mani_skill/utils/gym_utils.py)
- [mani_skill/utils/registration.py](mani_skill/utils/registration.py)
- [mani_skill/utils/tree.py](mani_skill/utils/tree.py)
- [mani_skill/utils/wrappers/__init__.py](mani_skill/utils/wrappers/__init__.py)
- [mani_skill/utils/wrappers/action_repeat.py](mani_skill/utils/wrappers/action_repeat.py)
- [mani_skill/utils/wrappers/cached_reset.py](mani_skill/utils/wrappers/cached_reset.py)
- [mani_skill/vector/wrappers/gymnasium.py](mani_skill/vector/wrappers/gymnasium.py)
- [tests/test_envs.py](tests/test_envs.py)
- [tests/test_gpu_envs.py](tests/test_gpu_envs.py)
- [tests/test_venv.py](tests/test_venv.py)

</details>



ManiSkill environments are designed to be fully compatible with the [Gymnasium](https://gymnasium.farama.org/) API, providing a standardized interface for reinforcement learning research. This page provides a high-level overview of how ManiSkill integrates with Gymnasium, including environment registration, vectorized environments, and a rich ecosystem of wrappers. These wrappers extend environment functionality, modify observation and action spaces, and facilitate data collection.

The following child pages delve into the specifics of each component:
- [ManiSkillVectorEnv and Environment Registration](#5.1) — Covers `ManiSkillVectorEnv` (GPU-parallel vector env), `EnvSpec`, `register_env`, `make`/`make_vec`, `TimeLimitWrapper`, `CPUGymWrapper`, and the StableBaselines3 wrapper (`ManiSkillSB3VecEnv`).
- [Observation and Action Wrappers](#5.2) — Documents `FlattenObservationWrapper`, `FlattenRGBDObservationWrapper`, `FlattenActionSpaceWrapper`, `FrameStack`, `ActionRepeatWrapper`, and `gym_utils` helpers (`normalize_action_space`, `convert_observation_to_space`, `extract_scalars_from_info`).
- [RecordEpisode Wrapper and Trajectory Recording](#5.3) — Covers the `RecordEpisode` wrapper: trajectory saving (HDF5 + JSON), video recording, `flush_trajectory`/`flush_video`, `save_on_reset`, parallel environment recording, and the `merge_trajectories` utility.

## Gymnasium Compatibility

ManiSkill environments inherit from `gymnasium.Env` or `gymnasium.vector.VectorEnv`, ensuring seamless integration with existing Gymnasium-compatible tools and libraries. This includes standard methods like `reset()`, `step()`, and properties such as `observation_space` and `action_space`.

Sources:
- [mani_skill/vector/wrappers/gymnasium.py:18-20]()
- [mani_skill/utils/gym_utils.py:12-15]()

## Environment Registration and Instantiation

ManiSkill environments are registered using the `@register_env` decorator, allowing them to be instantiated via `gymnasium.make()` or `gymnasium.make_vec()`. This registration system simplifies environment management and discovery across tasks and agents.

For details, see [ManiSkillVectorEnv and Environment Registration](#5.1).

Sources:
- [mani_skill/agents/robots/xarm6/xarm6_robotiq.py:19]()
- [mani_skill/agents/robots/panda/panda.py:16]()
- [mani_skill/agents/robots/panda/panda_stick.py:16]()
- [mani_skill/agents/robots/xarm6/xarm6_nogripper.py:15]()

## Vectorized Environments

ManiSkill provides `ManiSkillVectorEnv` for efficient parallel simulation, especially on GPUs. This class allows running multiple environment instances simultaneously, significantly speeding up data collection and training. It adheres to the Gymnasium `VectorEnv` API and handles batching of observations, actions, rewards, and other step outputs.

Title: ManiSkillVectorEnv Architecture and Flow
```mermaid
graph TD
    subgraph "Client / RL Code Entity Space"
        A["gym.make(env_id, num_envs=N)"]
    end
    subgraph "Vector Environment Layer"
        B["ManiSkillVectorEnv"]
    end
    subgraph "Simulation & BaseEnv Space"
        C["BaseEnv (N Parallel Sub-scenes)"]
    end
    A --> B
    B -- "Batched Actions" --> C
    C -- "Batched Observations, Rewards, Terminations, Infos" --> B
```
**Diagram: ManiSkillVectorEnv Architecture and Flow**

For details, see [ManiSkillVectorEnv and Environment Registration](#5.1).

Sources:
- [mani_skill/vector/wrappers/gymnasium.py:18-20]()
- [mani_skill/vector/wrappers/gymnasium.py:36-40]()
- [tests/test_gpu_envs.py:24-26]()

## Wrapper Ecosystem

ManiSkill offers a comprehensive set of Gymnasium wrappers to modify environment behavior, observation spaces, and action spaces. These wrappers are crucial for adapting environments to specific learning algorithms or experimental setups.

Title: ManiSkill Wrapper Inheritance and Composition
```mermaid
graph TD
    subgraph "Base Layer"
        A["BaseEnv"]
    end
    subgraph "Utility Wrappers"
        B["CPUGymWrapper"]
        C["CachedResetWrapper"]
        H["RecordEpisode"]
    end
    subgraph "Action / Observation Wrappers"
        D["ActionRepeatWrapper"]
        E["FlattenObservationWrapper"]
        F["FlattenActionSpaceWrapper"]
        G["FrameStack"]
    end
    subgraph "Vectorization Wrappers"
        I["ManiSkillVectorEnv"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```
**Diagram: ManiSkill Wrapper Inheritance and Composition**

Sources:
- [mani_skill/utils/wrappers/__init__.py:1-10]()

### CPUGymWrapper

The `CPUGymWrapper` converts observations and other step outputs from PyTorch tensors (used internally by ManiSkill's GPU simulation) to NumPy arrays, making them compatible with CPU-based Gymnasium environments and libraries that expect NumPy inputs.

For details, see [ManiSkillVectorEnv and Environment Registration](#5.1).

Sources:
- [mani_skill/utils/wrappers/gymnasium.py:9]()
- [tests/test_envs.py:8]()
- [tests/test_venv.py:18]()

### CachedResetWrapper

The `CachedResetWrapper` improves environment performance by caching initial reset states. Instead of performing a full environment reset each time, it can quickly restore a previously saved state, which is particularly beneficial for environments with complex or time-consuming reset procedures.

For details, see [ManiSkillVectorEnv and Environment Registration](#5.1).

Sources:
- [mani_skill/utils/wrappers/cached_reset.py:39-51]()
- [mani_skill/utils/wrappers/__init__.py:2]()

### Observation and Action Wrappers

ManiSkill provides several wrappers to manipulate observation and action spaces:
- `FlattenObservationWrapper`: Flattens dictionary observations into a single continuous array.
- `FlattenRGBDObservationWrapper`: Specifically flattens RGBD observations.
- `FlattenActionSpaceWrapper`: Flattens dictionary action spaces into a single continuous array.
- `FrameStack`: Stacks multiple past observations to provide temporal context.
- `ActionRepeatWrapper`: Repeats the same action for a specified number of simulation steps, effectively increasing the control frequency. This wrapper is designed to work correctly with parallel environments, handling early terminations gracefully.

For details, see [Observation and Action Wrappers](#5.2).

Sources:
- [mani_skill/utils/wrappers/__init__.py:3-6]()
- [docs/source/user_guide/wrappers/action_repeat.md:1-24]()

### RecordEpisode Wrapper

The `RecordEpisode` wrapper is essential for data collection and debugging. It enables saving trajectories (observations, actions, rewards, etc.) in HDF5 and JSON formats, as well as recording video demonstrations of episodes. It supports recording in parallel environments and provides utilities for merging recorded trajectories.

For details, see [RecordEpisode Wrapper and Trajectory Recording](#5.3).

Sources:
- [mani_skill/utils/wrappers/__init__.py:10]()

## Gymnasium Utilities

The `mani_skill.utils.gym_utils` module provides helper functions for working with Gymnasium environments, including:
- `find_max_episode_steps_value()`: Retrieves the maximum episode steps from an environment or its wrappers.
- `extract_scalars_from_info()`: Extracts scalar metrics from the `info` dictionary returned by `env.step()`.
- `normalize_action_space()`: Normalizes a `spaces.Box` action space to `[-1, 1]`.
- `convert_observation_to_space()`: Converts an observation dictionary or array into a Gymnasium observation space.

Sources:
- [mani_skill/utils/gym_utils.py:1-3]()
- [mani_skill/utils/gym_utils.py:17-47]()
- [mani_skill/utils/gym_utils.py:49-88]()
- [mani_skill/utils/gym_utils.py:110-112]()
- [mani_skill/utils/gym_utils.py:129-169]()

---

