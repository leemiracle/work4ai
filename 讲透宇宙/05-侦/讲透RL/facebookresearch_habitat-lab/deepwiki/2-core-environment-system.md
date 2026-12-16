<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/habitat-lab · page 2 Core Environment System · fetched 2026-11-13 -->

# Core Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [habitat-baselines/habitat_baselines/common/obs_transformers.py](habitat-baselines/habitat_baselines/common/obs_transformers.py)
- [habitat-baselines/habitat_baselines/rl/ddppo/data_generation/create_gibson_large_dataset.py](habitat-baselines/habitat_baselines/rl/ddppo/data_generation/create_gibson_large_dataset.py)
- [habitat-lab/habitat/articulated_agent_controllers/humanoid_rearrange_controller.py](habitat-lab/habitat/articulated_agent_controllers/humanoid_rearrange_controller.py)
- [habitat-lab/habitat/config/default.py](habitat-lab/habitat/config/default.py)
- [habitat-lab/habitat/config/read_write.py](habitat-lab/habitat/config/read_write.py)
- [habitat-lab/habitat/core/batch_rendering/env_batch_renderer.py](habitat-lab/habitat/core/batch_rendering/env_batch_renderer.py)
- [habitat-lab/habitat/core/simulator.py](habitat-lab/habitat/core/simulator.py)
- [habitat-lab/habitat/tasks/nav/shortest_path_follower.py](habitat-lab/habitat/tasks/nav/shortest_path_follower.py)
- [test/test_baseline_trainers.py](test/test_baseline_trainers.py)
- [test/test_habitat_env.py](test/test_habitat_env.py)

</details>



The Core Environment System provides the foundational architecture for running, managing, and interacting with simulations in Habitat-Lab. It coordinates the simulator backend, task definitions, observation suites, parallel execution loops, and configuration management to offer a unified interface for embodied AI research.

This page serves as a high-level overview. For deep technical details, refer to the child pages:
- [Habitat Env](#2.1) — Detailed explanation of `habitat.Env`, `RLEnv`, `EmbodiedTask`, episode iteration and the Gym wrapper.
- [Vector Environments](#2.2) — Parallel environments (`VectorEnv`, `ThreadedVectorEnv`) and batch rendering (`EnvBatchRenderer`) for efficient training.
- [Sensors and Observations](#2.3) — The sensor system, `SensorSuite`, observation spaces, noise models and lab sensors.
- [Configuration System](#2.4) — Hydra/OmegaConf structured configs, `get_config`, `read_write`, config directory layout and `CONFIG_KEYS`.

---

## Architecture Overview

The environment system acts as the core orchestrator binding simulation states, agent actions, observation spaces, and experiment configurations together.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Env["habitat.core.env.Env"]
        RLEnv["habitat.core.env.RLEnv"]
        VectorEnv["habitat.core.vector_env.VectorEnv"]
        Simulator["habitat.core.simulator.Simulator"]
        SensorSuite["habitat.core.simulator.SensorSuite"]
    end

    subgraph "Natural Language Space"
        CoreEnv["Core Environment"]
        RLInterface["Reinforcement Learning Wrapper"]
        ParallelExec["Parallel Vector Environment"]
        SimBackend["Simulation Backend"]
        ObsManager["Observation Suite"]
    end

    CoreEnv --> Env
    RLInterface --> RLEnv
    ParallelExec --> VectorEnv
    SimBackend --> Simulator
    ObsManager --> SensorSuite

    Env --> Simulator
    Env --> SensorSuite
    RLEnv --> Env
    VectorEnv --> Env

    style Env fill:#ddd,stroke:#333,stroke-width:2px
    style RLEnv fill:#ddd,stroke:#333,stroke-width:2px
    style VectorEnv fill:#ddd,stroke:#333,stroke-width:2px
```
Sources: [test/test_habitat_env.py:35-52](), [habitat-lab/habitat/core/simulator.py:74-112]()

---

## 2.1 Habitat Env

The core environment abstraction is embodied by `habitat.Env` and its reinforcement learning extension `habitat.RLEnv`. These classes manage the lifecycle of episodes loaded from a dataset, interact with the underlying simulator backend, process actions through `EmbodiedTask`, and expose standard step and reset interfaces [test/test_habitat_env.py:35-52](). Additionally, Gymnasium wrappers (`HabGymWrapper`) allow seamless integration with standard RL libraries [test/test_habitat_env.py:23-24]().

For detailed information on environment initialization, episode iteration, task execution, and Gym wrappers, see [Habitat Env](#2.1).

Sources: [test/test_habitat_env.py:23-52](), [test/test_habitat_env.py:206-242]()

---

## 2.2 Vector Environments

To accelerate reinforcement learning training, Habitat-Lab supports parallel environment execution through `VectorEnv` (process-based) and `ThreadedVectorEnv` (thread-based) [test/test_habitat_env.py:98-187](). These classes execute multiple environment instances concurrently and aggregate their observations, rewards, and termination flags. Furthermore, `EnvBatchRenderer` optimizes rendering across multiple environments by pre-loading composite assets and batching rendering commands [habitat-lab/habitat/core/batch_rendering/env_batch_renderer.py:37-49]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        VecEnv["habitat.core.vector_env.VectorEnv"]
        ThreadEnv["habitat.core.vector_env.ThreadedVectorEnv"]
        BatchRend["habitat.core.batch_rendering.env_batch_renderer.EnvBatchRenderer"]
    end

    subgraph "Natural Language Space"
        ProcessParallel["Process-Based Vectorized Environment"]
        ThreadParallel["Thread-Based Vectorized Environment"]
        OptimizedBatchRenderer["Optimized Batch Renderer"]
    end

    ProcessParallel --> VecEnv
    ThreadParallel --> ThreadEnv
    OptimizedBatchRenderer --> BatchRend

    VecEnv --> BatchRend

    style VecEnv fill:#ddd,stroke:#333,stroke-width:2px
    style ThreadEnv fill:#ddd,stroke:#333,stroke-width:2px
    style BatchRend fill:#ddd,stroke:#333,stroke-width:2px
```
Sources: [test/test_habitat_env.py:98-187](), [habitat-lab/habitat/core/batch_rendering/env_batch_renderer.py:37-49]()

For comprehensive details on parallel execution methods, start start methods (`forkserver`, `spawn`), and batch rendering pipelines, see [Vector Environments](#2.2).

---

## 2.3 Sensors and Observations

Observations are collected via the sensor framework centered around `Sensor`, `SensorSuite`, and specialized classes like `RGBSensor`, `DepthSensor`, and `SemanticSensor` [habitat-lab/habitat/core/simulator.py:74-194](). The `SensorSuite` aggregates outputs from multiple sensors into a unified observation dictionary conforming to defined `gym.Space` observation spaces.

For details on custom lab sensors, observation spaces, and noise models, see [Sensors and Observations](#2.3).

Sources: [habitat-lab/habitat/core/simulator.py:74-194]()

---

## 2.4 Configuration System

Habitat-Lab utilizes Hydra and OmegaConf structured configurations to manage hierarchical experiment setups [habitat-lab/habitat/config/default.py:13-21](). The configuration entry point `get_config()` combines YAML files and runtime overrides, while `read_write()` provides temporary context managers to modify frozen configuration nodes [habitat-lab/habitat/config/default.py:115-140](), [habitat-lab/habitat/config/read_write.py:12-29]().

For detailed documentation on configuration keys, structured config classes, and directory layouts, see [Configuration System](#2.4).

Sources: [habitat-lab/habitat/config/default.py:115-140](), [habitat-lab/habitat/config/read_write.py:12-29]()

---

