<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page API Reference · fetched 2026-12-07 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/entity.rst](docs/source/api/entity.rst)
- [docs/source/api/envs.rst](docs/source/api/envs.rst)
- [docs/source/api/index.rst](docs/source/api/index.rst)
- [docs/source/api/scene.rst](docs/source/api/scene.rst)
- [docs/source/api/sensor.rst](docs/source/api/sensor.rst)
- [docs/source/api/sim.rst](docs/source/api/sim.rst)
- [src/mjlab/__init__.py](src/mjlab/__init__.py)
- [src/mjlab/utils/spaces.py](src/mjlab/utils/spaces.py)
- [src/mjlab/utils/wrappers/__init__.py](src/mjlab/utils/wrappers/__init__.py)
- [src/mjlab/utils/wrappers/video_recorder.py](src/mjlab/utils/wrappers/video_recorder.py)
- [tests/test_video_recorder.py](tests/test_video_recorder.py)

</details>



This page provides a high-level overview of the `mjlab` programming interface. The framework is designed around a modular, manager-based architecture that leverages MuJoCo-Warp for GPU-accelerated physics and Warp for high-performance kernels.

The API is divided into several specialized modules, each handling a distinct part of the simulation and learning pipeline. For detailed technical specifications, parameters, and method signatures, please refer to the child pages linked in each section.

## System Overview

The following diagram illustrates the relationship between natural language concepts used in the documentation and the corresponding code entities within the `mjlab` package.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Robot["Robot/Agent"]
        World["Simulation World"]
        Brain["RL Policy/Task"]
        Sensors["Perception"]
    end

    subgraph "CodeEntitySpace"
        Entity["mjlab.entity.Entity"]
        Scene["mjlab.scene.Scene"]
        Env["mjlab.envs.ManagerBasedRlEnv"]
        Sim["mjlab.sim.Simulation"]
        SensorBase["mjlab.sensor.Sensor"]
    end

    Robot -.-> Entity
    World -.-> Scene
    World -.-> Sim
    Brain -.-> Env
    Sensors -.-> SensorBase

    Env --> Scene
    Scene --> Sim
    Scene --> Entity
    Entity --> SensorBase
```

**System Mapping**: This diagram bridges conceptual system components to the primary Python classes that implement them.

Sources: [src/mjlab/envs/manager_based_rl_env.py:16-40](), [docs/source/api/index.rst:1-20]()

## Core Components

### Entity and Scene API
The Entity system represents physical objects in the simulation. `Entity` objects manage state data through `EntityData` and provide indexing utilities via `EntityIndexing` [docs/source/api/entity.rst:11-15](). The `Scene` class acts as a container that compiles multiple entities into a single MuJoCo model and manages the environment origins [docs/source/api/scene.rst:11-21]().

For details, see [Entity and Scene API](#6.1).

Sources: [docs/source/api/entity.rst:1-46](), [docs/source/api/scene.rst:1-24]()

### Simulation API
The `Simulation` class handles the low-level physics stepping, GPU buffer management, and integration with `mjwarp` [docs/source/api/sim.rst:11-21](). It uses `WarpBridge` to move data between MuJoCo and Warp kernels, and `TorchArray` for interoperability [docs/source/api/sim.rst:34-45]().

For details, see [Simulation API](#6.3).

Sources: [docs/source/api/sim.rst:1-45]()

### Actuator API
`mjlab` supports multiple actuator models, including Ideal PD, DC Motor, and Learned MLP actuators. Built-in MuJoCo actuators are managed via `BuiltinActuatorGroup` for efficient batch processing [docs/source/api/sensor.rst:49-56]().

For details, see [Actuator API](#6.2).

Sources: [docs/source/api/sensor.rst:49-56](), [docs/source/api/index.rst:13]()

### Environment and Task API
The `ManagerBasedRlEnv` is the primary interface for Reinforcement Learning [docs/source/api/envs.rst:11-12](). It uses a suite of managers (Action, Observation, Reward, etc.) to define task logic, returning standard `VecEnvStepReturn` structures [docs/source/api/envs.rst:14-36](). Global configuration is handled via `ManagerBasedRlEnvCfg` [docs/source/api/envs.rst:23-26]().

For details, see [Environment Configuration API](#6.4) and [Task Registry API](#6.5).

Sources: [docs/source/api/envs.rst:1-37](), [src/mjlab/envs/manager_based_rl_env.py:16-40]()

## Data Structures and Utilities

### Space Definitions
To avoid heavy dependencies on `gymnasium` in core simulation code, `mjlab` provides lightweight `Space` classes for defining observation and action shapes [src/mjlab/utils/spaces.py:1-5]().

| Class | Description | Source |
|-------|-------------|--------|
| `Space` | Base class for shape and dtype | [src/mjlab/utils/spaces.py:17-21]() |
| `Box` | Continuous space with bounds | [src/mjlab/utils/spaces.py:25-30]() |
| `Dict` | Container for named subspaces | [src/mjlab/utils/spaces.py:33-37]() |

The `batch_space` function is used to prepend environment dimensions to these spaces for vectorized operation [src/mjlab/utils/spaces.py:51-87]().

Sources: [src/mjlab/utils/spaces.py:1-87]()

### Video Recording
The `VideoRecorder` wrapper provides an integrated way to capture MP4 videos of agent behavior, supporting both `step_trigger` and `episode_trigger` [src/mjlab/utils/wrappers/video_recorder.py:16-41]().

```mermaid
graph LR
    Env["mjlab.envs.ManagerBasedRlEnv"] --> Wrapper["mjlab.utils.wrappers.VideoRecorder"]
    Wrapper --> Trigger{"TriggerFired?"}
    Trigger -- "Yes" --> Record["_record_frame()"]
    Record --> Media["mediapy.write_video()"]
```

**Video Recording Flow**: The `VideoRecorder` intercepts `step()` calls to buffer frames and write videos using `mediapy` [src/mjlab/utils/wrappers/video_recorder.py:85-135](). It points `mediapy` at a bundled `imageio-ffmpeg` binary for consistency [src/mjlab/__init__.py:65-70]().

Sources: [src/mjlab/utils/wrappers/video_recorder.py:1-194](), [src/mjlab/__init__.py:65-70](), [tests/test_video_recorder.py:29-55]()

## Specialized Systems

- **[Sensor API](#6.10)**: Reference for `ContactSensor`, `RayCastSensor`, `CameraSensor`, and `BuiltinSensor` [docs/source/api/sensor.rst:11-28]().
- **[Terrain API](#6.8)**: Documentation for `TerrainGenerator` and procedural terrain configuration [docs/source/api/index.rst:16]().
- **[Events and MDP API](#6.9)**: API for reset functions, randomization, and reward terms [docs/source/api/index.rst:17]().
- **[Viewer API](#6.7)**: Reference for `ViserPlayViewer` and interactive debugging tools [docs/source/api/index.rst:18]().
- **[Training and Execution API](#6.6)**: Documentation for CLI arguments via `TYRO_FLAGS` and runner interfaces [src/mjlab/__init__.py:22-33]().

Sources: [docs/source/api/index.rst:6-20](), [src/mjlab/__init__.py:22-33]()

---

