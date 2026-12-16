<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-vla · page 5 Environment System · fetched 2026-11-22 -->

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_vla/envs/action_executor.py](src/verl_vla/envs/action_executor.py)
- [src/verl_vla/envs/base.py](src/verl_vla/envs/base.py)
- [src/verl_vla/train_cluster/env_loop.py](src/verl_vla/train_cluster/env_loop.py)
- [src/verl_vla/workers/config/rollout.py](src/verl_vla/workers/config/rollout.py)
- [src/verl_vla/workers/env/config.py](src/verl_vla/workers/env/config.py)
- [src/verl_vla/workers/env/env_worker.py](src/verl_vla/workers/env/env_worker.py)
- [src/verl_vla/workers/rollout/hf_rollout.py](src/verl_vla/workers/rollout/hf_rollout.py)
- [src/verl_vla/workflows/config/env/env.yaml](src/verl_vla/workflows/config/env/env.yaml)
- [src/verl_vla/workflows/config/rollout/rollout.yaml](src/verl_vla/workflows/config/rollout/rollout.yaml)
- [tests/envs/test_action_executor.py](tests/envs/test_action_executor.py)
- [tests/envs/test_base_env_teleop_recording.py](tests/envs/test_base_env_teleop_recording.py)
- [tests/envs/test_recorder_mode.py](tests/envs/test_recorder_mode.py)

</details>



The Environment System in `verl-vla` provides a unified abstraction layer for interacting with robot simulators and physical hardware. It treats backends as interchangeable components, ensuring that higher-level training and data collection workflows (like SAC, SFT, or Teleop) remain decoupled from the specific physics engine or robot API being used.

### System Overview

The system is built on a hierarchical architecture where `BaseEnv` serves as the primary integration boundary. It wraps simulator-specific logic to provide standardized features such as action chunking, teleoperation intervention, and demonstration recording.

#### Key Components
*   **BaseEnv**: An abstract interface extending `gym.Env` that manages the lifecycle of environment steps, including action chunking and recording logic [src/verl_vla/envs/base.py:39-69]().
*   **ActionExecutor**: Manages the temporal execution of action chunks, supporting both `SerialActionExecutor` for blocking execution and `AsyncActionExecutor` for continuous background execution with replanning [src/verl_vla/envs/action_executor.py:125-220]().
*   **EnvWorker**: A Ray-managed worker class that encapsulates environment instances and handles distributed communication via `DataProto` [src/verl_vla/workers/env/env_worker.py:114-118]().
*   **EnvManager**: A process isolation layer that runs the simulator in a separate subprocess to prevent memory leaks or crashes from affecting the main training process [src/verl_vla/workers/env/env_manager.py:151-170]().
*   **Simulator Backends**: Specialized implementations for LIBERO, Isaac Lab Arena, and real-world robots (Piper) [src/verl_vla/workers/env/config.py:34-52]().

### Environment Architecture

The following diagram illustrates how natural language concepts for robot interaction map to specific code entities within the environment system.

**Entity Mapping: Interaction Space to Code Space**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Robot Task"]
        B["Human Intervention"]
        C["Action Chunking"]
        D["Demo Recording"]
        E["Temporal Upsampling"]
    end

    subgraph "Code Entity Space"
        A1["BaseEnv.env_step"]
        B1["TeleopController"]
        C1["BaseEnv.step(action_chunk)"]
        D1["MultiRecorder"]
        E1["ActionInterpolationConfig"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1

    A1 -->|"Publishes"| B1
    C1 -->|"Delegates to"| C2["ActionExecutor"]
    C2 -->|"Iterates"| A1
    A1 -->|"Triggers"| D1
```
*Sources: [src/verl_vla/envs/base.py:39-69](), [src/verl_vla/envs/base.py:98-115](), [src/verl_vla/envs/action_executor.py:31-40]()*

### Execution Flow

The `BaseEnv` handles the complexity of mapping high-level policy outputs (often predicted in chunks) to low-level simulator steps. It utilizes an `ActionExecutor` to handle the timing and interpolation of these chunks.

**Component Interaction Diagram**
```mermaid
sequenceDiagram
    participant W as EnvWorker
    participant M as EnvManager
    participant B as BaseEnv (Subclass)
    participant AE as ActionExecutor
    participant R as MultiRecorder

    W->>M: start_simulator()
    M->>B: env_init()
    W->>M: step(action_chunk)
    M->>B: step(action_chunk)
    B->>AE: exchange(action_chunk)
    loop for step in chunk
        AE->>B: _execute_action_step(action)
        B->>B: mask_step(action)
        B->>B: apply_teleop_action()
        B->>B: env_step()
        B->>R: record_once()
    end
    AE->>B: return execution_slice
    B->>M: return step_results
    M->>W: DataProto(obs, rewards, ...)
```
*Sources: [src/verl_vla/workers/env/env_manager.py:177-205](), [src/verl_vla/envs/base.py:98-115](), [src/verl_vla/envs/action_executor.py:143-168](), [src/verl_vla/workers/env/env_worker.py:76-111]()*

### Core Modules

| Class | Responsibility | Key Methods |
| :--- | :--- | :--- |
| `BaseEnv` | Abstract interface for all robot/sim backends. | `step`, `reset`, `env_step`, `env_reset` |
| `ActionExecutor` | Logic for consuming action chunks over time. | `exchange`, `reset`, `_prepare` |
| `EnvWorker` | Ray worker for distributed rollouts. | `init_worker`, `reset_env`, `env_interact_step` |
| `EnvManager` | Subprocess management and NUMA affinity. | `start_simulator`, `set_process_numa_affinity` |
| `MultiRecorder` | Multiplexes data to various storage backends. | `record_once`, `save_episode` |

*Sources: [src/verl_vla/envs/base.py:39-69](), [src/verl_vla/envs/action_executor.py:102-124](), [src/verl_vla/workers/env/env_worker.py:114-118](), [src/verl_vla/workers/env/env_manager.py:151-170]()*

### Performance and Pacing
For real-time teleoperation or consistent simulation, the system includes a `pace_calls` decorator. This ensures that the `mask_step` function maintains a stable frequency (e.g., 30Hz) as defined by the `target_step_hz` configuration [src/verl_vla/envs/base.py:81](). If the simulator cannot maintain this rate, the system logs performance warnings via the `rate_limiter` utility [src/verl_vla/utils/envs/rate_limiter.py:95-106]().

---

### Child Pages

For detailed information on specific subsystems, refer to the following pages:

*   **[BaseEnv and Environment Workers](#5.1)**: Details the abstract interface, action chunking (Serial vs. Async), subprocess isolation via `EnvManager`, and NUMA affinity management for high-performance rollouts.
*   **[Simulator Backends](#5.2)**: Comprehensive guide to the supported backends: **LIBERO** (MuJoCo manipulation), **Isaac Lab Arena** (Humanoid/G1), and **Piper** (Real-world ROS 2 robot).
*   **[Recording System](#5.3)**: Overview of the recording infrastructure, including `LeRobotDatasetRecorder` for training data and `VideoRecorder` for visualization.

*Sources: [src/verl_vla/envs/base.py:1-69](), [src/verl_vla/workers/env/env_worker.py:1-118](), [src/verl_vla/workers/env/env_manager.py:1-170](), [src/verl_vla/envs/action_executor.py:1-73]()*

---

