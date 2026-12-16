<!-- source: DeepWiki mcp.deepwiki.com · repo sail-sg/envpool · page 3 Environment Types · fetched 2026-11-13 -->

# Environment Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envpool/atari/registration.py](envpool/atari/registration.py)
- [envpool/make_test.py](envpool/make_test.py)
- [envpool/mujoco/BUILD](envpool/mujoco/BUILD)
- [envpool/mujoco/__init__.py](envpool/mujoco/__init__.py)
- [envpool/mujoco/dmc/mujoco_envpool.cc](envpool/mujoco/dmc/mujoco_envpool.cc)
- [envpool/mujoco/dmc/registration.py](envpool/mujoco/dmc/registration.py)
- [envpool/mujoco/gym/registration.py](envpool/mujoco/gym/registration.py)
- [envpool/mujoco/robotics/registration.py](envpool/mujoco/robotics/registration.py)
- [envpool/procgen/registration.py](envpool/procgen/registration.py)
- [envpool/registration.py](envpool/registration.py)
- [envpool/vizdoom/registration.py](envpool/vizdoom/registration.py)
- [scripts/release_installed_wheel_smoke.py](scripts/release_installed_wheel_smoke.py)

</details>



This document provides a high-level overview of the diverse environment families supported by EnvPool. EnvPool leverages a C++ backend to provide high-throughput, parallelized execution of environments while maintaining compatibility with popular RL interfaces.

For low-level implementation details of the C++ and Python bridge, see [Architecture](#2).

## Overview of Environment Families

EnvPool supports a wide array of environment suites, ranging from classic pixel-based games to complex physics simulations. These are categorized into several major families, each with its own specialized C++ implementation and Python registration.

```mermaid
graph TD
    subgraph "EnvPool Ecosystem"
        [AtariFamily] --> |"Detail"| Atari["Atari Environments"]
        [MuJoCoFamily] --> |"Detail"| MuJoCo["MuJoCo Environments"]
        [OtherFamily] --> |"Detail"| Others["Other Environments"]
    end

    Atari --> AtariEnv["AtariEnv (ALE)"]
    
    MuJoCo --> GymMuJoCo["Gym MuJoCo (v3/v4/v5)"]
    MuJoCo --> DMC["DeepMind Control Suite"]
    MuJoCo --> Robotics["Gymnasium Robotics"]
    MuJoCo --> Specialized["MetaWorld, MyoSuite, Playground"]

    Others --> Classic["Classic Control & Toy Text"]
    Others --> VizDoom["VizDoom"]
    Others --> Procgen["Procgen"]
    Others --> MultiAgent["MarlGrid & Minigrid"]
    Others --> JAX["PGX, Jumanji, Craftax"]
```
Sources: [envpool/make_test.py:65-96](), [envpool/mujoco/BUILD:53-67]()

## Environment Registration System

Environments are integrated into EnvPool via a global `EnvRegistry` [envpool/registration.py:75-82](). This registry maps a `task_id` to its corresponding C++ implementation, Python specifications, and metadata.

The `register` function [envpool/registration.py:83-92]() is used by each environment family to define:
- `spec_cls`: The Python `EnvSpec` class.
- `dm_cls`: The `dm_env` compatible pool class.
- `gymnasium_cls`: The `gymnasium` compatible pool class.
- `base_path`: The location of assets like ROMs or XML models [envpool/registration.py:64-72]().

```mermaid
sequenceDiagram
    participant U as User (envpool.make)
    participant R as EnvRegistry
    participant S as EnvSpec
    participant P as EnvPool (C++)

    U->>R: Lookup "Ant-v4"
    R->>S: Instantiate Spec with config
    S->>P: Initialize C++ AsyncEnvPool
    P-->>U: Return Wrapped Python Interface
```
Sources: [envpool/registration.py:96-102](), [envpool/registration.py:170-180]()

## Atari Environments
EnvPool provides a highly optimized implementation of the Arcade Learning Environment (ALE). It supports over 80 games, including standard v5 configurations. The C++ backend handles frame skipping, max-pooling, and episodic life logic to ensure maximum throughput.

For details, see [Atari Environments](#3.1).

Sources: [envpool/atari/registration.py:20-37](), [envpool/make_test.py:66-66]()

## MuJoCo Environments
EnvPool features extensive support for MuJoCo-based simulations, utilizing MuJoCo 2.x/3.x. This includes standard Gymnasium tasks, the DeepMind Control Suite, and complex robotics benchmarks. EnvPool also supports offscreen rendering for pixel-based observations across these suites.

### Sub-categories:
*   **Gym & Gymnasium**: Support for versions v3, v4, and the latest v5 [envpool/mujoco/gym/registration.py:22-34]().
*   **DeepMind Control (DMC)**: Full suite of locomotion and manipulation tasks [envpool/mujoco/dmc/registration.py:21-73]().
*   **Robotics**: Includes Fetch, Shadow Hand, and Adroit tasks [envpool/mujoco/robotics/registration.py:24-50]().
*   **Specialized Suites**: MetaWorld, MyoSuite, and MuJoCo Playground [envpool/mujoco/BUILD:118-170]().

For details, see [MuJoCo Environments](#3.2).

Sources: [envpool/mujoco/dmc/mujoco_envpool.cc:135-138](), [envpool/mujoco/gym/registration.py:86-96]()

## Other Environments
EnvPool acts as a high-performance backend for numerous other RL environment libraries. This category covers everything from simple discrete tasks to complex 3D visual environments and JAX-native suites.

*   **Classic & Toy**: `CartPole`, `MountainCar`, `Catch`, and `Taxi` [envpool/make_test.py:68-94]().
*   **Visual & Procedural**: `VizDoom` for 3D FPS tasks [envpool/vizdoom/registration.py:42-55]() and `Procgen` for procedurally generated 2D games [envpool/procgen/registration.py:49-62]().
*   **Gridworlds**: `Minigrid`, `BabyAI`, and `MarlGrid` [envpool/make_test.py:73-77]().
*   **JAX/XLA Native**: Support for `PGX`, `Jumanji`, and `Craftax` [envpool/make_test.py:69-92]().

For details, see [Other Environments](#3.3).

Sources: [envpool/make_test.py:65-96](), [envpool/vizdoom/registration.py:24-32]()

## Common Interface Support

All environments in EnvPool can be instantiated to match specific API protocols through the `env_type` argument in `envpool.make`.

| Interface | Factory Function | Protocol Class |
| :--- | :--- | :--- |
| **Gymnasium** | `envpool.make_gymnasium` | `GymnasiumEnvPool` [envpool/python/protocol.py:37]() |
| **DeepMind** | `envpool.make_dm` | `DMEnvPool` [envpool/python/protocol.py:34]() |
| **Gym (Legacy)** | `envpool.make_gym` | `EnvPool` [envpool/python/protocol.py:35]() |

Sources: [envpool/registration.py:99-102](), [envpool/make_test.py:149-151]()

---

