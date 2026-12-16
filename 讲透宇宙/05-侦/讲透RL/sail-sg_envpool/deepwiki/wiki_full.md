# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [benchmark/README.md](benchmark/README.md)
- [benchmark/atari_wrappers.py](benchmark/atari_wrappers.py)
- [benchmark/requirements.txt](benchmark/requirements.txt)
- [benchmark/test_envpool.py](benchmark/test_envpool.py)
- [benchmark/test_gym.py](benchmark/test_gym.py)
- [demo/envpool_demo_ant.ipynb](demo/envpool_demo_ant.ipynb)
- [demo/envpool_demo_breakout.ipynb](demo/envpool_demo_breakout.ipynb)
- [demo/envpool_demo_halfcheetah.ipynb](demo/envpool_demo_halfcheetah.ipynb)
- [demo/envpool_demo_pong.ipynb](demo/envpool_demo_pong.ipynb)
- [docs/content/benchmark.rst](docs/content/benchmark.rst)
- [docs/content/new_env.rst](docs/content/new_env.rst)
- [docs/index.rst](docs/index.rst)
- [docs/spelling_wordlist.txt](docs/spelling_wordlist.txt)
- [envpool/BUILD](envpool/BUILD)
- [envpool/__init__.py](envpool/__init__.py)
- [envpool/entry.py](envpool/entry.py)
- [setup.cfg](setup.cfg)

</details>



**EnvPool** is a C++-based high-performance parallel environment execution engine (vectorized environment) for general Reinforcement Learning (RL) environments [setup.cfg:6](). By leveraging a native C++ thread pool and efficient data movement via `pybind11`, it achieves throughputs of ~1M raw FPS for Atari games and ~3M raw FPS for MuJoCo on high-end hardware [README.md:9]().

## Purpose and Key Features

EnvPool addresses the performance bottleneck in RL training—often caused by Python's Global Interpreter Lock (GIL) and the overhead of `multiprocessing`—by moving environment orchestration into C++.

*   **High Performance**: Up to 20x throughput compared to Python subprocess-based vector environments [README.md:42-43]().
*   **Broad Compatibility**: Native support for `gymnasium` and DeepMind `dm_env` APIs [README.md:36]().
*   **Flexible Execution**: Supports both synchronous and asynchronous execution modes [README.md:38]().
*   **Hardware Support**: Multi-platform support for Linux, macOS, and Windows [README.md:34]().
*   **XLA/JAX Integration**: Optimized interface for JIT-compiled environment stepping [README.md:45]().

```mermaid
graph TD
    subgraph "Python Interface"
        User["User Script"] -- "make()" --> Registry["envpool.registration"]
        Registry -- "returns" --> PoolProxy["EnvPool Interface (Gym/DM/Gymnasium)"]
    end

    subgraph "C++ Core Space"
        PoolProxy -- "pybind11" --> PyEnvPool["envpool::PyEnvPool"]
        PyEnvPool -- "owns" --> AsyncEnvPool["envpool::AsyncEnvPool"]
        AsyncEnvPool -- "manages" --> ThreadPool["envpool::ThreadPool"]
        ThreadPool -- "executes" --> EnvInstance["envpool::Env Instance"]
    end

    subgraph "Environment Backend"
        EnvInstance -- "wraps" --> ALE["ALE (Atari)"]
        EnvInstance -- "wraps" --> MuJoCo["MuJoCo Physics"]
        EnvInstance -- "wraps" --> Box2D["Box2D"]
    end
```

Sources: [README.md:9-53](), [envpool/__init__.py:24-38](), [setup.cfg:2-6]()

## Navigation

This wiki is organized into the following sections:

*   **[Getting Started](#1.1)**: Installation via PyPI and basic usage of `envpool.make`, `make_gym`, and `make_gymnasium` [envpool/__init__.py:30-38]().
*   **[Performance and Benchmarks](#1.2)**: Detailed throughput comparisons across hardware (e.g., DGX-A100) and resource configurations [README.md:42-43]().
*   **[Usage Examples](#1.3)**: Integration guides for CleanRL, Stable-Baselines3, Tianshou, and Acme [README.md:46-51]().
*   **[Architecture](#2)**: Deep dive into the `AsyncEnvPool` threading model and C++ abstractions [docs/content/new_env.rst:70-71]().
*   **[Environment Types](#3)**: Documentation for the 20+ supported environment families including Atari, MuJoCo, and ViZDoom [envpool/entry.py:16-36]().
*   **[Development Guide](#4)**: Instructions for building from source using Bazel and adding new C++ environments [docs/content/new_env.rst:1-60]().

## Supported Environments

EnvPool supports a wide range of tasks, registered through a central entry point [envpool/entry.py:1-36]().

| Category | Key Environments | Implementation Pointers |
| :--- | :--- | :--- |
| **Arcade** | Atari 2600 (Pong, Breakout) | `envpool/atari` [envpool/entry.py:16]() |
| **Physics** | MuJoCo, DMC, Box2D | `envpool/mujoco`, `envpool/box2d` [envpool/entry.py:17,25-32]() |
| **Gridworlds** | Minigrid, MarlGrid, Jumanji | `envpool/minigrid`, `envpool/jumanji` [envpool/entry.py:22,24]() |
| **Robotics** | MetaWorld, MyoSuite, Robotics | `envpool/mujoco/metaworld`, `envpool/mujoco/myosuite` [envpool/entry.py:28,30]() |
| **Logic/Games** | PGX, Craftax, GFootball | `envpool/pgx`, `envpool/craftax`, `envpool/gfootball` [envpool/entry.py:19-20,33]() |

Sources: [README.md:11-30](), [envpool/entry.py:16-36](), [envpool/BUILD:30-57]()

## High-Level Execution Flow

EnvPool bridges the gap between Python's dynamic API and C++'s static performance. The `EnvSpec` defines the data layout, while `AsyncEnvPool` handles the concurrent execution of steps.

```mermaid
sequenceDiagram
    participant P as Python (RL Agent)
    participant B as Pybind11 Layer
    participant A as AsyncEnvPool (C++)
    participant T as ThreadPool / Envs

    P->>B: env.step(actions)
    B->>A: Send actions to ActionBufferQueue
    A->>T: Dispatch tasks to workers
    T->>T: C++ Env::Step() execution
    T->>A: Push results to StateBufferQueue
    A->>B: Synchronize/Collect batch
    B->>P: Return (obs, reward, done, info)
```

Sources: [docs/content/new_env.rst:70-103](), [envpool/python/protocol.py:24-29](), [envpool/__init__.py:24-29]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/envpool_demo_ant.ipynb](demo/envpool_demo_ant.ipynb)
- [demo/envpool_demo_breakout.ipynb](demo/envpool_demo_breakout.ipynb)
- [demo/envpool_demo_halfcheetah.ipynb](demo/envpool_demo_halfcheetah.ipynb)
- [demo/envpool_demo_pong.ipynb](demo/envpool_demo_pong.ipynb)
- [docs/content/new_env.rst](docs/content/new_env.rst)
- [docs/index.rst](docs/index.rst)
- [docs/spelling_wordlist.txt](docs/spelling_wordlist.txt)
- [envpool/BUILD](envpool/BUILD)
- [envpool/__init__.py](envpool/__init__.py)
- [envpool/entry.py](envpool/entry.py)
- [envpool/python/env_spec.py](envpool/python/env_spec.py)
- [examples/env_step.py](examples/env_step.py)
- [examples/list_all_envs.py](examples/list_all_envs.py)
- [setup.cfg](setup.cfg)

</details>



**EnvPool** is a C++-based batched environment pool designed for high-performance Reinforcement Learning (RL) simulation. It leverages a C++ thread pool and `pybind11` to achieve massive throughput—up to 1M FPS for Atari and 3M FPS for MuJoCo—while maintaining compatibility with standard Python RL interfaces like `gymnasium` and `dm_env` [README.md:9-12]().

## Installation

EnvPool is hosted on PyPI and supports Python 3.12 through 3.14 on Linux, macOS, and Windows [setup.cfg:1-20](), [README.md:59-65]().

### Standard Installation
```bash
pip install envpool
```

### Verification
To verify the installation, ensure the version is correctly reported:
```python
import envpool
print(envpool.__version__)
```
[README.md:67-74]()

### Dependencies
EnvPool requires several core libraries to function, including `numpy`, `gymnasium`, `dm-env`, and `optree` [setup.cfg:26-38](). For environments requiring specialized assets (like MuJoCo), it depends on external asset packages such as `envpool-assets-mjlab` [setup.cfg:28-31]().

## Core Usage Concepts

EnvPool manages a "pool" of environments. Unlike standard `gym.make`, which creates a single environment instance, EnvPool's factory functions create a vectorized interface that handles multiple environments simultaneously in C++.

### Listing Available Environments
You can programmatically list all supported environments using `list_all_envs` [envpool/__init__.py:31-48]().

```python
import envpool
envs = envpool.list_all_envs()
print(envs)
```

### Factory Functions
EnvPool provides three primary factory functions to create environment pools, depending on the desired API [envpool/__init__.py:32-35]():

| Function | API Target | Description |
| :--- | :--- | :--- |
| `make_gymnasium` | `gymnasium` | Returns a `GymnasiumEnvPool` instance [envpool/python/protocol.py:28](). |
| `make_gym` | `gym` | Returns a legacy-compatible Gym interface. |
| `make_dm` | `dm_env` | Returns a `DMEnvPool` instance [envpool/python/protocol.py:25](). |
| `make` | Default | General entry point for environment creation. |

### The `envpool.make` Interface
The `make` function requires an `env_id` and allows configuration of the pool size and execution mode [envpool/registration.py:32]().

```python
import envpool

# Create a batched environment pool for CartPole
env = envpool.make(
    "CartPole-v1", 
    env_type="gymnasium", 
    num_envs=100, 
    batch_size=100
)
```

## System Interaction Flow

The following diagram illustrates how the Python factory functions interact with the underlying C++ registration system to produce an `EnvPool` instance.

### Environment Creation Data Flow
```mermaid
graph TD
    subgraph "Python Space"
        User["User Code"] -- "envpool.make(task_id)" --> Entry["envpool.entry"]
        Entry -- "imports" --> Reg["envpool.registration"]
        Reg -- "instantiates" --> Pool["GymnasiumEnvPool / DMEnvPool"]
    end

    subgraph "C++ Space (via pybind11)"
        Reg -- "calls" --> CppReg["REGISTER macro"]
        CppReg -- "creates" --> AsyncEnvPool["AsyncEnvPool"]
        AsyncEnvPool -- "manages" --> Env["Env Instance"]
    end

    Pool -- "batched step/reset" --> AsyncEnvPool
```
**Sources:** [envpool/entry.py:1-36](), [envpool/registration.py:30-38](), [envpool/python/protocol.py:24-29](), [docs/content/new_env.rst:63-103]()

## Environment Specifications

Before creating an environment, you can inspect its requirements using `make_spec` [envpool/__init__.py:36](). This returns an `EnvSpec` object containing the configuration, observation space, and action space definitions [envpool/python/env_spec.py:34-43]().

### Accessing Spec Details
```python
spec = envpool.make_spec("CartPole-v1")
print(spec.observation_space) # Gymnasium-style Box/Discrete
print(spec.config)            # NamedTuple of C++ config values
```
[docs/content/new_env.rst:116-131]()

### Code Entity Mapping: EnvSpec to Gymnasium
The `EnvSpecMixin` class is responsible for transforming internal C++ specifications into user-facing Python API objects.

```mermaid
classDiagram
    class EnvSpecMixin {
        +config: NamedTuple
        +state_array_spec: dict
        +action_array_spec: dict
        +observation_space() gymnasium.Space
        +action_space() gymnasium.Space
    }
    EnvSpecMixin --|> ArraySpec : uses
    EnvSpecMixin ..> gym_spec_transform : calls
    EnvSpecMixin ..> dm_spec_transform : calls

    note for EnvSpecMixin "Defined in [envpool/python/env_spec.py:34-191]()"
```
**Sources:** [envpool/python/env_spec.py:34-191](), [envpool/python/data.py:24-29]()

## Demo Notebooks

EnvPool includes several Jupyter/Colab notebooks to demonstrate high-performance training using libraries like `rl_games`. These demos showcase how to solve environments in minutes:

*   **Pong-v5**: Solvable in ~5 minutes [demo/envpool_demo_pong.ipynb:1-156]().
*   **Breakout-v5**: Solvable in ~15 minutes [demo/envpool_demo_breakout.ipynb:1-150]().
*   **HalfCheetah-v4**: High-throughput MuJoCo demo [demo/envpool_demo_halfcheetah.ipynb:1-154]().
*   **Ant-v4**: Multi-legged locomotion demo [README.md:51]().

### Running a Demo
To run the demos, ensure you have the required training libraries installed:
```bash
pip install rl_games torch
```
Then navigate to the `demo/` directory and launch the notebooks [demo/envpool_demo_pong.ipynb:49-56]().

## Summary of Entry Points

The `envpool` package consolidates all environment registrations in `envpool/entry.py` [envpool/entry.py:16-36](). When you `import envpool`, it triggers the loading of various sub-modules:

*   **Atari**: `envpool.atari.registration` [envpool/entry.py:16]()
*   **MuJoCo**: `envpool.mujoco.gym.registration` [envpool/entry.py:26]()
*   **Classic Control**: `envpool.classic_control.registration` [envpool/entry.py:18]()
*   **Box2D**: `envpool.box2d.registration` [envpool/entry.py:17]()

**Sources:** [envpool/__init__.py:23-38](), [envpool/entry.py:1-36](), [setup.cfg:40-58]()

---

# Page: Performance and Benchmarks

# Performance and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [benchmark/README.md](benchmark/README.md)
- [benchmark/atari_wrappers.py](benchmark/atari_wrappers.py)
- [benchmark/requirements.txt](benchmark/requirements.txt)
- [benchmark/test_envpool.py](benchmark/test_envpool.py)
- [benchmark/test_gym.py](benchmark/test_gym.py)
- [docs/content/benchmark.rst](docs/content/benchmark.rst)
- [docs/content/new_env.rst](docs/content/new_env.rst)
- [docs/index.rst](docs/index.rst)
- [docs/spelling_wordlist.txt](docs/spelling_wordlist.txt)
- [envpool/BUILD](envpool/BUILD)
- [envpool/entry.py](envpool/entry.py)

</details>



EnvPool is designed to provide high-throughput reinforcement learning environment simulation by leveraging a C++ backend, a task-oriented thread pool, and efficient data handling via `pybind11`. It achieves significant speedups compared to traditional Python-based vectorization methods by minimizing the overhead of the Python Global Interpreter Lock (GIL) and inter-process communication (IPC) [README.md:9-12]().

## Throughput Overview

EnvPool scales across various hardware configurations, from personal laptops to multi-node DGX systems. It supports three primary execution modes that impact performance:

1.  **Sync Mode**: Standard synchronous execution where the system waits for all environments in a batch to complete their step before returning [README.md:38]().
2.  **Async Mode**: Asynchronous execution where the system returns as soon as a specified `batch_size` of environment results are ready, even if other environments are still processing [benchmark/test_envpool.py:24-27]().
3.  **NUMA+Async Mode**: An optimized asynchronous mode that uses `numactl` to bind execution to specific NUMA (Non-Uniform Memory Access) nodes, reducing memory latency in high-core-count systems [benchmark/test_envpool.py:30-34]().

### Benchmark Results (FPS)

The following tables represent the raw throughput (frames/steps per second) across different hardware, with Atari results multiplied by a `frame_skip` of 4 and MuJoCo by 5 to align with standard RL baselines [docs/content/benchmark.rst:25-26]().

#### Atari (Pong-v5)
| Method | Laptop (12 cores) | Workstation (32 cores) | TPU-VM (96 cores) | DGX-A100 (256 cores) |
| :--- | :--- | :--- | :--- | :--- |
| For-loop | 4,893 | 7,914 | 3,993 | 4,640 |
| Subprocess | 15,863 | 47,699 | 46,910 | 71,943 |
| Sample-Factory | 28,216 | 138,847 | 222,327 | 707,494 |
| **EnvPool (Sync)** | 37,396 | 133,824 | 170,380 | 427,851 |
| **EnvPool (Async)** | **49,439** | **200,428** | 359,559 | 891,286 |
| **EnvPool (NUMA+Async)**| N/A | N/A | **373,169** | **1,069,922** |

#### MuJoCo (Ant-v5)
| Method | Laptop (12 cores) | Workstation (32 cores) | TPU-VM (96 cores) | DGX-A100 (256 cores) |
| :--- | :--- | :--- | :--- | :--- |
| For-loop | 12,861 | 20,298 | 10,474 | 11,569 |
| Subprocess | 36,586 | 105,432 | 87,403 | 163,656 |
| Sample-Factory | 62,510 | 309,264 | 461,515 | 1,573,262 |
| **EnvPool (Sync)** | 66,622 | 380,950 | 296,681 | 949,787 |
| **EnvPool (Async)** | **105,126** | **582,446** | 887,540 | 2,363,864 |
| **EnvPool (NUMA+Async)**| N/A | N/A | **896,830** | **3,134,287** |

**Sources:** [README.md:42-43](), [docs/content/benchmark.rst:31-51](), [benchmark/README.md:30-46]()

## Data Flow and Execution Architecture

EnvPool's performance is derived from its C++ core, which manages a pool of environment instances. Unlike `gym.vector.AsyncVectorEnv` which uses `multiprocessing` [benchmark/test_gym.py:28-32](), EnvPool uses a C++ thread pool to execute environment steps in parallel without Python overhead.

### Execution Logic Diagram

The following diagram illustrates the interaction between the Python interface and the C++ backend during an asynchronous step.

```mermaid
graph TD
    subgraph "Python Space"
        PY_CALL["env.send(actions, env_ids)"]
        PY_RECV["env.recv()"]
    end

    subgraph "C++ Backend (AsyncEnvPool)"
        direction TB
        ACT_Q["ActionBufferQueue"]
        STATE_Q["StateBufferQueue"]
        TP["ThreadPool"]
        ENV_INST["Env Instances (1...N)"]
        
        PY_CALL -->|pybind11| ACT_Q
        ACT_Q --> TP
        TP --> ENV_INST
        ENV_INST -->|Step Result| STATE_Q
        STATE_Q -->|pybind11| PY_RECV
    end

    classDef code font-family:monospace;
    class PY_CALL,PY_RECV,ACT_Q,STATE_Q,TP,ENV_INST code;
```
**Sources:** [envpool/core/async_envpool.h:70-71](), [docs/content/new_env.rst:70-71](), [benchmark/test_envpool.py:101-102]()

## Running Benchmarks

Benchmark scripts are located in the `benchmark/` directory [benchmark/README.md:52]().

### Baseline Benchmarks
To run the `gymnasium.vector` subprocess baseline:
```bash
# Atari Subprocess
python3 test_gym.py --env atari --async_ --num-envs 10 --total-step 20000
# MuJoCo Subprocess
python3 test_gym.py --env mujoco --async_ --num-envs 10 --total-step 50000
```
**Sources:** [benchmark/test_gym.py:93-103](), [benchmark/README.md:65-74]()

### EnvPool Benchmarks
For the best simulation speed in Async mode, it is recommended to set `num_envs` to approximately 2.5 to 3 times the `batch_size` [benchmark/test_envpool.py:24-25]().

**Standard Async Command:**
```bash
python3 test_envpool.py --env atari --num-envs 645 --batch-size 248
```

**NUMA Optimized Command:**
Binding to NUMA nodes prevents cross-node memory access penalties. Use `numactl -s` to find your core count, then run:
```bash
./numa_test.sh 8 python3 test_envpool.py --env atari --num-envs 100 --batch-size 32 --thread-affinity-offset -1
```
*Note: Thread affinity should be disabled (`--thread-affinity-offset -1`) when using NUMA binding [benchmark/test_envpool.py:43-44]().*

**Sources:** [benchmark/test_envpool.py:21-45](), [benchmark/README.md:145-163]()

## Code Entity Mapping

The benchmark performance is a direct result of the C++ implementation of the `AsyncEnvPool` and the environment registration system.

```mermaid
classDiagram
    class EnvPoolInterface {
        <<Python>>
        +send(actions, env_ids)
        +recv()
        +async_reset()
    }
    class AsyncEnvPool {
        <<C++>>
        -ThreadPool thread_pool_
        -StateBufferQueue state_queue_
        +EnqueueAction()
        +DequeueState()
    }
    class EnvSpec {
        <<C++>>
        +DefaultConfig()
        +StateSpec()
        +ActionSpec()
    }
    class Registration {
        <<Python>>
        +make_gym()
        +make_dm()
    }

    EnvPoolInterface ..> AsyncEnvPool : pybind11 bindings
    Registration --> EnvSpec : initializes
    AsyncEnvPool --> EnvSpec : uses for buffer allocation
```
**Sources:** [envpool/core/async_envpool.h:70-71](), [docs/content/new_env.rst:83-103](), [envpool/entry.py:16-36](), [benchmark/test_envpool.py:93-102]()

## Hardware Considerations

*   **DGX-A100 (256 cores)**: Best performance achieved with `batch_size 248` and `num_envs 645` [benchmark/test_envpool.py:27]().
*   **TPU-VM (96 cores)**: Best performance achieved with `batch_size 96` and `num_envs 288` [benchmark/test_envpool.py:28]().
*   **Low Resource (12 cores)**: EnvPool typically provides ~3x throughput over subprocess-based vector environments even on limited hardware [README.md:43]().

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [envpool/core/BUILD](envpool/core/BUILD)
- [envpool/core/cuda_driver.h](envpool/core/cuda_driver.h)
- [envpool/core/xla.h](envpool/core/xla.h)
- [envpool/core/xla_template.h](envpool/core/xla_template.h)
- [envpool/minigrid/minigrid_xla_test.py](envpool/minigrid/minigrid_xla_test.py)
- [envpool/python/xla_template.py](envpool/python/xla_template.py)
- [examples/acme_examples/helpers.py](examples/acme_examples/helpers.py)
- [examples/cleanrl_examples/.gitignore](examples/cleanrl_examples/.gitignore)
- [examples/cleanrl_examples/ppo_atari_envpool.py](examples/cleanrl_examples/ppo_atari_envpool.py)
- [examples/ppo_atari/gae.py](examples/ppo_atari/gae.py)
- [examples/ppo_atari/ppo.py](examples/ppo_atari/ppo.py)
- [examples/sb3_examples/ppo.py](examples/sb3_examples/ppo.py)
- [examples/tianshou_examples/pendulum_ppo.py](examples/tianshou_examples/pendulum_ppo.py)
- [examples/xla_step.py](examples/xla_step.py)

</details>



This page provides technical details on integrating **EnvPool** with popular Reinforcement Learning (RL) frameworks and utilizing the high-performance **XLA/JAX** interface for compiled environment stepping.

## Framework Integrations

EnvPool is designed to be a drop-in replacement for standard vector environments in major RL libraries.

### CleanRL (PPO)
The integration with CleanRL demonstrates how EnvPool's synchronous API can be used to significantly accelerate Atari training. Unlike standard `gym.vector`, EnvPool handles the parallelization in C++, reducing Python overhead.

*   **Data Flow**: The script uses `envpool.make` to create a vectorized environment with `num_envs`. Actions are sent as a single NumPy array, and observations, rewards, and termination flags are returned as batched arrays.
*   **Key Components**:
    *   `RecordEpisodeStatistics`: A wrapper to track episodic returns across the pool `[examples/cleanrl_examples/ppo_atari_envpool.py:214-235]()`.
    *   **Environment Creation**: The `envpool.make` call specifies `env_type="gymnasium"` to ensure compatibility with modern Gymnasium-based agents `[examples/cleanrl_examples/ppo_atari_envpool.py:36-37]()`.

**CleanRL Integration Diagram**
```mermaid
graph TD
    subgraph "Python Space"
        A["ppo_atari_envpool.py"] -- "envpool.make()" --> B["EnvPool Object"]
        A -- "env.step(actions)" --> B
        B -- "obs, rew, term, trunc, info" --> A
    end
    subgraph "C++ Space (EnvPool Core)"
        B -- "Batched Action Buffer" --> C["AsyncEnvPool"]
        C -- "Task Distribution" --> D["Env Thread Pool"]
        D -- "Zero-copy Results" --> B
    end
```
Sources: `[examples/cleanrl_examples/ppo_atari_envpool.py:1-235]()`, `[envpool/core/async_envpool.h:196-207]()`.

### Stable-Baselines3 (SB3)
Stable-Baselines3 requires a `VecEnv` interface. Since EnvPool follows a slightly different batching protocol, a `VecAdapter` is used to bridge the two.

*   **Implementation**: The `VecAdapter` `[examples/sb3_examples/ppo.py:48-61]()` wraps the EnvPool object and implements the `step_wait`, `step_async`, and `reset` methods required by SB3's `VecEnv` base class.
*   **Info Handling**: EnvPool returns information as a dictionary of batched arrays (e.g., `{"lives": array([5, 5, ...])}`). The adapter converts this into SB3's expected list-of-dicts format `[examples/sb3_examples/ppo.py:63-75]()`.
*   **Auto-Reset**: SB3 expects environments to automatically reset on termination. The adapter manually triggers `venv.reset(np.array([i]))` for specific environment IDs that have finished their episode `[examples/sb3_examples/ppo.py:93-104]()`.

Sources: `[examples/sb3_examples/ppo.py:1-198]()`.

### Acme (DeepMind)
For DeepMind's Acme, EnvPool provides a `dm_env` compatible interface.

*   **Batched TimeSteps**: Acme usually expects single `TimeStep` objects. When using EnvPool, a specialized `TimeStep` class is used that handles vectorized `step_type` arrays `[examples/acme_examples/helpers.py:52-58]()`.
*   **Replay Buffers**: The `BatchSequenceAdder` `[examples/acme_examples/helpers.py:60-98]()` is implemented to ensure that trajectories collected from the pool preserve both the batch dimension (number of environments) and the time dimension.

Sources: `[examples/acme_examples/helpers.py:1-195]()`.

---

## XLA and JAX Interface

EnvPool provides a native XLA interface, allowing JAX-jitted functions to step the environment directly without returning control to Python. This is critical for end-to-end GPU/TPU training pipelines.

### Technical Implementation
The XLA integration is facilitated by the `xla_ffi` (Foreign Function Interface).

1.  **Handle Management**: The C++ side creates a `CustomCall` structure that resolves a `handle` (a pointer to the `AsyncEnvPool` instance) passed from JAX `[envpool/core/xla_template.h:48-67]()`.
2.  **Buffer Mapping**: `CpuExecute` and `GpuExecute` functions map XLA input/output buffers to EnvPool's `Array` types `[envpool/core/xla_template.h:110-153]()`.
3.  **Python Registration**: The `make_xla` function in Python registers these C++ functions as FFI targets that JAX can call `[envpool/python/xla_template.py:87-110]()`.

### Usage Example
A typical JAX-jitted step function looks like this:

```python
env = envpool.make("Ant-v4", env_type="gymnasium", num_envs=8)
handle, recv, send, step = env.xla()

@jax.jit
def run_step(handle, actions):
    # This call happens entirely within XLA
    return step(handle, actions)
```

**XLA Data Flow Diagram**
```mermaid
graph LR
    subgraph "JAX / XLA Runtime"
        JIT["@jax.jit Function"] -- "ffi_call" --> FFI["xla::ffi"]
    end
    subgraph "EnvPool C++ FFI Layer"
        FFI -- "ResolveHandle" --> H["AsyncEnvPool Instance"]
        FFI -- "In/Out Buffers" --> X["XlaSend / XlaRecv"]
        X -- "envpool->Send(action)" --> H
    end
    subgraph "Hardware"
        H -- "cuMemcpyDtoHAsync" --> CUDA["GPU Stream"]
    end
```

Sources: `[envpool/core/xla.h:1-192]()`, `[envpool/core/xla_template.h:1-191]()`, `[envpool/python/xla_template.py:1-110]()`, `[envpool/minigrid/minigrid_xla_test.py:38-61]()`.

---

## Utility: Generalized Advantage Estimation (GAE)
EnvPool examples often include a high-performance GAE implementation using `numba` to handle the large batches of data generated by the pool.

*   **Function**: `compute_gae` `[examples/ppo_atari/gae.py:24-54]()`.
*   **Performance**: By using `@njit`, the calculation of advantages and returns across thousands of parallel steps is offloaded from the main Python loop, preventing a bottleneck in the training pipeline.

Sources: `[examples/ppo_atari/gae.py:1-229]()`.

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/content/new_env.rst](docs/content/new_env.rst)
- [docs/index.rst](docs/index.rst)
- [docs/spelling_wordlist.txt](docs/spelling_wordlist.txt)
- [envpool/BUILD](envpool/BUILD)
- [envpool/core/action_buffer_queue_test.cc](envpool/core/action_buffer_queue_test.cc)
- [envpool/core/async_envpool.h](envpool/core/async_envpool.h)
- [envpool/core/state_buffer_queue.h](envpool/core/state_buffer_queue.h)
- [envpool/entry.py](envpool/entry.py)
- [envpool/python/data.py](envpool/python/data.py)
- [envpool/python/dm_envpool.py](envpool/python/dm_envpool.py)
- [envpool/python/envpool.py](envpool/python/envpool.py)
- [envpool/python/protocol.py](envpool/python/protocol.py)
- [setup.py](setup.py)

</details>



This document describes the core architecture of EnvPool, a high-performance parallel environment execution engine for reinforcement learning. It outlines the key components, their relationships, and the execution flow in both synchronous and asynchronous modes.

## Overview

EnvPool's architecture is built around the principle of efficient parallel execution of reinforcement learning environments. It bridges multiple API standards (Gymnasium, dm_env) with a high-performance C++ implementation, enabling significant throughput improvements over traditional Python-based solutions like `subprocess`.

### System Design Map

The following diagram maps high-level system components to their corresponding C++ and Python entities.

```mermaid
graph TD
    subgraph "Python Interface Layer"
        User["User Code"] --> |"envpool.make"| Entry["envpool/entry.py"]
        Entry --> |"registry"| Registration["envpool/registration.py"]
        Registration --> |"mixins"| Mixins["EnvPoolMixin / GymnasiumEnvPoolMixin / DMEnvPoolMixin"]
    end

    subgraph "C++ Core Layer"
        Mixins --> |"pybind11"| PyEnvPool["PyEnvPool (C++ Binding)"]
        PyEnvPool --> |"owns"| AsyncEnvPool["AsyncEnvPool<Env>"]
        AsyncEnvPool --> |"schedules"| ThreadPool["ThreadPool.h"]
        AsyncEnvPool --> |"buffers"| ABQ["ActionBufferQueue"]
        AsyncEnvPool --> |"buffers"| SBQ["StateBufferQueue"]
        AsyncEnvPool --> |"instantiates"| EnvImpl["Env Class (e.g., AtariEnv)"]
    end

    subgraph "Data Entities"
        EnvImpl --> |"defines"| EnvSpec["EnvSpec"]
        EnvSpec --> |"uses"| Array["Array (envpool/core/array.h)"]
    end
```
Sources: [envpool/entry.py:14-36](), [envpool/python/protocol.py:142-223](), [envpool/core/async_envpool.h:42-57](), [envpool/core/env.h:5-6]()

## Core Components

The system is divided into a C++ backend for performance and a Python frontend for usability. For a deep dive into these objects, see [Core Components](#2.1).

### C++ Core
*   **`AsyncEnvPool`**: The central orchestrator that manages environment instances and worker threads. It handles the logic for `Send` and `Recv` operations. [envpool/core/async_envpool.h:42-57]()
*   **`Env` and `EnvSpec`**: Abstract base classes that every environment implementation (like Atari or MuJoCo) must inherit from. `EnvSpec` defines the configuration, state, and action spaces. [envpool/core/env.h:5-6](), [docs/content/new_env.rst:74-103]()
*   **Buffer Queues**: `ActionBufferQueue` and `StateBufferQueue` manage the flow of data between the main thread and worker threads, supporting zero-copy data movement where possible. [envpool/core/async_envpool.h:53-54]()

### Python Interface
*   **Protocols**: `EnvPool` and `EnvSpec` protocols define the expected interface for the C++ classes when exposed to Python. [envpool/python/protocol.py:37-141]()
*   **Mixins**: `GymnasiumEnvPoolMixin` and `DMEnvPoolMixin` provide the necessary glue code to make the C++ backend compatible with standard RL libraries. [envpool/python/dm_envpool.py:29-43]()
*   **Registration**: A central system to map environment strings (e.g., `"Pong-v5"`) to their C++ implementations. [envpool/entry.py:1-36]()

For details on the Python layer, see [Python Interface](#2.2).

## Execution Flow

EnvPool supports two primary execution modes, determined by the `batch_size` and `num_envs` configuration.

### Data Flow Diagram

This diagram illustrates how data moves from Python through the C++ queues to the environment instances.

```mermaid
graph LR
    subgraph "Python Space"
        NP["NumPy Actions"]
    end

    subgraph "C++ AsyncEnvPool"
        NP --> |"Send()"| ABQ["ActionBufferQueue"]
        ABQ --> |"Dequeue"| Worker["Worker Thread"]
        Worker --> |"EnvStep()"| Env["Env Instance"]
        Env --> |"Write State"| SBQ["StateBufferQueue"]
        SBQ --> |"Wait/Recv()"| Result["Batched States"]
    end

    subgraph "Python Return"
        Result --> |"pybind11"| Out["NumPy Observations"]
    end
```
Sources: [envpool/core/async_envpool.h:120-133](), [envpool/core/async_envpool.h:164-182](), [envpool/python/protocol.py:184-191]()

### Synchronous vs. Asynchronous
*   **Synchronous**: Used when `batch_size == num_envs`. The `step` call blocks until all environments have finished their simulation. [envpool/core/async_envpool.h:97]()
*   **Asynchronous**: Used when `batch_size < num_envs`. The user can `send` actions for a subset of environments and `recv` whatever results are ready, maximizing CPU utilization. [README.md:38-42]()

For details on the C++ implementation of these modes, see [C++ Implementation](#2.3).

## XLA Integration

EnvPool provides an XLA interface that allows JAX to interact directly with the C++ environment pool. This bypasses much of the Python overhead during the training loop by treating the environment step as a custom XLA operation. [README.md:45](), [envpool/python/dm_envpool.py:52-60]()

## Performance Design Principles

1.  **Thread Affinity**: EnvPool can bind worker threads to specific CPU cores to avoid context switching and cache misses. [envpool/core/async_envpool.h:134-149]()
2.  **Zero-Copy Buffering**: The `StateBufferQueue` is designed to allow environments to write their observations directly into pre-allocated memory that is then shared with Python as NumPy arrays. [envpool/core/async_envpool.h:101-103]()
3.  **C++ Parallelism**: By moving the environment loop into C++, EnvPool avoids the Python Global Interpreter Lock (GIL) and the overhead of `multiprocessing` IPC. [README.md:9-10]()

---
**Next Steps:**
*   Learn about the C++ base classes in [Core Components](#2.1).
*   Understand the Python wrapper logic in [Python Interface](#2.2).
*   Explore optimization details in [C++ Implementation](#2.3).

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-tidy](.clang-tidy)
- [.gitignore](.gitignore)
- [docs/_static/render_samples/craftax_official_compare.png](docs/_static/render_samples/craftax_official_compare.png)
- [docs/env/craftax.rst](docs/env/craftax.rst)
- [envpool/core/BUILD](envpool/core/BUILD)
- [envpool/core/action_buffer_queue_test.cc](envpool/core/action_buffer_queue_test.cc)
- [envpool/core/array.h](envpool/core/array.h)
- [envpool/core/array_test.cc](envpool/core/array_test.cc)
- [envpool/core/async_envpool.h](envpool/core/async_envpool.h)
- [envpool/core/cuda_driver.h](envpool/core/cuda_driver.h)
- [envpool/core/dict.h](envpool/core/dict.h)
- [envpool/core/env.h](envpool/core/env.h)
- [envpool/core/env_spec.h](envpool/core/env_spec.h)
- [envpool/core/envpool.h](envpool/core/envpool.h)
- [envpool/core/py_envpool.h](envpool/core/py_envpool.h)
- [envpool/core/spec.h](envpool/core/spec.h)
- [envpool/core/state_buffer.h](envpool/core/state_buffer.h)
- [envpool/core/state_buffer_queue.h](envpool/core/state_buffer_queue.h)
- [envpool/core/state_buffer_queue_test.cc](envpool/core/state_buffer_queue_test.cc)
- [envpool/core/state_buffer_test.cc](envpool/core/state_buffer_test.cc)
- [envpool/core/tuple_utils.h](envpool/core/tuple_utils.h)
- [envpool/core/xla.h](envpool/core/xla.h)
- [envpool/core/xla_template.h](envpool/core/xla_template.h)
- [envpool/minigrid/minigrid_xla_test.py](envpool/minigrid/minigrid_xla_test.py)
- [envpool/python/xla_template.py](envpool/python/xla_template.py)
- [envpool/vizdoom/vizdoom_env.h](envpool/vizdoom/vizdoom_env.h)
- [setup.py](setup.py)
- [third_party/clang_tidy/clang_tidy_wrapper.sh](third_party/clang_tidy/clang_tidy_wrapper.sh)

</details>



This page details the fundamental building blocks that make up the EnvPool system architecture. It covers the core C++ components that enable high-performance parallel environment execution, from low-level memory abstractions to the XLA integration layer.

## Overview

EnvPool achieves its performance through a carefully designed system of core components that work together to enable efficient parallel environment execution. These components handle environment management, thread coordination, and optimized data transfer.

### Component Relationship Diagram
The following diagram illustrates how core C++ classes interact to process environment steps.

```mermaid
graph TD
    subgraph "Core Components"
        AsyncEnvPool["AsyncEnvPool"] --> |"owns"| EnvInstances["vector&lt;unique_ptr&lt;Env&gt;&gt;"]
        AsyncEnvPool --> |"owns"| ActionQueue["ActionBufferQueue"]
        AsyncEnvPool --> |"owns"| StateQueue["StateBufferQueue"]
        
        Workers["Worker Threads"] --> |"Dequeue()"| ActionQueue
        Workers --> |"EnvStep()"| EnvInstances
        EnvInstances --> |"Allocate()"| StateQueue
        EnvInstances --> |"Write State"| StateQueue
    end
    
    subgraph "Data Entities"
        Array["Array (Memory View)"]
        EnvSpec["EnvSpec (Metadata)"]
    end
```
Sources: [envpool/core/async_envpool.h:42-57](), [envpool/core/env.h:72-91]()

## AsyncEnvPool

The `AsyncEnvPool` class is the central coordinator. It implements the `EnvPool` interface and manages the lifecycle of worker threads and environment instances.

### Key Attributes
- **Thread Management**: Spawns `num_threads_` worker threads that run a continuous loop [envpool/core/async_envpool.h:119-133]().
- **Execution Mode**: Automatically determines if the pool is in synchronous mode based on `batch_size` and `num_envs` [envpool/core/async_envpool.h:97]().
- **Thread Affinity**: Supports binding worker threads to specific CPU cores via `pthread_setaffinity_np` on Linux [envpool/core/async_envpool.h:134-145]().

### Core Functions
| Function | Description |
| :--- | :--- |
| `Send(action)` | Accepts a batch of actions, sets them on the respective `Env` instances, and enqueues them into the `ActionBufferQueue` [envpool/core/async_envpool.h:164-168](). |
| `Recv()` | Blocks until `batch_` number of states are available in the `StateBufferQueue` [envpool/core/async_envpool.h:170-182](). |

Sources: [envpool/core/async_envpool.h:42-182]()

## Env and EnvSpec

The `Env` class is the base abstraction for a single reinforcement learning environment. `EnvSpec` provides the static metadata required to initialize the pool.

### EnvSpec
`EnvSpec` defines the schema for configuration, states, and actions using a dictionary-based system [envpool/core/env_spec.h:49-85]().
- **Common Config**: Includes `num_envs`, `batch_size`, `seed`, and `max_episode_steps` [envpool/core/env_spec.h:26-31]().
- **Common State Spec**: Hardcodes standard RL fields like `reward`, `done`, and `elapsed_step` [envpool/core/env_spec.h:37-43]().

### Env Base Class
The `Env` class template provides the logic for parsing actions from a batch and managing episode steps.
- **`ParseAction()`**: Slices the incoming batch of actions to extract the specific action relevant to this environment instance [envpool/core/env.h:134-182]().
- **`EnvStep()`**: A high-level wrapper that handles the transition: `PreProcess` -> `Step`/`Reset` -> `PostProcess` [envpool/core/env.h:184-194]().

Sources: [envpool/core/env_spec.h:26-85](), [envpool/core/env.h:72-194]()

## Buffer Queues

### ActionBufferQueue
A thread-safe queue for distributing `ActionSlice` structures to worker threads.
- **`EnqueueBulk`**: Allows the `AsyncEnvPool` to push multiple environment IDs into the queue in a single call [envpool/core/async_envpool.h:80]().
- **`Dequeue`**: Used by worker threads to retrieve the next environment that needs a step [envpool/core/async_envpool.h:122]().

### StateBufferQueue
Manages the memory buffers where environment observations and rewards are written.
- **Zero-Copy**: It allocates `WritableSlice` objects that allow `Env` instances to write directly into the memory that will be returned to Python [envpool/core/env.h:184-194]().
- **Wait Mechanism**: The `Wait(batch)` function blocks until the requested number of environments have finished their steps [envpool/core/async_envpool.h:176]().

Sources: [envpool/core/async_envpool.h:53-54](), [envpool/core/state_buffer_queue.h:33-34]()

## Array and Memory Management

The `Array` class is a lightweight wrapper around raw memory, providing NumPy-like slicing and indexing without owning the memory by default.

### Features
- **Shared Ownership**: Uses `std::shared_ptr<char>` to manage memory lifetimes when necessary [envpool/core/array.h:38]().
- **Slicing**: The `Slice(start, end)` function returns a new `Array` view pointing to a sub-region of the original buffer [envpool/core/array.h:122-134]().
- **Indexing**: Supports multi-dimensional indexing via `operator()` [envpool/core/array.h:97-109]().

### TArray and Containers
For complex environments, EnvPool uses `TArray` (a typed version of `Array`) and `Container` (a `unique_ptr` to `TArray`) to handle nested or dynamic data structures [envpool/core/spec.h:127-130]().

Sources: [envpool/core/array.h:30-204](), [envpool/core/spec.h:127-142]()

## XLA Integration Layer

EnvPool provides a high-performance integration with XLA (used by JAX) through custom calls. This allows JAX to "step" the environment as part of a compiled graph.

### Data Flow for XLA
```mermaid
graph LR
    subgraph "XLA/JAX Space"
        XlaBuffer["XLA Device Buffers"]
    end
    
    subgraph "EnvPool XLA Layer"
        XlaSend["XlaSend::Cpu/Gpu"]
        XlaRecv["XlaRecv::Cpu/Gpu"]
    end
    
    XlaBuffer --> |"in"| XlaSend
    XlaSend --> |"AsyncEnvPool::Send"| AsyncPool["AsyncEnvPool"]
    AsyncPool --> |"AsyncEnvPool::Recv"| XlaRecv
    XlaRecv --> |"out"| XlaBuffer
```

### Key Components
- **`XlaSend`**: Converts XLA input buffers into EnvPool `Array` objects and calls `envpool->Send()` [envpool/core/xla.h:117-169]().
- **`XlaRecv`**: Calls `envpool->Recv()` and copies the resulting `Array` data back into XLA output buffers [envpool/core/xla.h:172-192]().
- **`CustomCall`**: A template that handles the boilerplate of XLA FFI, including handle resolution and buffer validation [envpool/core/xla_template.h:48-168]().
- **GPU Support**: On Linux, `GpuExecute` uses the CUDA driver to synchronize streams and copy data between device and host asynchronously [envpool/core/xla_template.h:132-153](), [envpool/core/xla.h:68-82]().

Sources: [envpool/core/xla.h:115-192](), [envpool/core/xla_template.h:48-191]()

---

# Page: Python Interface

# Python Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [docs/_static/render_samples/marlgrid_official_compare.png](docs/_static/render_samples/marlgrid_official_compare.png)
- [docs/content/python_interface.rst](docs/content/python_interface.rst)
- [docs/env/atari.rst](docs/env/atari.rst)
- [docs/env/marlgrid.rst](docs/env/marlgrid.rst)
- [docs/env/vizdoom.rst](docs/env/vizdoom.rst)
- [envpool/atari/registration.py](envpool/atari/registration.py)
- [envpool/classic_control/classic_control_test.py](envpool/classic_control/classic_control_test.py)
- [envpool/highway/highway_official_align_test.py](envpool/highway/highway_official_align_test.py)
- [envpool/marlgrid/BUILD](envpool/marlgrid/BUILD)
- [envpool/marlgrid/marlgrid.h](envpool/marlgrid/marlgrid.h)
- [envpool/marlgrid/marlgrid_test.py](envpool/marlgrid/marlgrid_test.py)
- [envpool/mujoco/dmc/registration.py](envpool/mujoco/dmc/registration.py)
- [envpool/mujoco/gym/registration.py](envpool/mujoco/gym/registration.py)
- [envpool/mujoco/robotics/registration.py](envpool/mujoco/robotics/registration.py)
- [envpool/procgen/registration.py](envpool/procgen/registration.py)
- [envpool/python/BUILD](envpool/python/BUILD)
- [envpool/python/api.py](envpool/python/api.py)
- [envpool/python/data.py](envpool/python/data.py)
- [envpool/python/dm_envpool.py](envpool/python/dm_envpool.py)
- [envpool/python/env_spec.py](envpool/python/env_spec.py)
- [envpool/python/envpool.py](envpool/python/envpool.py)
- [envpool/python/gymnasium_envpool.py](envpool/python/gymnasium_envpool.py)
- [envpool/python/protocol.py](envpool/python/protocol.py)
- [envpool/registration.py](envpool/registration.py)
- [envpool/vizdoom/registration.py](envpool/vizdoom/registration.py)
- [examples/env_step.py](examples/env_step.py)
- [examples/list_all_envs.py](examples/list_all_envs.py)
- [scripts/coverage_summary.py](scripts/coverage_summary.py)
- [scripts/release_installed_wheel_smoke.py](scripts/release_installed_wheel_smoke.py)

</details>



This document details the Python interface for EnvPool, a high-performance parallel environment execution engine. The Python layer acts as a thick wrapper around the C++ backend, providing protocol-based abstractions for `EnvSpec` and `EnvPool`, along with framework-specific mixins for Gymnasium and DeepMind `dm_env`.

## Overview of the Python Interface

EnvPool's Python interface is designed to minimize overhead while providing compatibility with major RL frameworks. It achieves this through a registration system and dynamic class generation using Python metaclasses.

```mermaid
flowchart TB
    subgraph "Python API Layer"
        User["User Code"] --> Make["envpool.make()"]
        Make --> |"queries"| Registry["EnvRegistry"]
        Registry --> |"instantiates"| Meta["EnvPoolMeta / DMEnvPoolMeta"]
        Meta --> |"constructs"| EnvPool["EnvPool Instance"]
        
        EnvPool --> |"inherits"| Mixin["EnvPoolMixin"]
        EnvPool --> |"inherits"| Protocol["Gymnasium/DMEnv Mixin"]
        
        EnvPool --> |"calls"| Pybind["Pybind11 Bindings"]
    end
    
    subgraph "C++ Backend"
        Pybind -->|"executes"| CPPEnvPool["AsyncEnvPool"]
        Pybind -->|"accesses"| CPPEnvSpec["EnvSpec"]
    end
```

Sources: [envpool/registration.py:75-103](), [envpool/python/envpool.py:61-174](), [envpool/python/protocol.py:142-223]()

## Registration System

The `EnvRegistry` class maintains a global mapping of `task_id` to the corresponding C++ implementation classes. When a new environment is added (e.g., Atari, MuJoCo), it must be registered via the `register` function.

### Global Registry
The registry tracks:
1. **Specs**: The C++ `EnvSpec` class and its default configurations [envpool/registration.py:80]().
2. **EnvPools**: The framework-specific Python classes (DM and Gymnasium) [envpool/registration.py:81]().
3. **Assets**: Paths for ROMs, XMLs, and other resources [envpool/registration.py:51-72]().

### Asset Management
EnvPool uses a split asset system to keep the core package small. The `asset_base_path` function resolves where assets like Atari ROMs or MuJoCo XMLs are located, checking local paths, environment variables (`ENVPOOL_ASSETS_PATH`), and external asset packages [envpool/registration.py:64-72]().

Sources: [envpool/registration.py:75-103](), [envpool/atari/registration.py:18-37](), [envpool/mujoco/gym/registration.py:86-96]()

## Core Protocols and Mixins

EnvPool uses Python `Protocols` to define the expected interface for C++ objects exposed via pybind11.

### EnvSpec Protocol
The `EnvSpec` class handles configuration and space definitions. It translates internal C++ specs into `gym.spaces` or `dm_env.specs`.
- `_state_keys` and `_action_keys`: Private C++ attributes listing available data fields [envpool/python/protocol.py:56-61]().
- `observation_space` / `action_space`: Properties that lazily generate framework-specific space objects [envpool/python/protocol.py:85-103]().

### EnvPool Protocol and Mixin
The `EnvPoolMixin` provides the core logic for batching and interaction:
- **`_from`**: Converts Python actions (dicts or arrays) into the flat list of NumPy arrays required by the C++ `_send` method [envpool/python/envpool.py:174-175]().
- **`_infer_players_env_id`**: For multi-player environments, this logic maps actions to specific players within environments [envpool/python/envpool.py:123-149]().
- **`_check_action`**: Validates action dtypes and shapes against the spec before sending to C++ to prevent segmentation faults [envpool/python/envpool.py:151-172]().

Sources: [envpool/python/protocol.py:37-109](), [envpool/python/envpool.py:61-174]()

## Data Conversion Pipeline

EnvPool uses a sophisticated pipeline to transform data between the user-facing API and the internal C++ buffers.

```mermaid
flowchart LR
    subgraph "Action Pipeline (Python to C++)"
        UserAction["User Action (Dict/Array)"] --> Infer["_infer_players_env_id"]
        Infer --> Convert["_from()"]
        Convert --> Check["_check_action()"]
        Check --> Send["_send() (C++ Bind)"]
    end
    
    subgraph "State Pipeline (C++ to Python)"
        Recv["_recv() (C++ Bind)"] --> Raw["List[np.ndarray]"]
        Raw --> Unflatten["optree.tree_unflatten"]
        Unflatten --> API["Gymnasium/DMEnv Return"]
    end
```

### Key Classes in Data Flow
- **`ArraySpec`**: A Python-side representation of C++ array metadata, including `dtype`, `shape`, and `bounds` [envpool/python/protocol.py:110-132]().
- **`dm_structure`**: Utility to handle nested dictionary structures for complex environments like MuJoCo or MARL [envpool/python/dm_envpool.py:76]().

Sources: [envpool/python/envpool.py:123-175](), [envpool/python/dm_envpool.py:76-92](), [envpool/python/protocol.py:110-132]()

## Framework Mixins

EnvPool uses metaclasses (`GymnasiumEnvPoolMeta`, `DMEnvPoolMeta`) to dynamically assemble the final environment class.

### Gymnasium Adapter
The `GymnasiumEnvPoolMixin` (and associated Meta class) implements the `step()` and `reset()` methods according to the Gymnasium API. It handles:
- **Seed Management**: Passing seeds to the C++ backend [envpool/python/gymnasium_envpool.py:42-52]().
- **Return Formatting**: Splitting the internal state into `(obs, reward, terminated, truncated, info)` [envpool/python/gymnasium_envpool.py:80-92]().

### DMEnv Adapter
The `DMEnvPoolMixin` implements the DeepMind `Environment` interface:
- **`TimeStep`**: Wraps rewards, discounts, and observations into the `dm_env.TimeStep` namedtuple [envpool/python/dm_envpool.py:86-92]().
- **Spec Mapping**: Maps `observation_spec()` and `action_spec()` to the C++ `EnvSpec` [envpool/python/dm_envpool.py:32-42]().

Sources: [envpool/python/gymnasium_envpool.py:29-106](), [envpool/python/dm_envpool.py:29-103]()

## Pixel Observation Pipeline

For environments supporting pixel observations (primarily MuJoCo), EnvPool provides a specialized registration path.

1. **`from_pixels`**: When set to `True` in `make()`, the registry resolves a "Pixel" variant of the `EnvSpec` and `EnvPool` classes [envpool/registration.py:108-145]().
2. **`render_mode`**: Supports `rgb_array` and `human`. For `human` mode, the Python layer manages a viewer window via `_show_human_frame` [envpool/registration.py:114-118]().
3. **MuJoCo Windows Support**: The `_requires_windows_glfw_context` method detects if the environment is a MuJoCo variant on Windows and ensures a GLFW context is initialized for rendering [envpool/python/envpool.py:66-80]().

Sources: [envpool/registration.py:105-145](), [envpool/python/envpool.py:66-80](), [envpool/registration.py:170-190]()

---

# Page: C++ Implementation

# C++ Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-tidy](.clang-tidy)
- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/content/cpp_interface.rst](docs/content/cpp_interface.rst)
- [docs/requirements.txt](docs/requirements.txt)
- [envpool/atari/atari_env_test.cc](envpool/atari/atari_env_test.cc)
- [envpool/core/action_buffer_queue_test.cc](envpool/core/action_buffer_queue_test.cc)
- [envpool/core/async_envpool.h](envpool/core/async_envpool.h)
- [envpool/core/dict.h](envpool/core/dict.h)
- [envpool/core/env_spec.h](envpool/core/env_spec.h)
- [envpool/core/py_envpool.h](envpool/core/py_envpool.h)
- [envpool/core/spec.h](envpool/core/spec.h)
- [envpool/core/state_buffer_queue.h](envpool/core/state_buffer_queue.h)
- [envpool/dummy/BUILD](envpool/dummy/BUILD)
- [envpool/dummy/dummy_envpool.h](envpool/dummy/dummy_envpool.h)
- [envpool/dummy/dummy_envpool_test.cc](envpool/dummy/dummy_envpool_test.cc)
- [envpool/dummy/dummy_py_envpool_test.py](envpool/dummy/dummy_py_envpool_test.py)
- [envpool/mujoco/gym/mujoco_gym_envpool_test.cc](envpool/mujoco/gym/mujoco_gym_envpool_test.cc)
- [envpool/utils/BUILD](envpool/utils/BUILD)
- [envpool/utils/image_process.h](envpool/utils/image_process.h)
- [envpool/utils/image_process_test.cc](envpool/utils/image_process_test.cc)
- [setup.py](setup.py)
- [third_party/clang_tidy/clang_tidy_wrapper.sh](third_party/clang_tidy/clang_tidy_wrapper.sh)

</details>



This document details the C++ implementation of EnvPool, focusing on its high-performance parallel environment execution engine, memory management, and threading model. For information about using EnvPool through the Python interface, see [Python Interface](#2.2).

## Overview

EnvPool's C++ core is designed to maximize throughput for reinforcement learning environments by implementing efficient parallel execution with minimal overhead. The implementation uses modern C++ features, lock-free synchronization primitives, and careful memory management to achieve performance that significantly exceeds traditional Python-based environment implementations.

Key design principles include:
- Lock-free communication between threads using custom queues and semaphores [envpool/core/async_envpool.h:37-41]().
- Zero-copy data transfer between C++ and Python via `py::capsule` and shared pointers [envpool/core/py_envpool.h:42-49]().
- Efficient memory reuse through a background buffer pre-allocation system [envpool/core/state_buffer_queue.h:86-104]().
- Thread affinity for improved cache coherence on Linux systems [envpool/core/async_envpool.h:134-149]().
- Asynchronous execution model with batch processing [envpool/core/async_envpool.h:90-133]().

```mermaid
graph TD
    subgraph "Core Implementation"
        AEP["AsyncEnvPool<Env>"] --> |"manages"| workers_["workers_ (std::vector<std::thread>)"]
        AEP --> |"uses"| ABQ["action_buffer_queue_ (ActionBufferQueue)"]
        AEP --> |"uses"| SBQ["state_buffer_queue_ (StateBufferQueue)"]
        
        ABQ --> |"feeds ActionSlice to"| workers_
        workers_ --> |"executes"| ES["Env::EnvStep"]
        ES --> |"produces states to"| SBQ
        
        AEP --> |"instantiates"| envs_["envs_ (std::vector<std::unique_ptr<Env>>)"]
    end
    
    subgraph "Python Bridge"
        PEP["PyEnvPool"] --> |"wraps"| AEP
        PEP <--> |"data conversion"| AD["ArrayToNumpyHelper / NumpyToArray"]
    end
    
    subgraph "Memory Management"
        SB["StateBuffer"] --> |"allocates"| WS["WritableSlice"]
        SBQ --> |"manages"| SB
        A["Array"] --> |"data container"| WS
    end
```

Sources:
- [envpool/core/async_envpool.h:42-57]()
- [envpool/core/py_envpool.h:37-49]()
- [envpool/core/envpool.h:28-51]()

## AsyncEnvPool Design

At the heart of EnvPool's C++ implementation is the `AsyncEnvPool` template class [envpool/core/async_envpool.h:42](). This class manages a thread pool that runs environment instances in parallel and coordinates data flow between the Python layer and C++ environments.

### Core Architecture

```mermaid
classDiagram
    class EnvPool {
        +Spec spec
        +Send(Action action)
        +Recv()
        +Reset(Array env_ids)
    }
    
    class AsyncEnvPool {
        -size_t num_envs_
        -size_t batch_
        -size_t num_threads_
        -bool is_sync_
        -vector~thread~ workers_
        -unique_ptr~ActionBufferQueue~ action_buffer_queue_
        -unique_ptr~StateBufferQueue~ state_buffer_queue_
        -vector~unique_ptr~Env~~ envs_
        +Send(Action action)
        +Recv()
        +Reset(Array env_ids)
    }
    
    EnvPool <|-- AsyncEnvPool : inherits
    AsyncEnvPool --> "1" ActionBufferQueue : uses
    AsyncEnvPool --> "1" StateBufferQueue : uses
    AsyncEnvPool --> "*" Env : manages
```

Sources:
- [envpool/core/async_envpool.h:42-191]()
- [envpool/core/envpool.h:28-51]()

The `AsyncEnvPool` template is instantiated with a specific environment type (e.g., `AtariEnv` or `MujocoEnv`). Its constructor initializes:

1. **Environment Instances**: Created in parallel using a temporary `ThreadPool` to speed up startup [envpool/core/async_envpool.h:105-115]().
2. **Worker Threads**: Permanent threads that pull actions from the `action_buffer_queue_` and step the environments [envpool/core/async_envpool.h:119-133]().
3. **Buffer Queues**: The `ActionBufferQueue` handles incoming actions, and the `StateBufferQueue` manages pre-allocated memory for results [envpool/core/async_envpool.h:100-103]().

### Thread Management and CPU Affinity

EnvPool allocates worker threads based on the `num_threads` configuration. If not specified, it defaults to `min(batch_size, processor_count)` [envpool/core/async_envpool.h:116-118]().

For performance optimization on Linux, EnvPool supports setting CPU affinity for worker threads via `pthread_setaffinity_np` [envpool/core/async_envpool.h:134-149](). This binding improves cache locality and reduces context switching overhead.

### Worker Thread Loop

Each worker thread runs a continuous loop that dequeues `ActionSlice` objects [envpool/core/async_envpool.h:121-132](). A worker checks if the environment is `Done()` or if a `force_reset` is requested before calling `EnvStep` [envpool/core/async_envpool.h:128-130]().

## Buffer System

EnvPool uses a sophisticated buffer system to efficiently transfer data between threads without copying large arrays.

### State Buffer Queue

The `StateBufferQueue` [envpool/core/state_buffer_queue.h:35]() manages a circular queue of `StateBuffer` objects. It features a background thread that pre-allocates `StateBuffer` instances to ensure that memory allocation never blocks the main environment execution loop [envpool/core/state_buffer_queue.h:88-104]().

```mermaid
sequenceDiagram
    participant AEP as AsyncEnvPool
    participant SBQ as StateBufferQueue
    participant SB as StateBuffer
    participant Env

    AEP->>Env: EnvStep(state_buffer_queue_, ...)
    Env->>SBQ: Allocate(num_players)
    SBQ->>SB: Allocate writable slice
    SB-->>Env: Return WritableSlice
    Env->>SB: Fill arrays with state data
    AEP->>SBQ: Wait(additional_wait)
    SBQ-->>AEP: Return vector<Array> (batch)
    SBQ->>SBQ: Swap finished buffer with stock_buffer_
```

Sources:
- [envpool/core/state_buffer_queue.h:123-163]()
- [envpool/core/async_envpool.h:129-130]()

### Action Buffer Queue

The `ActionBufferQueue` [envpool/core/action_buffer_queue.h:17]() is designed for high-throughput distribution of actions. It allows the `Send` function to perform `EnqueueBulk`, which signals the worker threads that new work is available using a semaphore [envpool/core/async_envpool.h:80]().

## Array and Memory Management

### Array and TArray Classes

The `Array` class [envpool/core/array.h:34]() is the fundamental data structure in EnvPool. It encapsulates a `std::shared_ptr<char>` to raw data along with `ShapeSpec` metadata [envpool/core/array.h:73-75]().

`TArray<T>` is a type-safe wrapper that provides operator overloading for convenient indexing and assignment [envpool/core/array.h:200](). For example, `TArray<int> tenv_ids(env_ids)` allows accessing elements like a standard array while maintaining the underlying shared memory [envpool/core/async_envpool.h:186]().

Sources:
- [envpool/core/array.h:34-301]()
- [envpool/core/spec.h:42-142]()

## Python/C++ Bridge

EnvPool connects C++ to Python using `PyEnvPool` [envpool/core/py_envpool.h:204](). This layer handles the translation between C++ `Array` objects and NumPy arrays.

### Zero-Copy Conversion

To avoid performance degradation, EnvPool uses a `py::capsule` to wrap the C++ `std::shared_ptr`. This ensures that the NumPy array in Python points directly to the C++ memory, and the memory is only freed when both the C++ and Python objects are destroyed [envpool/core/py_envpool.h:42-49]().

```cpp
template <typename dtype>
struct ArrayToNumpyHelper {
  static py::array Convert(const Array& a) {
    auto* ptr = new std::shared_ptr<char>(a.SharedPtr());
    auto capsule = py::capsule(ptr, [](void* ptr) {
      delete reinterpret_cast<std::shared_ptr<char>*>(ptr);
    });
    return py::array(a.Shape(), reinterpret_cast<dtype*>(a.Data()), capsule);
  }
};
```

Sources:
- [envpool/core/py_envpool.h:40-49]()
- [envpool/core/py_envpool.h:176-187]()

### Registration System

The `REGISTER` macro in `py_envpool.h` automates the exposure of the environment's `Spec` and `EnvPool` classes to Python [envpool/core/py_envpool.h:292-311](). This includes binding methods for `_send`, `_recv`, `_reset`, and `_render` [envpool/core/py_envpool.h:234-274]().

## Performance Optimizations

1. **Lock-Free Queues**: Minimizes thread contention during action distribution and state collection.
2. **Background Allocation**: `StateBufferQueue` uses `create_buffer_thread_` to keep a stock of buffers ready [envpool/core/state_buffer_queue.h:88-104]().
3. **Static Dictionary Keys**: The `operator""_()` literal allows compile-time string-to-index mapping for `Dict` lookups, making `state["obs"_]` as fast as a direct array access [envpool/core/dict.h:76-96]().
4. **Synchronous Optimization**: When `is_sync_` is true, the system bypasses complex async logic to reduce latency [envpool/core/async_envpool.h:97]().

Sources:
- [envpool/core/async_envpool.h:97-104]()
- [envpool/core/state_buffer_queue.h:88-104]()
- [envpool/core/dict.h:76-96]()

---

# Page: Environment Types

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

# Page: Atari Environments

# Atari Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/python_interface.rst](docs/content/python_interface.rst)
- [docs/env/atari.rst](docs/env/atari.rst)
- [docs/env/vizdoom.rst](docs/env/vizdoom.rst)
- [envpool/atari/BUILD](envpool/atari/BUILD)
- [envpool/atari/__init__.py](envpool/atari/__init__.py)
- [envpool/atari/api_test.py](envpool/atari/api_test.py)
- [envpool/atari/atari_env.h](envpool/atari/atari_env.h)
- [envpool/atari/atari_envpool_test.py](envpool/atari/atari_envpool_test.py)
- [envpool/atari/atari_network.py](envpool/atari/atari_network.py)
- [envpool/atari/atari_pretrain_test.py](envpool/atari/atari_pretrain_test.py)
- [envpool/classic_control/classic_control_test.py](envpool/classic_control/classic_control_test.py)
- [envpool/dummy/__init__.py](envpool/dummy/__init__.py)
- [envpool/python/BUILD](envpool/python/BUILD)
- [envpool/python/gymnasium_envpool.py](envpool/python/gymnasium_envpool.py)
- [envpool/vizdoom/__init__.py](envpool/vizdoom/__init__.py)
- [third_party/ale/ale.BUILD](third_party/ale/ale.BUILD)
- [third_party/jpeg/jpeg.BUILD](third_party/jpeg/jpeg.BUILD)
- [third_party/opencv/opencv.BUILD](third_party/opencv/opencv.BUILD)
- [third_party/pretrain_weight/BUILD](third_party/pretrain_weight/BUILD)
- [third_party/pretrain_weight/pretrain_weight.BUILD](third_party/pretrain_weight/pretrain_weight.BUILD)
- [third_party/sdl2/sdl2.BUILD](third_party/sdl2/sdl2.BUILD)
- [third_party/vizdoom_lib/vizdoom_lib.BUILD](third_party/vizdoom_lib/vizdoom_lib.BUILD)

</details>



This document provides technical details on the Atari environment implementation in EnvPool. It covers how Atari environments are structured, configured, and used within the EnvPool framework for high-performance parallel reinforcement learning.

EnvPool's Atari implementation is based on the Arcade Learning Environment (ALE) and includes a comprehensive set of environment wrappers similar to those found in OpenAI Baselines.

## Architecture

Atari environments in EnvPool are implemented as C++ classes that integrate with the core EnvPool parallel execution framework. The implementation starts with `AtariEnvFns` which defines the environment specifications, which are then used to create `AtariEnvSpec`. The actual environment logic is implemented in `AtariEnv`, which inherits from the generic `Env<AtariEnvSpec>` class.

```mermaid
classDiagram
    class AtariEnvFns {
        +DefaultConfig()
        +StateSpec(config)
        +ActionSpec(config)
    }
    
    class AtariEnvSpec {
        +config
        +state_spec
        +action_spec
    }
    
    class "Env<AtariEnvSpec>" as EnvBase {
        +Reset()
        +Step(action)
        +IsDone()
    }
    
    class AtariEnv {
        -std::unique_ptr<ale::ALEInterface> env_
        -ale::ActionVect action_set_
        -int frame_skip_
        -int stack_num_
        -bool reward_clip_
        -bool episodic_life_
        +Reset()
        +Step(action)
        -PushStack()
    }
    
    AtariEnvFns ..> AtariEnvSpec : "defines"
    EnvBase <|-- AtariEnv : "inherits"
    AtariEnv *-- "ale::ALEInterface" : "wraps"
```

Sources: [envpool/atari/atari_env.h:50-94](), [envpool/atari/atari_env.cc:1-20]() (Note: file existence inferred from BUILD)

## Data Flow

The following diagram shows how data flows through the `AtariEnv` class during a step operation, bridging the C++ implementation to the logic pipeline.

```mermaid
flowchart TB
    subgraph "AtariEnv::Step Logic"
        Action["Action Input"] --> Skip["Frame Skip Loop"]
        Skip --> ALE["ale::ALEInterface::act()"]
        ALE --> MaxPool["Max-Pooling (last 2 frames)"]
        MaxPool --> Gray["Grayscale Conversion"]
        Gray --> Resize["cv::resize (INTER_AREA)"]
        Resize --> Stack["stack_buf_ (deque)"]
    end
    
    subgraph "State Generation"
        Stack --> Obs["obs (uint8)"]
        ALE --> Info["info:lives, info:ram, etc."]
        Obs --> Buffer["StateBuffer"]
        Info --> Buffer
    end

    Sources["Sources: atari_env.h"]
```

Sources: [envpool/atari/atari_env.h:94-112](), [envpool/atari/atari_env.h:185-227]()

## Environment Configuration Options

The Atari environments have a rich set of configuration options defined in `AtariEnvFns::DefaultConfig`.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `task` | string | "pong" | The Atari game to play. [envpool/atari/atari_env.h:58]() |
| `stack_num` | int | 4 | Number of frames to stack for a single observation. [envpool/atari/atari_env.h:54]() |
| `frame_skip` | int | 4 | Number of frames to execute one repeated action. [envpool/atari/atari_env.h:54]() |
| `noop_max` | int | 30 | Max number of no-op actions at reset. [envpool/atari/atari_env.h:54]() |
| `img_height` / `width` | int | 84 | Desired observation image dimensions. [envpool/atari/atari_env.h:57]() |
| `gray_scale` | bool | true | Whether to use grayscale. [envpool/atari/atari_env.h:61]() |
| `episodic_life` | bool | false | End-of-life == end-of-episode. [envpool/atari/atari_env.h:55]() |
| `use_fire_reset` | bool | true | Whether to use the fire-reset wrapper. [envpool/atari/atari_env.h:56]() |
| `full_action_space` | bool | false | Use all 18 ALE actions vs minimal set. [envpool/atari/atari_env.h:59]() |
| `repeat_action_probability` | float | 0.0 | Probability of repeating the previous action. [envpool/atari/atari_env.h:60]() |

Sources: [envpool/atari/atari_env.h:52-62](), [docs/env/atari.rst:29-76]()

## Implementation Details

### ALE Integration and ROM Loading
EnvPool integrates with `ale_interface.hpp`. ROMs are managed via Bazel and loaded from a specific path generated by `GetRomPath`.
* **ROM Path**: ROMs are stored in `atari/roms/` and named by the task ID. [envpool/atari/atari_env.h:43-48]()
* **Verbosity**: ALE logging is set to `ale::Logger::Error` by default to minimize console noise. [envpool/atari/atari_env.h:36-41]()

### Reset Logic
The `AtariEnv::Reset()` function handles several wrappers:
1. **No-op Reset**: Executes a random number of no-ops (up to `noop_max`). [envpool/atari/atari_env.h:177-183]()
2. **Fire Reset**: If `use_fire_reset` is enabled and the action set contains action `1`, the environment performs a "FIRE" action after the no-ops. [envpool/atari/atari_env.h:184-186]()
3. **Episodic Life**: The environment checks `env_->game_over()` and `episodic_life_` to determine if a full reset is required or just a life-loss state update. [envpool/atari/atari_env.h:171-176]()

### Frame Stacking and Max-Pooling
* **Max-Pooling**: To handle sprite flickering in Atari games, EnvPool performs a pixel-wise maximum over the last two frames of a `frame_skip` sequence. [envpool/atari/atari_env.h:108-109]()
* **Stacking**: A `std::deque<Array> stack_buf_` stores the processed frames. [envpool/atari/atari_env.h:107]() The observation returned is a concatenation of these frames, resulting in a shape of `(stack_num, H, W)` for grayscale. [envpool/atari/atari_env.h:65-68]()

### XLA Support
Atari environments support XLA through the `XlaMixin` in the Python layer, allowing JAX to compile the environment step.
* **JAX Integration**: The test suite uses `jax.jit` and `lax.scan` to verify the performance and correctness of the Atari implementation under XLA. [envpool/atari/atari_envpool_test.py:21-26]()

## Usage and Registration

EnvPool registers Atari tasks automatically. The task IDs follow the pattern `GameName-v5`.

```python
import envpool
# Create a Gymnasium-compatible Atari environment
env = envpool.make("Pong-v5", env_type="gymnasium", num_envs=16)
```

Sources: [envpool/atari/registration.py:24-34](), [envpool/atari/atari_envpool_test.py:33-34]()

### Testing and Validation
The implementation is validated through:
1. **Seed Determinism**: Ensures that the same seed produces identical results, including RAM states. [envpool/atari/atari_envpool_test.py:41-43]()
2. **API Alignment**: Verifies that `make_gym`, `make_dm`, and `make_gymnasium` return identical observations for the same actions. [envpool/atari/atari_envpool_test.py:117-134]()
3. **Pretrained Policy**: A QRDQN policy is used to verify that agents can achieve human-level performance on EnvPool's implementation. [envpool/atari/atari_pretrain_test.py:38-89]()

Sources: [envpool/atari/atari_envpool_test.py:1-175](), [envpool/atari/atari_pretrain_test.py:1-115]()

---

# Page: MuJoCo Environments

# MuJoCo Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [docs/env/box2d.rst](docs/env/box2d.rst)
- [docs/env/classic_control.rst](docs/env/classic_control.rst)
- [docs/env/dm_control.rst](docs/env/dm_control.rst)
- [docs/env/dm_control_locomotion.rst](docs/env/dm_control_locomotion.rst)
- [docs/env/jumanji.rst](docs/env/jumanji.rst)
- [docs/env/mujoco_gym.rst](docs/env/mujoco_gym.rst)
- [docs/env/mujoco_playground.rst](docs/env/mujoco_playground.rst)
- [docs/env/toy_text.rst](docs/env/toy_text.rst)
- [envpool/gfootball/registration.py](envpool/gfootball/registration.py)
- [envpool/make_test.py](envpool/make_test.py)
- [envpool/mujoco/BUILD](envpool/mujoco/BUILD)
- [envpool/mujoco/__init__.py](envpool/mujoco/__init__.py)
- [envpool/mujoco/dmc/acrobot.h](envpool/mujoco/dmc/acrobot.h)
- [envpool/mujoco/dmc/ball_in_cup.h](envpool/mujoco/dmc/ball_in_cup.h)
- [envpool/mujoco/dmc/cheetah.h](envpool/mujoco/dmc/cheetah.h)
- [envpool/mujoco/dmc/finger.h](envpool/mujoco/dmc/finger.h)
- [envpool/mujoco/dmc/fish.h](envpool/mujoco/dmc/fish.h)
- [envpool/mujoco/dmc/hopper.h](envpool/mujoco/dmc/hopper.h)
- [envpool/mujoco/dmc/manipulator.h](envpool/mujoco/dmc/manipulator.h)
- [envpool/mujoco/dmc/mujoco_env.cc](envpool/mujoco/dmc/mujoco_env.cc)
- [envpool/mujoco/dmc/mujoco_env.h](envpool/mujoco/dmc/mujoco_env.h)
- [envpool/mujoco/dmc/mujoco_envpool.cc](envpool/mujoco/dmc/mujoco_envpool.cc)
- [envpool/mujoco/dmc/pendulum.h](envpool/mujoco/dmc/pendulum.h)
- [envpool/mujoco/dmc/point_mass.h](envpool/mujoco/dmc/point_mass.h)
- [envpool/mujoco/dmc/reacher.h](envpool/mujoco/dmc/reacher.h)
- [envpool/mujoco/dmc/walker.h](envpool/mujoco/dmc/walker.h)
- [envpool/mujoco/gym/ant.h](envpool/mujoco/gym/ant.h)
- [envpool/mujoco/gym/half_cheetah.h](envpool/mujoco/gym/half_cheetah.h)
- [envpool/mujoco/gym/hopper.h](envpool/mujoco/gym/hopper.h)
- [envpool/mujoco/gym/humanoid.h](envpool/mujoco/gym/humanoid.h)
- [envpool/mujoco/gym/humanoid_standup.h](envpool/mujoco/gym/humanoid_standup.h)
- [envpool/mujoco/gym/inverted_double_pendulum.h](envpool/mujoco/gym/inverted_double_pendulum.h)
- [envpool/mujoco/gym/inverted_pendulum.h](envpool/mujoco/gym/inverted_pendulum.h)
- [envpool/mujoco/gym/mujoco_gym_deterministic_test.py](envpool/mujoco/gym/mujoco_gym_deterministic_test.py)
- [envpool/mujoco/gym/reacher.h](envpool/mujoco/gym/reacher.h)
- [envpool/mujoco/gym/swimmer.h](envpool/mujoco/gym/swimmer.h)
- [envpool/mujoco/locomotion/BUILD](envpool/mujoco/locomotion/BUILD)
- [envpool/mujoco/metaworld/metaworld_env.h](envpool/mujoco/metaworld/metaworld_env.h)
- [envpool/mujoco/metaworld/registration.py](envpool/mujoco/metaworld/registration.py)
- [envpool/mujoco/mujoco_egl_teardown_test.py](envpool/mujoco/mujoco_egl_teardown_test.py)
- [envpool/mujoco/myosuite/myosuite_oracle_probe.py](envpool/mujoco/myosuite/myosuite_oracle_probe.py)
- [envpool/mujoco/myosuite/registration.py](envpool/mujoco/myosuite/registration.py)
- [envpool/mujoco/offscreen_renderer.cc](envpool/mujoco/offscreen_renderer.cc)
- [envpool/mujoco/offscreen_renderer.h](envpool/mujoco/offscreen_renderer.h)
- [envpool/mujoco/pixel_observation_test_utils.py](envpool/mujoco/pixel_observation_test_utils.py)
- [envpool/mujoco/playground/registration.py](envpool/mujoco/playground/registration.py)
- [envpool/mujoco/robotics/adroit.h](envpool/mujoco/robotics/adroit.h)
- [envpool/mujoco/robotics/fetch.h](envpool/mujoco/robotics/fetch.h)
- [envpool/mujoco/robotics/hand.h](envpool/mujoco/robotics/hand.h)
- [envpool/mujoco/robotics/kitchen.h](envpool/mujoco/robotics/kitchen.h)
- [envpool/mujoco/robotics/mujoco_env.h](envpool/mujoco/robotics/mujoco_env.h)
- [envpool/mujoco/robotics/point_maze.h](envpool/mujoco/robotics/point_maze.h)
- [envpool/mujoco/robotics/robotics_test.py](envpool/mujoco/robotics/robotics_test.py)
- [third_party/mujoco/mujoco.BUILD](third_party/mujoco/mujoco.BUILD)
- [third_party/mujoco_playground/BUILD](third_party/mujoco_playground/BUILD)

</details>



EnvPool provides a high-performance, vectorized implementation of several MuJoCo-based environment suites. By leveraging C++ for the simulation loop and zero-copy data transfer, EnvPool achieves significant throughput improvements over standard Python-based wrappers.

## Supported Environment Families

EnvPool covers a wide range of MuJoCo tasks, from classic locomotion to complex robotics and musculoskeletal modeling.

| Family | Task Prefix / ID | Source |
| :--- | :--- | :--- |
| **DeepMind Control (DMC)** | `DomainNameTaskName-v1` | [docs/env/dm_control.rst:8-20]() |
| **Gym MuJoCo** | `Ant-v4`, `HalfCheetah-v4`, etc. | [envpool/make_test.py:79-79]() |
| **Gymnasium Robotics** | `FetchReach-v4`, `AdroitHand...` | [envpool/make_test.py:46-53]() |
| **MetaWorld** | `MetaWorld/Reach-v3` | [envpool/mujoco/metaworld/registration.py:94-104]() |
| **MyoSuite** | `MyoSuite/myoElbowPoseFixed-v0` | [envpool/mujoco/myosuite/registration.py:28-40]() |
| **MuJoCo Playground** | `Go1JoystickFlatTerrain-v1` | [envpool/mujoco/playground/registration.py:192-209]() |
| **DeepMind Locomotion** | `DmcRodentMazeForage-v1` | [envpool/make_test.py:80-84]() |

Sources: [envpool/make_test.py:65-100](), [envpool/mujoco/BUILD:53-67]()

## Architecture and Implementation

EnvPool MuJoCo environments utilize a layered C++ architecture to minimize overhead. Each environment family typically defines a base `MujocoEnv` class that handles the core MuJoCo `mjModel` and `mjData` lifecycle.

### Code-to-System Mapping
The following diagram illustrates how Python-side environment requests map to specific C++ implementation entities.

```mermaid
graph TD
    subgraph "Python Interface (envpool.make)"
        Make["envpool.make()"]
        Registry["envpool.registration.registry"]
        GymPool["GymnasiumEnvPool (Mixin)"]
    end

    subgraph "C++ Backend (envpool/mujoco)"
        PyEnvPool["PyEnvPool&lt;mujoco_dmc::AcrobotEnvPool&gt;"]
        AsyncPool["AsyncEnvPool&lt;AcrobotEnv&gt;"]
        AcrobotEnv["mujoco_dmc::AcrobotEnv"]
        BaseEnv["mujoco::MujocoEnv"]
    end

    subgraph "MuJoCo Library"
        MJ_Lib["@mujoco//:mujoco_lib"]
        MJ_Model["mjModel"]
        MJ_Data["mjData"]
    end

    Make --> Registry
    Registry --> PyEnvPool
    PyEnvPool --> AsyncPool
    AsyncPool --> AcrobotEnv
    AcrobotEnv --> BaseEnv
    BaseEnv --> MJ_Lib
    MJ_Lib --> MJ_Model
    MJ_Lib --> MJ_Data
```
Sources: [envpool/mujoco/dmc/mujoco_envpool.cc:36-40](), [envpool/mujoco/dmc/mujoco_envpool.cc:135-138](), [envpool/mujoco/BUILD:193-198]()

### C++ Class Structure
Environments are defined using a "Function Class" pattern (`EnvFns`) which provides static metadata to the `EnvSpec`.

```mermaid
classDiagram
    class MujocoEnv {
        #mjModel* model_
        #mjData* data_
        +Reset()
        +Step()
    }
    class AcrobotEnv {
        +TaskInitializeEpisode()
        +TaskGetReward()
    }
    class AcrobotEnvFns {
        <<static>>
        +DefaultConfig()
        +StateSpec()
        +ActionSpec()
    }
    class AsyncEnvPool {
        +Step()
        +Sync()
    }

    MujocoEnv <|-- AcrobotEnv
    AcrobotEnvFns ..> AcrobotEnv : defines spec
    AcrobotEnv --* AsyncEnvPool : managed by
```
Sources: [envpool/mujoco/dmc/acrobot.h:16-100](), [envpool/mujoco/dmc/mujoco_envpool.cc:36-37]()

## Offscreen Rendering and Pixel Observations

EnvPool supports high-speed offscreen rendering for pixel-based reinforcement learning. This is implemented via a dedicated `OffscreenRenderer` that interfaces with platform-specific graphics APIs (EGL on Linux, WGL on Windows, CGL on macOS).

### Pixel Pipeline
When `from_pixels=True` is passed to `envpool.make`, the environment switches to a pixel observation mode.

1.  **Context Creation**: The `GlContext` (e.g., `EglContext`, `CglContext`) is initialized [envpool/mujoco/offscreen_renderer.cc:78-199]().
2.  **Rendering**: During `Step()`, the MuJoCo `mjr_render` function draws the scene to an offscreen buffer [envpool/mujoco/offscreen_renderer.cc:201-203]().
3.  **Readback**: Pixels are read back into the `StateBuffer`. EnvPool uses a **BCHW** (Batch, Channel, Height, Width) format for pixel observations to remain compatible with PyTorch/JAX [envpool/mujoco/pixel_observation_test_utils.py:101-131]().
4.  **Frame Stacking**: Frame stacking is performed natively in C++ by rolling the channel dimension [envpool/mujoco/pixel_observation_test_utils.py:132-172]().

### Rendering Implementation
| Platform | API | Implementation Class |
| :--- | :--- | :--- |
| **Linux** | EGL | `EglContext` |
| **Windows** | WGL | `WglContext` |
| **macOS** | CGL | `CglContext` |

Sources: [envpool/mujoco/offscreen_renderer.cc:34-51](), [envpool/mujoco/BUILD:32-51]()

## Specialized Suites

### MetaWorld and MyoSuite
These suites require extensive assets (XMLs and meshes). EnvPool manages these via Bazel's `copy_to_directory` and custom runtime asset rules.
- **MetaWorld**: Includes all v3 Sawyer robot tasks [envpool/mujoco/metaworld/registration.py:37-88]().
- **MyoSuite**: Includes musculoskeletal models for elbow, hand, and leg control. It uses a specialized `oracle` validation system to ensure EnvPool's C++ implementation matches the official Python reference [envpool/mujoco/myosuite/myosuite_oracle_probe.py:14-19]().

### MuJoCo Playground
EnvPool supports the MuJoCo Playground locomotion suite, including humanoid (Apollo, H1, G1) and non-humanoid (Go1, Spot, Barkour) robots [envpool/mujoco/playground/registration.py:40-58](). These environments often include randomized terrain and complex reward structures defined in C++ [envpool/mujoco/playground/registration.py:60-182]().

## Determinism and Validation
To ensure correctness, EnvPool MuJoCo environments are tested against "Oracles" (the original Python implementations).
- **Oracle Validation**: The `mujoco_gym_deterministic_test.py` ensures that for a given seed, the C++ output is bit-for-bit identical to the expected trajectory [envpool/mujoco/gym/mujoco_gym_deterministic_test.py]().
- **State Injection**: EnvPool allows setting the internal MuJoCo state (`qpos`, `qvel`) directly via the `info` dictionary for debugging and planning [envpool/mujoco/myosuite/myosuite_oracle_probe.py:176-190]().

Sources: [envpool/mujoco/oracle.py:67-70](), [envpool/mujoco/render_oracle.py:71-76]()

---

# Page: Other Environments

# Other Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [docs/_static/render_samples/marlgrid_official_compare.png](docs/_static/render_samples/marlgrid_official_compare.png)
- [docs/env/marlgrid.rst](docs/env/marlgrid.rst)
- [docs/env/minigrid.rst](docs/env/minigrid.rst)
- [docs/env/pgx.rst](docs/env/pgx.rst)
- [docs/env/procgen.rst](docs/env/procgen.rst)
- [envpool/box2d/BUILD](envpool/box2d/BUILD)
- [envpool/box2d/bipedal_walker_env.cc](envpool/box2d/bipedal_walker_env.cc)
- [envpool/box2d/bipedal_walker_env.h](envpool/box2d/bipedal_walker_env.h)
- [envpool/box2d/box2d_correctness_test.py](envpool/box2d/box2d_correctness_test.py)
- [envpool/box2d/box2d_deterministic_test.py](envpool/box2d/box2d_deterministic_test.py)
- [envpool/box2d/lunar_lander_env.cc](envpool/box2d/lunar_lander_env.cc)
- [envpool/box2d/lunar_lander_env.h](envpool/box2d/lunar_lander_env.h)
- [envpool/box2d/registration.py](envpool/box2d/registration.py)
- [envpool/box2d/utils.cc](envpool/box2d/utils.cc)
- [envpool/box2d/utils.h](envpool/box2d/utils.h)
- [envpool/classic_control/BUILD](envpool/classic_control/BUILD)
- [envpool/classic_control/__init__.py](envpool/classic_control/__init__.py)
- [envpool/classic_control/acrobot.h](envpool/classic_control/acrobot.h)
- [envpool/classic_control/cartpole.h](envpool/classic_control/cartpole.h)
- [envpool/classic_control/classic_control.cc](envpool/classic_control/classic_control.cc)
- [envpool/classic_control/mountain_car.h](envpool/classic_control/mountain_car.h)
- [envpool/classic_control/mountain_car_continuous.h](envpool/classic_control/mountain_car_continuous.h)
- [envpool/classic_control/pendulum.h](envpool/classic_control/pendulum.h)
- [envpool/classic_control/registration.py](envpool/classic_control/registration.py)
- [envpool/craftax/BUILD](envpool/craftax/BUILD)
- [envpool/craftax/craftax_test.py](envpool/craftax/craftax_test.py)
- [envpool/gfootball/gfootball_deterministic_test.py](envpool/gfootball/gfootball_deterministic_test.py)
- [envpool/highway/highway_official_align_test.py](envpool/highway/highway_official_align_test.py)
- [envpool/highway/native_task_env.h](envpool/highway/native_task_env.h)
- [envpool/highway/official_scene.cc](envpool/highway/official_scene.cc)
- [envpool/highway/official_task.cc](envpool/highway/official_task.cc)
- [envpool/highway/official_task.h](envpool/highway/official_task.h)
- [envpool/highway/registration.py](envpool/highway/registration.py)
- [envpool/jumanji/cvrp_env.h](envpool/jumanji/cvrp_env.h)
- [envpool/jumanji/jumanji_connector_test.py](envpool/jumanji/jumanji_connector_test.py)
- [envpool/jumanji/jumanji_cvrp_test.py](envpool/jumanji/jumanji_cvrp_test.py)
- [envpool/jumanji/jumanji_official_align_test.py](envpool/jumanji/jumanji_official_align_test.py)
- [envpool/jumanji/jumanji_official_render.py](envpool/jumanji/jumanji_official_render.py)
- [envpool/jumanji/jumanji_registry_test.py](envpool/jumanji/jumanji_registry_test.py)
- [envpool/jumanji/jumanji_search_and_rescue_test.py](envpool/jumanji/jumanji_search_and_rescue_test.py)
- [envpool/jumanji/search_and_rescue_env.h](envpool/jumanji/search_and_rescue_env.h)
- [envpool/marlgrid/BUILD](envpool/marlgrid/BUILD)
- [envpool/marlgrid/marlgrid.h](envpool/marlgrid/marlgrid.h)
- [envpool/marlgrid/marlgrid_test.py](envpool/marlgrid/marlgrid_test.py)
- [envpool/minigrid/BUILD](envpool/minigrid/BUILD)
- [envpool/minigrid/impl/minigrid_env.h](envpool/minigrid/impl/minigrid_env.h)
- [envpool/minigrid/minigrid.h](envpool/minigrid/minigrid.h)
- [envpool/minigrid/minigrid_align_test.py](envpool/minigrid/minigrid_align_test.py)
- [envpool/minigrid/minigrid_deterministic_test.py](envpool/minigrid/minigrid_deterministic_test.py)
- [envpool/minigrid/minigrid_render_test.py](envpool/minigrid/minigrid_render_test.py)
- [envpool/minigrid/registration.py](envpool/minigrid/registration.py)
- [envpool/mujoco/gym/mujoco_gym_align_test.py](envpool/mujoco/gym/mujoco_gym_align_test.py)
- [envpool/pgx/BUILD](envpool/pgx/BUILD)
- [envpool/pgx/__init__.py](envpool/pgx/__init__.py)
- [envpool/pgx/go.h](envpool/pgx/go.h)
- [envpool/pgx/pgx.cc](envpool/pgx/pgx.cc)
- [envpool/pgx/pgx_align_test.py](envpool/pgx/pgx_align_test.py)
- [envpool/pgx/pgx_deterministic_test.py](envpool/pgx/pgx_deterministic_test.py)
- [envpool/pgx/pgx_render_test.py](envpool/pgx/pgx_render_test.py)
- [envpool/pgx/pgx_test.py](envpool/pgx/pgx_test.py)
- [envpool/pgx/registration.py](envpool/pgx/registration.py)
- [envpool/procgen/BUILD](envpool/procgen/BUILD)
- [envpool/procgen/__init__.py](envpool/procgen/__init__.py)
- [envpool/procgen/procgen_env.h](envpool/procgen/procgen_env.h)
- [envpool/procgen/procgen_test.py](envpool/procgen/procgen_test.py)
- [envpool/python/api.py](envpool/python/api.py)
- [envpool/toy_text/BUILD](envpool/toy_text/BUILD)
- [envpool/toy_text/__init__.py](envpool/toy_text/__init__.py)
- [envpool/toy_text/blackjack.h](envpool/toy_text/blackjack.h)
- [envpool/toy_text/catch.h](envpool/toy_text/catch.h)
- [envpool/toy_text/frozen_lake.h](envpool/toy_text/frozen_lake.h)
- [envpool/toy_text/registration.py](envpool/toy_text/registration.py)
- [envpool/toy_text/toy_text.cc](envpool/toy_text/toy_text.cc)
- [envpool/toy_text/toy_text_test.py](envpool/toy_text/toy_text_test.py)
- [envpool/vizdoom/BUILD](envpool/vizdoom/BUILD)
- [envpool/vizdoom/vizdoom_pretrain_test.py](envpool/vizdoom/vizdoom_pretrain_test.py)
- [envpool/vizdoom/vizdoom_test.py](envpool/vizdoom/vizdoom_test.py)
- [examples/acme_examples/ppo_continuous.py](examples/acme_examples/ppo_continuous.py)
- [examples/make_env.py](examples/make_env.py)
- [scripts/coverage_summary.py](scripts/coverage_summary.py)
- [scripts/release_procgen_qt_smoke.py](scripts/release_procgen_qt_smoke.py)
- [third_party/box2d/box2d.BUILD](third_party/box2d/box2d.BUILD)
- [third_party/procgen/BUILD](third_party/procgen/BUILD)
- [third_party/procgen/procgen.BUILD](third_party/procgen/procgen.BUILD)

</details>



This page documents the extensive suite of environments supported by EnvPool beyond Atari and MuJoCo. These include classic control benchmarks, grid-worlds, procedurally generated games, and high-performance JAX-based environments.

## Overview of Environment Categories

EnvPool categorizes these environments based on their underlying implementation (native C++, third-party library integration, or JAX-based).

| Category | Environments | Implementation |
| :--- | :--- | :--- |
| **Classic & Toy** | Classic Control, Box2D, Toy Text | Native C++ [envpool/toy_text/BUILD:22-35]() |
| **Grid Worlds** | MiniGrid, BabyAI, MarlGrid | Native C++ [envpool/minigrid/BUILD:22-56]() |
| **Vision/3D** | VizDoom, Procgen, GFootball | Library Wrapper [envpool/vizdoom/BUILD:93-101]() |
| **JAX-Native** | PGX, Jumanji, Craftax | XLA/JAX Bridge [envpool/pgx/BUILD:22-45]() |

## Classic Control, Box2D, and Toy Text

These environments provide low-dimensional state spaces and are primarily used for algorithm debugging and basic reinforcement learning research.

### Toy Text Implementation
Toy Text environments like `Catch-v0`, `FrozenLake-v1`, and `Taxi-v4` are implemented as header-only C++ classes inheriting from a common base.

```mermaid
graph TD
    subgraph "Toy Text C++ Layer"
        Base["AsyncEnvPool"] --> Catch["CatchEnv (catch.h)"]
        Base --> FL["FrozenLakeEnv (frozen_lake.h)"]
        Base --> Taxi["TaxiEnv (taxi.h)"]
    end
    subgraph "Python Bindings"
        Catch --> Spec["CatchEnvSpec"]
        Spec --> Pool["CatchGymnasiumEnvPool"]
    end
    Pool -- "REGISTER" --> API["envpool.make('Catch-v0')"]
```
Sources: [envpool/toy_text/toy_text.cc:37-46](), [envpool/toy_text/registration.py:18-59]()

### Box2D and Classic Control
- **Classic Control**: Includes `CartPole-v1` and `Pendulum-v1`, implemented natively in C++ for maximum throughput.
- **Box2D**: Environments like `LunarLander-v2` and `BipedalWalker-v3` utilize the Box2D physics engine.
Sources: [envpool/classic_control/cartpole.h:20-25](), [envpool/box2d/BUILD:22-45]()

## Grid Worlds (MiniGrid, BabyAI, MarlGrid)

EnvPool provides a high-performance C++ reimplementation of the MiniGrid and BabyAI ecosystems, significantly outperforming the original Python versions.

### MiniGrid & BabyAI
The implementation is split into a core grid logic layer and task-specific factories.
- **Core Logic**: `minigrid_core.cc` handles object interactions, visibility (POV), and rendering [envpool/minigrid/BUILD:33-35]().
- **Task Factories**: `babyai_task_factory.h` and `minigrid_task_factory.cc` define the procedural generation rules for levels like `MiniGrid-DoorKey-8x8-v0` [envpool/minigrid/BUILD:37-44]().

### MarlGrid
MarlGrid extends the grid-world concept to Multi-Agent Reinforcement Learning (MARL). EnvPool supports multi-agent observations including `pixels`, `matrix`, and `full_matrix` [envpool/marlgrid/marlgrid_test.py:52]().

Sources: [envpool/minigrid/minigrid_align_test.py:33-60](), [envpool/marlgrid/marlgrid_test.py:35-43]()

## Vision-Based Environments

### VizDoom
VizDoom integration allows for high-speed Doom-based RL. EnvPool bundles the necessary WAD files and configuration maps [envpool/vizdoom/BUILD:22-78]().
- **Action Space**: Supports `use_combined_action` to simplify the complex Doom action space into a single discrete space [envpool/vizdoom/vizdoom_pretrain_test.py:172]().
- **Data Flow**: The `VizDoomEnv` class manages the interaction between the VizDoom shared library and EnvPool's `StateBufferQueue` [envpool/vizdoom/vizdoom_env.h:25-50]().

### Procgen
EnvPool uses `procgen==0.10.7` [docs/env/procgen.rst:4](). It supports 16 games (e.g., `Coinrun`, `Starpilot`) with different distribution modes (Easy, Hard, Extreme, Memory, Exploration) [docs/env/procgen.rst:85-134]().
- **Qt Dependency**: Linux wheels bundle Qt 6, while macOS requires a system `brew install qtbase` [docs/env/procgen.rst:9-13]().

## JAX-Native Environments (XLA Bridge)

EnvPool provides a unique bridge to JAX-based environment libraries like **PGX**, **Jumanji**, and **Craftax**. This allows users to run these environments through the EnvPool `AsyncEnvPool` interface while leveraging XLA acceleration.

### Implementation Pattern
These environments typically involve a C++ shim that interacts with the XLA runtime to step the environment logic.

| Library | Focus | Key Tasks |
| :--- | :--- | :--- |
| **PGX** | Board Games | Chess, Go, Shogi [envpool/pgx/pgx_deterministic_test.py:20-30]() |
| **Jumanji** | Combinatorial Optimization | CVRP, TSP, Bin Packing [envpool/jumanji/cvrp_env.h:20-30]() |
| **Craftax** | Roguelike/Survival | Craftax-Classic, Craftax-Symbolic [envpool/craftax/craftax_test.py:20-35]() |

Sources: [envpool/pgx/BUILD:22-45](), [envpool/jumanji/jumanji_official_align_test.py:30-45]()

## Highway-Env Integration

EnvPool supports `highway-env`, providing bitwise alignment with the official Python package [envpool/highway/highway_official_align_test.py:14]().

### Multi-Agent Support
The highway implementation handles multi-agent scenarios where `player_count > 1`. Actions and observations are automatically reshaped to match the agent count [envpool/highway/highway_official_align_test.py:107-128]().

```mermaid
sequenceDiagram
    participant P as Python API
    participant C as C++ AsyncEnvPool
    participant O as OfficialTask (C++)
    
    P->>C: step(actions, env_ids)
    C->>O: Send to Task Queue
    O->>O: Update Vehicle Dynamics
    O->>O: Calculate Rewards/Terminations
    O->>C: Write to StateBuffer
    C->>P: Return Batch
```
Sources: [envpool/highway/official_task.h:20-45](), [envpool/highway/highway_official_align_test.py:137-148]()

## Summary of Technical Specifications

| Feature | Support |
| :--- | :--- |
| **Batching** | All environments support synchronous and asynchronous batching. |
| **Seed Determinism** | Verified via `check_seeded_resets` and `check_seeded_rollouts` [envpool/toy_text/toy_text_test.py:27-31](). |
| **API Variants** | Supports `gym`, `dm_env`, and `gymnasium` wrappers [envpool/toy_text/registration.py:18-26](). |
| **Rendering** | Supported via `render_mode="rgb_array"` for most vision-based tasks [envpool/vizdoom/vizdoom_pretrain_test.py:176](). |

Sources: [envpool/toy_text/toy_text_test.py:58-85](), [envpool/minigrid/minigrid_align_test.py:30-31]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/clang-tidy.yml](.github/workflows/clang-tidy.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [docker/dev.dockerfile](docker/dev.dockerfile)
- [docker/release.dockerfile](docker/release.dockerfile)
- [docs/content/build.rst](docs/content/build.rst)
- [envpool/workspace0.bzl](envpool/workspace0.bzl)

</details>



This document provides high-level guidance for developers who want to contribute to or build EnvPool from source. It covers the setup of development environments, the build system, and the CI/CD pipeline.

## Development Environment Setup

EnvPool development is primarily supported on Ubuntu 24.04, though macOS and Windows are also supported for building and testing. The project utilizes Bazel (via Bazelisk) to manage its extensive C++ and Python dependencies.

### Docker Development Environment

The recommended way to get started is using the provided Docker environments, which come pre-configured with the necessary toolchains (CUDA, Bazel, Python, and system libraries).

*   **Standard Dev**: `docker/dev.dockerfile` uses `nvidia/cuda:13.1.1-cudnn-devel-ubuntu24.04` as a base [docker/dev.dockerfile:3]().
*   **Release Environment**: `docker/release.dockerfile` is based on `manylinux_2_28` to ensure broad compatibility for distributed wheels [docker/release.dockerfile:1-2]().

Sources: [docker/dev.dockerfile:1-32](), [docker/release.dockerfile:1-35]()

### Manual Setup

If developing locally, you must install the following core dependencies:
*   **Python**: Version 3.12 or newer [docs/content/build.rst:81]().
*   **Bazel**: Version 9.2.0 is the pinned version, managed via `bazelisk` [Makefile:19-20](), [docs/content/build.rst:87-89]().
*   **System Libraries**: Requirements include `cmake`, `ninja-build`, `swig`, and `qt6-base-dev` for rendering components like Procgen [docs/content/build.rst:99-100]().

For detailed platform-specific instructions, see **[Building EnvPool](#4.1)**.

Sources: [Makefile:18-20](), [docs/content/build.rst:79-154]()

## Development Workflow

The development process is centered around the `Makefile`, which provides shortcuts for linting, building, and testing.

```mermaid
graph TD
    subgraph "Local Development"
        Change["Code Changes"] --> L["Linting (make ruff/cpplint)"]
        L --> B["Build (make bazel-debug)"]
        B --> T["Test (make bazel-test)"]
    end

    subgraph "Code Quality Tools"
        R["ruff"]
        CF["clang-format"]
        CT["clang-tidy"]
        BD["buildifier"]
    end

    L -.-> R
    L -.-> CF
    L -.-> CT
    L -.-> BD
```

Sources: [Makefile:131-172](), [.github/workflows/lint.yml:1-54]()

## Building EnvPool

EnvPool uses Bazel to handle complex C++ dependencies without requiring them to be manually installed on the host system. Key dependencies like `pybind11`, `abseil`, `opencv`, and `ale` are fetched and built as part of the Bazel workspace.

For details on platform-specific setup (Linux, macOS, Windows) and wheel production, see **[Building EnvPool](#4.1)**.

Sources: [envpool/workspace0.bzl:1-180](), [docs/content/build.rst:16-25]()

## Testing

EnvPool maintains a rigorous testing suite to ensure performance and environment determinism.
*   **Bazel Tests**: Most C++ and Python logic is covered by `bazel test //...` [Makefile:21]().
*   **Coverage**: The CI pipeline generates LCOV reports and publishes them to GitHub Pages [.github/workflows/test.yml:66-106]().
*   **Clang-Tidy**: Static analysis is integrated into the build process to catch common C++ errors [.github/workflows/clang-tidy.yml:61-63]().

For instructions on running the test suite and writing new tests, see **[Testing](#4.2)**.

Sources: [Makefile:161-172](), [.github/workflows/test.yml:1-129](), [.github/workflows/clang-tidy.yml:1-89]()

## CI/CD Pipeline

EnvPool employs GitHub Actions to automate the verification and release process across a matrix of operating systems (Linux x64/ARM64, macOS, Windows) and Python versions (3.12–3.14).

For an explanation of the multi-platform build matrix and release process, see **[CI/CD Pipeline](#4.3)**.

Sources: [.github/workflows/release.yml:1-168](), [.github/workflows/test.yml:18-172]()

## Adding New Environments

Adding a new environment involves implementing C++ classes for the environment logic and registering them so they are accessible via the Python `envpool.make` API.

```mermaid
classDiagram
    class EnvSpec {
        <<C++>>
        +DefaultConfig()
        +StateSpec()
        +ActionSpec()
    }
    class Env {
        <<C++>>
        +Reset()
        +Step()
    }
    class AsyncEnvPool {
        <<C++>>
        +Send()
        +Recv()
    }
    class PythonRegistration {
        <<Python>>
        +register()
    }

    EnvSpec --* Env : defines spaces
    Env --* AsyncEnvPool : contained in
    AsyncEnvPool --* PythonRegistration : exposed via
```

For a step-by-step guide on implementing the `EnvSpec` and `Env` classes, see **[Adding New Environments](#4.4)**.

Sources: [envpool/workspace0.bzl:1-27](), [Makefile:1-20]()

---

# Page: Building EnvPool

# Building EnvPool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelversion](.bazelversion)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [BUILD](BUILD)
- [MODULE.bazel](MODULE.bazel)
- [MODULE.bazel.lock](MODULE.bazel.lock)
- [Makefile](Makefile)
- [docs/content/build.rst](docs/content/build.rst)
- [envpool/workspace0.bzl](envpool/workspace0.bzl)
- [scripts/check_wheel_size.py](scripts/check_wheel_size.py)
- [scripts/clang_tidy_targets.py](scripts/clang_tidy_targets.py)
- [scripts/optimize_wheel.py](scripts/optimize_wheel.py)
- [third_party/boost/BUILD](third_party/boost/BUILD)
- [third_party/gymnasium_robotics_assets/gymnasium_robotics_assets.BUILD](third_party/gymnasium_robotics_assets/gymnasium_robotics_assets.BUILD)
- [third_party/jumanji/oracle_requirements.txt](third_party/jumanji/oracle_requirements.txt)
- [third_party/pip_requirements/requirements-dev-lock.txt](third_party/pip_requirements/requirements-dev-lock.txt)
- [third_party/pip_requirements/requirements-dev.txt](third_party/pip_requirements/requirements-dev.txt)
- [third_party/pip_requirements/requirements-release-lock.txt](third_party/pip_requirements/requirements-release-lock.txt)
- [third_party/pip_requirements/requirements-release.txt](third_party/pip_requirements/requirements-release.txt)
- [third_party/qt/BUILD](third_party/qt/BUILD)
- [third_party/qt/qt_configure.bzl](third_party/qt/qt_configure.bzl)
- [third_party/vizdoom/vizdoom.BUILD](third_party/vizdoom/vizdoom.BUILD)

</details>



This page provides comprehensive instructions for building EnvPool from source code. It covers system requirements, dependency installation, build configurations, and different build methods using Bazel.

## System Requirements

EnvPool has specific system requirements that must be met before building. The project has transitioned to modern toolchains and supports multiple platforms.

| Requirement | Minimum Version / Specification |
|-------------|----------------|
| **Operating System** | Ubuntu 24.04 (Recommended), macOS 14+, Windows 2022 |
| **GCC/G++** | System default on Ubuntu 24.04 |
| **Python** | 3.12, 3.13, 3.14 |
| **Bazel** | 9.2.0 (via Bazelisk) |
| **Java** | JDK 17+ (Required for Bazel) |
| **Go** | 1.22+ (Required for Bazelisk) |
| **Qt** | Qt 6 (6.11.1 recommended) |

Sources: [docs/content/build.rst:4-7](), [docs/content/build.rst:81-85](), [Makefile:19-20]()

## Build System Overview

EnvPool uses **Bazel** as its primary build system. This choice allows for robust dependency management across C++ and Python, especially when dealing with complex third-party libraries like MuJoCo, ALE, and ViZDoom.

### Key Components
- **Bzlmod & MODULE.bazel**: Modern Bazel module system for managing primary dependencies [MODULE.bazel:1-17]().
- **workspace0.bzl**: Contains pinned native repositories and legacy `http_archive` definitions for external C++ dependencies [envpool/workspace0.bzl:15-28]().
- **Makefile**: Provides high-level shortcuts for common developer tasks like formatting, linting, and building wheels [Makefile:131-180]().

**Diagram: Build Entity Mapping**

```mermaid
flowchart TD
    subgraph "Logic Space"
        DepMgmt["Dependency Management"]
        PyBinding["Python Bindings"]
        WheelGen["Wheel Generation"]
        PlatformCfg["Platform Config"]
    end

    subgraph "Code Entity Space"
        WS["envpool/workspace0.bzl"]
        MOD["MODULE.bazel"]
        PYB["pybind11_bazel"]
        SETUP["setup.py"]
        MK["Makefile"]
    end

    DepMgmt -.-> WS
    DepMgmt -.-> MOD
    PyBinding -.-> PYB
    WheelGen -.-> SETUP
    WheelGen -.-> MK
    PlatformCfg -.-> MK
```
Sources: [envpool/workspace0.bzl:28-83](), [MODULE.bazel:1-127](), [Makefile:1-60]()

## Installing Dependencies

### Bazelisk Installation
Bazelisk ensures the project uses the correct Bazel version (9.2.0).

```bash
# Ubuntu/Linux
sudo apt install -y golang-go
export PATH=$HOME/go/bin:$PATH
go install github.com/bazelbuild/bazelisk@latest
ln -sf $HOME/go/bin/bazelisk $HOME/go/bin/bazel
```
Sources: [docs/content/build.rst:43-46](), [Makefile:90-91]()

### Platform-Specific Setup

#### Linux (Ubuntu 24.04)
```bash
sudo apt install -y build-essential openjdk-17-jdk python3-dev \
  python3-pip python-is-python3 golang-go cmake ninja-build swig qt6-base-dev
```
Sources: [docs/content/build.rst:99-101]()

#### macOS
macOS builds require Xcode Command Line Tools and Homebrew for Qt and system utilities.
```bash
brew install go openjdk@17 cmake ninja swig qtbase
export BAZEL_RULES_QT_DIR="$(brew --prefix qtbase)"
```
Sources: [docs/content/build.rst:112-117]()

#### Windows
Requires Visual Studio 2022 with C++ workload.
```powershell
choco install -y cmake make ninja strawberryperl swig
$env:BAZEL_SH = "C:/Program Files/Git/usr/bin/bash.exe"
$env:QT_ROOT_DIR = "C:/Qt/6.11.1/msvc2022_64"
$env:BAZEL_RULES_QT_DIR = $env:QT_ROOT_DIR
```
Sources: [docs/content/build.rst:124-140]()

## Build Process & Implementation

EnvPool builds involve compiling C++ environment cores and binding them to Python via `pybind11`.

**Diagram: Data Flow for Wheel Production**

```mermaid
flowchart LR
    subgraph "Source"
        CPP["C++ Env (Atari/MuJoCo)"]
        PY["Python Mixins"]
    end

    subgraph "Bazel Build"
        CC_LIB["cc_library"]
        PY_BIND["pybind11_bazel"]
        GEN_SO["envpool.so / .pyd"]
    end

    subgraph "Packaging"
        SETUP_PY["setup.py"]
        AUDIT["auditwheel (Linux)"]
        WHL["Final .whl"]
    end

    CPP --> CC_LIB
    CC_LIB --> PY_BIND
    PY_BIND --> GEN_SO
    GEN_SO --> SETUP_PY
    PY --> SETUP_PY
    SETUP_PY --> AUDIT
    AUDIT --> WHL
```
Sources: [Makefile:54-59](), [BUILD:62-96](), [envpool/workspace0.bzl:46-70]()

### Dependency Management via workspace0.bzl
External C++ libraries are fetched and patched within `workspace0.bzl`. Notable managed dependencies include:
- **ALE (Atari)**: Pinned at v0.12.1 [envpool/workspace0.bzl:160-167]().
- **OpenCV**: Pinned at v5.0.0 with MSVC specific patches [envpool/workspace0.bzl:132-145]().
- **ViZDoom**: Custom Bazel build definitions for bzip2, lzma, and re2c [third_party/vizdoom/vizdoom.BUILD:90-194]().

### Wheel Production
EnvPool uses `setup.py` wrapped in Bazel `py_binary` targets to produce wheels for specific Python versions.

| Target | Python Version |
|--------|----------------|
| `//:setup_py312` | Python 3.12 |
| `//:setup_py313` | Python 3.13 |
| `//:setup_py314` | Python 3.14 |

Sources: [BUILD:71-96](), [Makefile:25-26]()

### Graphics and Rendering Setup
- **Qt Runtime**: Linux wheels bundle a stripped-down Qt 6.11.1 (raster-only) to avoid system dependencies [docs/content/build.rst:158-164]().
- **Mesa Software Renderer**: For headless MuJoCo rendering on Windows, EnvPool looks for Mesa DLLs in `ENVPOOL_DLL_DIR` [Makefile:14-17](), [docs/content/build.rst:142-153]().
- **Auditwheel**: On Linux, `auditwheel repair` is used to vendor shared libraries, excluding system GL libraries like `libEGL.so.1` to maintain MuJoCo compatibility [Makefile:30-33](), [Makefile:58]().

## CI/CD Pipeline
The release pipeline automates multi-platform builds.

1. **MJLab Codegen**: Generates portable build inputs for MuJoCo environments [.github/workflows/release.yml:19-46]().
2. **Matrix Build**: Parallel builds for `x86_64` and `aarch64` across Linux, macOS, and Windows [.github/workflows/release.yml:130-135]().
3. **Validation**: Runs `make release-test` to ensure the built wheel functions correctly before artifact upload [.github/workflows/release.yml:99-101]().

Sources: [.github/workflows/release.yml:1-168]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/clang-tidy.yml](.github/workflows/clang-tidy.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [docker/dev.dockerfile](docker/dev.dockerfile)
- [docker/release.dockerfile](docker/release.dockerfile)
- [docs/content/contributing.rst](docs/content/contributing.rst)
- [envpool/atari/atari_env_test.cc](envpool/atari/atari_env_test.cc)
- [envpool/box2d/box2d_render_test.py](envpool/box2d/box2d_render_test.py)
- [envpool/dummy/BUILD](envpool/dummy/BUILD)
- [envpool/dummy/dummy_envpool.h](envpool/dummy/dummy_envpool.h)
- [envpool/dummy/dummy_envpool_test.cc](envpool/dummy/dummy_envpool_test.cc)
- [envpool/dummy/dummy_py_envpool_test.py](envpool/dummy/dummy_py_envpool_test.py)
- [envpool/jumanji/BUILD](envpool/jumanji/BUILD)
- [envpool/make_test.py](envpool/make_test.py)
- [envpool/mujoco/BUILD](envpool/mujoco/BUILD)
- [envpool/mujoco/__init__.py](envpool/mujoco/__init__.py)
- [envpool/mujoco/dmc/mujoco_envpool.cc](envpool/mujoco/dmc/mujoco_envpool.cc)
- [envpool/mujoco/gym/mujoco_gym_envpool_test.cc](envpool/mujoco/gym/mujoco_gym_envpool_test.cc)
- [envpool/mujoco/oracle.py](envpool/mujoco/oracle.py)
- [scripts/BUILD](scripts/BUILD)
- [scripts/prune_actions_caches.py](scripts/prune_actions_caches.py)
- [scripts/prune_actions_caches_test.py](scripts/prune_actions_caches_test.py)
- [scripts/render_compare.py](scripts/render_compare.py)

</details>



This document describes the testing framework and practices used in EnvPool. It covers how to run existing tests, how to write new tests, and explains the testing structure within the codebase. For information about building EnvPool, see [Building EnvPool](4.1).

## Overview of Testing in EnvPool

EnvPool employs a comprehensive testing approach to ensure correctness, performance, and compatibility across its diverse environment implementations. Tests are written in both C++ and Python and are executed using the Bazel build system.

### Code to System Mapping

The following diagram maps the testing terminology used in this document to the specific classes and functions in the codebase.

| System Concept | Code Entity |
| :--- | :--- |
| **Test Protocol** | `EnvPool`, `GymnasiumEnvPool`, `DMEnvPool` [envpool/python/protocol.py:33-38]() |
| **Smoke Test Factory** | `_FAMILY_SMOKE_TASKS` [envpool/make_test.py:65-96]() |
| **MuJoCo Renderer** | `OffscreenRenderer` [envpool/mujoco/offscreen_renderer.h:35]() |
| **Test Runner** | `absltest.TestCase` [envpool/make_test.py:130]() |
| **Alignment Oracle** | `mujoco/oracle.py` [envpool/mujoco/oracle.py:1-78]() |

```mermaid
graph TD
    subgraph "Python Space"
        A["absltest.TestCase"] -- "wraps" --> B["envpool.make_gym"]
        B -- "instantiates" --> C["GymnasiumEnvPool"]
        C -- "calls" --> D["pybind11 bindings"]
    end
    
    subgraph "C++ Space"
        D -- "executes" --> E["AsyncEnvPool"]
        E -- "manages" --> F["Env instances"]
        F -- "verifies" --> G["TArray results"]
    end
    
    subgraph "Validation Space"
        H["oracle.py"] -- "compares" --> C
        I["atari_env_test.cc"] -- "unit tests" --> F
    end
```
Sources: [envpool/make_test.py:130-162](), [envpool/mujoco/BUILD:172-209](), [envpool/python/protocol.py:33-38]()

## Test Organization

Tests in EnvPool are organized by environment type and test purpose. The build system uses Bazel, which defines test targets in `BUILD` files throughout the codebase.

- **Root Tests**: General API tests for the registration system and `envpool.make` [envpool/make_test.py:1-200]().
- **Environment Tests**: Located within environment subdirectories (e.g., `envpool/atari`, `envpool/mujoco`).
- **Dummy Environment**: A specialized `_DummyEnvPool` used for benchmarking the overhead of the EnvPool core without the complexity of a real simulation [envpool/dummy/dummy_py_envpool_test.py:23-28]().

Sources: [envpool/make_test.py:1-200](), [envpool/dummy/dummy_py_envpool_test.py:23-28]()

## Running Tests

### Bazel Test Suite
EnvPool tests are executed using Bazel. The test targets are defined in `BUILD` files throughout the codebase.

```bash
# Run all tests in the repository
bazel test //envpool/...

# Run specific environment tests (e.g., Atari)
bazel test //envpool/atari:atari_env_test

# Run the dummy benchmark test
bazel test //envpool/dummy:dummy_py_envpool_test
```

### Smoke Tests
The `_MakeTest` class in `envpool/make_test.py` performs "smoke tests" across all supported environment families. It iterates through `_FAMILY_SMOKE_TASKS` to ensure that at least one environment from every family (Atari, Box2D, MuJoCo, etc.) can be successfully created and stepped [envpool/make_test.py:65-96]().

Sources: [envpool/make_test.py:65-96](), [envpool/dummy/BUILD:38-59]()

## Specialized Test Types

### 1. Determinism and Seed Tests
These tests ensure that environments produce identical trajectories when given the same seed. For example, `AtariEnvTest.Seed` resets two separate `AtariEnvPool` instances with the same seed and compares their raw observation buffers bit-by-bit [envpool/atari/atari_env_test.cc:92-139]().

### 2. Alignment Tests (Oracles)
Alignment tests verify that EnvPool's implementation matches reference implementations (e.g., original MuJoCo Gym). 
- **Oracle Pattern**: EnvPool uses an `oracle.py` to run the reference environment side-by-side with EnvPool [envpool/mujoco/BUILD:69-78]().
- **Physics Consistency**: On Linux, oracle bindings use pinned MuJoCo libraries to prevent divergence due to compiler differences (e.g., Clang vs GCC) [envpool/mujoco/BUILD:72-76]().

### 3. Render Tests
Tests for pixel observations verify that the `OffscreenRenderer` correctly produces RGB arrays.
- `check_render`: A helper in `_MakeTest` that attempts to call `env.render()` and asserts the output is not None [envpool/make_test.py:162-171]().
- **Platform Handling**: Render tests are automatically skipped on platforms where offscreen rendering is unavailable (e.g., certain macOS/Windows runtimes for Robotics tasks) [envpool/make_test.py:177-187]().

Sources: [envpool/atari/atari_env_test.cc:92-139](), [envpool/make_test.py:162-187](), [envpool/mujoco/BUILD:69-78]()

## The Dummy Environment for Unit Testing

The `_DummyEnvPool` is a critical component for testing the EnvPool core architecture. It implements a minimal environment that does not simulate physics, allowing for:
- **Core Logic Validation**: Testing `EnvSpec` configuration, `StateBufferQueue`, and `ActionBufferQueue` [envpool/dummy/dummy_py_envpool_test.py:58-102]().
- **Overhead Benchmarking**: Measuring the maximum possible FPS the EnvPool threading model can achieve [envpool/dummy/dummy_py_envpool_test.py:103-133]().
- **Seeding Logic**: Verifying that `env_seed` overrides sequential seeding [envpool/dummy/dummy_py_envpool_test.py:157-191]().

Sources: [envpool/dummy/dummy_py_envpool_test.py:58-191](), [envpool/dummy/dummy_envpool.h:29-36]()

## CI/CD and Coverage Reporting

EnvPool uses GitHub Actions to automate testing across Linux (x64 and ARM64).

### Coverage Pipeline
The CI pipeline generates coverage reports for both C++ and Python code:
1. **Execution**: `bazel coverage //...` is run to collect data [ .github/workflows/test.yml:68-69]().
2. **Summary**: `scripts/coverage_summary.py` processes `lcov.info` to generate a Markdown summary and SVG badge [ .github/workflows/test.yml:72-78]().
3. **Site Generation**: `genhtml` creates a navigable HTML report uploaded to GitHub Pages [ .github/workflows/test.yml:85-94]().

### Linting and Tidy
- **Python**: `ruff check` and `ruff format` [ .github/workflows/lint.yml:28-33]().
- **C++**: `cpplint`, `clang-format`, and `clang-tidy` [ .github/workflows/lint.yml:34-39](), [ .github/workflows/clang-tidy.yml:61-63]().

Sources: [ .github/workflows/test.yml:66-94](), [ .github/workflows/lint.yml:28-55](), [ .github/workflows/clang-tidy.yml:1-90]()

## Writing New Environment Tests

When adding a new environment, follow these steps to ensure it is properly tested:

1. **Add to Smoke Tasks**: Add a representative task ID to `_FAMILY_SMOKE_TASKS` in `envpool/make_test.py` [envpool/make_test.py:65-96]().
2. **Implement C++ Unit Test**: Create a `<env>_test.cc` using `gtest` to verify internal state transitions and seeding [envpool/atari/atari_env_test.cc:1-200]().
3. **Define Bazel Targets**: Add `cc_test` and `py_test` targets in the local `BUILD` file, ensuring all assets (XMLs, ROMs) are included in the `data` attribute [envpool/mujoco/BUILD:190-209]().
4. **Alignment (Optional)**: If the environment has a reference implementation, add an alignment test to compare rewards and observations over a fixed number of steps.

```mermaid
flowchart LR
    A["New Env Implementation"] --> B["Add to _FAMILY_SMOKE_TASKS"]
    B --> C["Write C++ GTest"]
    C --> D["Define py_test in BUILD"]
    D --> E["Run bazel test //envpool/new_env/..."]
```
Sources: [envpool/make_test.py:65-96](), [envpool/mujoco/BUILD:172-209]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/clang-tidy.yml](.github/workflows/clang-tidy.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [AGENTS.md](AGENTS.md)
- [Makefile](Makefile)
- [docker/dev.dockerfile](docker/dev.dockerfile)
- [docker/release.dockerfile](docker/release.dockerfile)
- [docs/_static/render_samples/dmc-locomotion-humanoid.png](docs/_static/render_samples/dmc-locomotion-humanoid.png)
- [docs/_static/render_samples/dmc-locomotion-rodent.png](docs/_static/render_samples/dmc-locomotion-rodent.png)
- [docs/_static/render_samples/dmc-locomotion-soccer.png](docs/_static/render_samples/dmc-locomotion-soccer.png)
- [docs/content/build.rst](docs/content/build.rst)
- [envpool/workspace0.bzl](envpool/workspace0.bzl)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the EnvPool repository. It explains the automation processes that ensure code quality, test coverage, multi-platform compatibility, and automated release procedures.

For information about building EnvPool from source, see [Building EnvPool](4.1). For testing procedures, see [Testing](4.2).

## Overview

EnvPool utilizes GitHub Actions to automate three primary CI/CD workflows:

1.  **Lint**: Code style, quality checks, and license verification.
2.  **Test**: Comprehensive build, unit testing, and coverage reporting across Linux (x64/ARM64) and macOS.
3.  **Release**: Multi-platform matrix builds for Python wheels and publication to PyPI.

The diagram below associates high-level CI/CD stages with the specific GitHub Action workflows and Makefile targets that implement them:

### CI/CD Workflow Architecture

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline Architecture"
        direction TB
        PR["Pull Request / Push"] --> LintWF[".github/workflows/lint.yml"]
        PR --> TestWF[".github/workflows/test.yml"]
        
        subgraph "Linting & Quality"
            LintWF --> Ruff["make ruff / make py-format"]
            LintWF --> CppLint["make cpplint / make clang-format"]
            LintWF --> Bzl["make buildifier"]
            LintWF --> Lic["make addlicense"]
        end

        subgraph "Build & Test"
            TestWF --> BazelTest["make bazel-coverage"]
            TestWF --> ClangTidyWF[".github/workflows/clang-tidy.yml"]
            ClangTidyWF --> TidyTarget["make clang-tidy"]
        end

        subgraph "Release & Deployment"
            Merge["Merge to main / Tag v*"] --> ReleaseWF[".github/workflows/release.yml"]
            ReleaseWF --> MJLab["mjlab-codegen job"]
            MJLab --> LinuxBuild["release-linux job (Matrix: x86_64/aarch64)"]
            MJLab --> MacOSBuild["release-macos job (Matrix: py3.12-3.14)"]
            LinuxBuild --> PyPI["Publish to PyPI"]
            MacOSBuild --> PyPI
        end
    end
```
Sources: [.github/workflows/lint.yml:1-54](), [.github/workflows/test.yml:1-128](), [.github/workflows/release.yml:1-108](), [.github/workflows/clang-tidy.yml:1-89]()

## Configuration Files

The pipeline is managed through a combination of workflow definitions and a central `Makefile` that abstracts complex Bazel and environment setup commands.

| File | Purpose |
| :--- | :--- |
| [.github/workflows/lint.yml]() | Orchestrates Python, C++, and Bazel linting jobs. |
| [.github/workflows/test.yml]() | Handles Linux (x64 and ARM64) test suites and coverage reporting. |
| [.github/workflows/clang-tidy.yml]() | Dedicated workflow for C++ static analysis with cache management. |
| [.github/workflows/release.yml]() | Matrix build for multi-platform wheels (Linux, macOS, Windows). |
| [Makefile]() | Centralizes installation and execution logic for CI tools. |
| [docker/dev.dockerfile]() | Ubuntu 24.04 based environment for development and testing. |
| [docker/release.dockerfile]() | `manylinux_2_28` based environment for production wheel building. |

Sources: [Makefile:1-172](), [docker/dev.dockerfile:1-32](), [docker/release.dockerfile:1-35]()

## Lint Workflow

The lint workflow ensures adherence to the project's coding standards across all supported languages.

*   **Python**: Uses `ruff` for both linting (`make ruff`) and formatting checks (`make py-format`) [Makefile:131-135](). `mypy` is used for static type checking [Makefile:137-138]().
*   **C++**: Employs `cpplint` [Makefile:142-143]() and `clang-format` [Makefile:145-146]().
*   **Bazel**: Uses `buildifier` to maintain consistent formatting in `BUILD` and `.bzl` files [Makefile:150-151]().
*   **Legal**: `addlicense` verifies that the Garena Online Private Limited copyright header is present on all files [Makefile:96-97](), [.github/workflows/lint.yml:43-45]().

Sources: [.github/workflows/lint.yml:28-54](), [Makefile:129-151]()

## Test and Coverage Workflow

The test workflow is optimized for performance using Bazel's disk and repository caching. It runs on `ubuntu-24.04` (x64) and `ubuntu-24.04-arm` (ARM64) [.github/workflows/test.yml:18-20, 130-131]().

### Data Flow and Cache Management
The workflow utilizes `actions/cache` to persist Bazel state between runs, keyed by the `.bazelversion` and branch name [.github/workflows/test.yml:52-61]().

```mermaid
graph LR
    subgraph "GitHub Runner"
        A[Checkout] --> B[Setup Go/Java/Python]
        B --> C[Restore Bazel Cache]
        C --> D["make bazel-coverage"]
        D --> E[LCOV Report]
        E --> F[Coverage Summary]
        F --> G[Save Bazel Cache]
    end
    G -.-> H[(GitHub Actions Cache)]
    H -.-> C
```
Sources: [.github/workflows/test.yml:51-128]()

### Key Components
*   **Resource Management**: To prevent runner starvation, Bazel is restricted via `BAZEL_CI_RESOURCE_OPTS` to 2 jobs and 35% of HOST_RAM [.github/workflows/test.yml:28, 141-146]().
*   **Coverage Reporting**: The `bazel-coverage` target generates `.dat` files which are processed into `lcov.info` and a visual HTML report [Makefile:68-71](), [.github/workflows/test.yml:66-93]().
*   **Clang-Tidy**: A separate workflow runs `make clang-tidy`. It uses a custom resolver `scripts/clang_tidy_targets.py` to identify C++ files modified in the PR to minimize analysis time [Makefile:38, 161-170](), [.github/workflows/clang-tidy.yml:61-63]().

## Release Workflow

The release workflow is the most complex, handling cross-compilation and platform-specific dependencies like Qt.

### Matrix Strategy
The workflow builds for Python 3.12, 3.13, and 3.14 on Linux (x86_64 and aarch64) and macOS [.github/workflows/release.yml:53-59, 127-135]().

### Linux Production Environment
Linux wheels are built inside `manylinux_2_28` containers to ensure compatibility with `glibc 2.28` [docker/release.dockerfile:1]().
*   **Qt Bundling**: Since EnvPool environments like Procgen require Qt, a custom script `third_party/qt/build_release.sh` builds a minimal Qt 6.11.1 distribution from source inside the container [docker/release.dockerfile:18-19]().
*   **Auditwheel**: The `PYPI_WHEEL_REPAIR_COMMAND` uses `auditwheel repair` with specific exclusions for system GL libraries (`libEGL.so.1`, `libOpenGL.so.0`) to prevent MuJoCo loader conflicts [Makefile:32-33, 58]().

### Build Steps association with Code
1.  **MJLab Codegen**: Generates portable C++ build inputs for MyoSuite and MuJoCo tasks [.github/workflows/release.yml:19-46]().
2.  **Wheel Production**: Calls `make pypi-wheel` which triggers the `RELEASE_SETUP_TARGET` [Makefile:26, 97]().
3.  **Verification**: Runs `make release-test` to ensure the built wheel can be imported and environments can be instantiated [Makefile:101]().

Sources: [.github/workflows/release.yml:19-168](), [Makefile:25-59](), [docker/release.dockerfile:1-35]()

## Docker Environments

EnvPool maintains two primary Dockerfiles to standardize development and release:

### Development Docker (`docker/dev.dockerfile`)
*   **Base**: `nvidia/cuda:13.1.1-cudnn-devel-ubuntu24.04` [docker/dev.dockerfile:3]().
*   **Purpose**: Provides a full CUDA-enabled environment for local development and running the full test suite.
*   **Features**: Includes `zsh`, `tmux`, `bazelisk`, and `qt6-base-dev` [docker/dev.dockerfile:11-29]().

### Release Docker (`docker/release.dockerfile`)
*   **Base**: `quay.io/pypa/manylinux_2_28_x86_64` [docker/release.dockerfile:1]().
*   **Purpose**: Production wheel builds.
*   **Optimizations**: Pre-builds `vizdoom_bin` and `image_process_test` to cache C++ compilation artifacts [docker/release.dockerfile:32-33]().
*   **Qt Integration**: Sets `BAZEL_RULES_QT_DIR` and `WHEEL_LICENSE_DIR` to the custom-built Qt path [docker/release.dockerfile:20-21]().

Sources: [docker/dev.dockerfile:1-32](), [docker/release.dockerfile:1-35](), [docs/content/build.rst:155-183]()

---

# Page: Adding New Environments

# Adding New Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/content/contributing.rst](docs/content/contributing.rst)
- [docs/content/new_env.rst](docs/content/new_env.rst)
- [docs/index.rst](docs/index.rst)
- [docs/spelling_wordlist.txt](docs/spelling_wordlist.txt)
- [envpool/BUILD](envpool/BUILD)
- [envpool/atari/atari_env_test.cc](envpool/atari/atari_env_test.cc)
- [envpool/atari/registration.py](envpool/atari/registration.py)
- [envpool/dummy/BUILD](envpool/dummy/BUILD)
- [envpool/dummy/dummy_envpool.h](envpool/dummy/dummy_envpool.h)
- [envpool/dummy/dummy_envpool_test.cc](envpool/dummy/dummy_envpool_test.cc)
- [envpool/dummy/dummy_py_envpool_test.py](envpool/dummy/dummy_py_envpool_test.py)
- [envpool/entry.py](envpool/entry.py)
- [envpool/mujoco/dmc/registration.py](envpool/mujoco/dmc/registration.py)
- [envpool/mujoco/gym/mujoco_gym_envpool_test.cc](envpool/mujoco/gym/mujoco_gym_envpool_test.cc)
- [envpool/mujoco/gym/registration.py](envpool/mujoco/gym/registration.py)
- [envpool/mujoco/oracle.py](envpool/mujoco/oracle.py)
- [envpool/mujoco/robotics/registration.py](envpool/mujoco/robotics/registration.py)
- [envpool/procgen/registration.py](envpool/procgen/registration.py)
- [envpool/registration.py](envpool/registration.py)
- [envpool/vizdoom/registration.py](envpool/vizdoom/registration.py)
- [scripts/release_installed_wheel_smoke.py](scripts/release_installed_wheel_smoke.py)

</details>



This guide provides a step-by-step technical walkthrough for implementing and integrating a new C++ environment into EnvPool. EnvPool is designed as a C++-based batched environment pool that leverages a thread pool and pybind11 for high-performance RL environment parallelization [README.md:9-12]().

## Overview of the Integration Process

Adding a new environment involves three primary layers:
1.  **C++ Core Implementation**: Defining the environment logic and specifications using the `Env` and `EnvSpec` classes [docs/content/new_env.rst:4-6]().
2.  **C++ Registration**: Exporting the C++ classes to Python via `pybind11` and the `REGISTER` macro [docs/content/new_env.rst:54-56]().
3.  **Python Registration**: Registering the task in the global `EnvRegistry` to make it accessible via `envpool.make` [docs/content/new_env.rst:59-60]().

### Data Flow and Entity Mapping

The following diagram illustrates how natural language environment concepts map to specific C++ and Python entities within the codebase.

**Entity Mapping: Environment Concept to Code**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Task Definition"]
        B["Observation/Action Space"]
        C["Physics/Logic"]
        D["Configuration"]
    end

    subgraph "Code Entity Space (C++)"
        E["EnvSpec (C++ Class)"]
        F["Env (C++ Class)"]
        G["EnvFns (C++ Struct)"]
    end

    subgraph "Code Entity Space (Python)"
        H["EnvRegistry (Python)"]
        I["envpool.make()"]
    end

    A --> H
    B --> G
    C --> F
    D --> G
    G --> E
    E --> F
    H --> I
```
Sources: [docs/content/new_env.rst:74-107](), [envpool/registration.py:75-81]()

## 1. Defining the C++ Environment

The developer interface is primarily defined in `envpool/core/env.h` [docs/content/new_env.rst:4-6]().

### EnvSpec and EnvFns
The `EnvSpec` defines the metadata for the environment, including the configuration, state (observation) space, and action space. You define these by creating an `EnvFns` class [docs/content/new_env.rst:77-78]().

*   **`DefaultConfig()`**: Returns a dictionary of default parameters (e.g., `reward_threshold`) [docs/content/new_env.rst:85-87]().
*   **`StateSpec()`**: Defines the shapes and bounds of observations [docs/content/new_env.rst:88-94]().
*   **`ActionSpec()`**: Defines the shapes and bounds of actions [docs/content/new_env.rst:95-99]().

### The Env Class
The `Env` class contains the actual simulation logic. Key methods to implement include:
*   `Reset()`: Initializes the environment state.
*   `Step(Action)`: Updates the environment based on an action and returns a new state.

## 2. C++ Registration and Pybind11

Once the C++ classes are defined, they must be exposed to Python. This is typically done in a `.cc` file (e.g., `classic_control.cc`) using the `REGISTER` macro and pybind11 [docs/content/new_env.rst:54-56]().

**C++ to Python Binding Flow**
```mermaid
graph LR
    subgraph "C++ Implementation"
        spec["CartPoleEnvSpec"]
        env["CartPoleEnv"]
    end

    subgraph "Pybind11 Layer"
        reg["REGISTER(CartPoleEnvSpec, CartPoleEnv)"]
    end

    subgraph "Python Interface"
        py_spec["CartPoleEnvSpec (Python Object)"]
        py_pool["AsyncEnvPool (Python Object)"]
    end

    spec --> reg
    env --> reg
    reg --> py_spec
    reg --> py_pool
```
Sources: [docs/content/new_env.rst:54-56](), [envpool/registration.py:170-185]()

## 3. Python Registration

Python registration makes the environment discoverable by the `envpool.make` factory functions.

### The Registration Script
In each environment subfolder (e.g., `envpool/atari/`), a `registration.py` file calls the global `register` function [envpool/atari/registration.py:18-28]().

| Parameter | Description |
| :--- | :--- |
| `task_id` | The unique string identifier (e.g., `"CartPole-v1"`) [envpool/registration.py:85](). |
| `import_path` | The Python module path where the C++ bindings are located [envpool/registration.py:86](). |
| `spec_cls` | The name of the `EnvSpec` class exported by pybind11 [envpool/registration.py:87](). |
| `dm_cls` | The name of the `dm_env` compatible class [envpool/registration.py:88](). |
| `gymnasium_cls` | The name of the `Gymnasium` compatible class [envpool/registration.py:89](). |

### Entry Point
All environment registrations must be imported in `envpool/entry.py` to ensure they are loaded when `envpool` is imported [envpool/entry.py:14-36]().

Sources: [envpool/registration.py:75-103](), [envpool/entry.py:1-36]()

## 4. Asset Management

Environments requiring external files (ROMs, XMLs, meshes) must handle asset paths carefully to support different installation environments (e.g., pip wheels vs. source builds).

*   **`asset_base_path`**: This utility function in `envpool/registration.py` resolves the root directory for assets, checking environment variables like `ENVPOOL_ASSETS_PATH` or looking into split asset packages like `envpool_assets` [envpool/registration.py:51-72]().
*   **Split Assets**: Large assets (like MuJoCo models) are often distributed in separate packages such as `envpool-assets-mujoco-large` [scripts/release_installed_wheel_smoke.py:14-33]().

Sources: [envpool/registration.py:38-72](), [scripts/release_installed_wheel_smoke.py:14-82]()

## 5. Determinism and Validation

### Determinism Requirements
EnvPool requires environments to be deterministic given a seed. This is critical for reproducibility in RL.
*   Seeds are passed through the `EnvSpec` and should be used to initialize any internal random number generators (RNGs) within the C++ `Env` class [docs/content/new_env.rst:118]().

### The Oracle Validation Pattern
For complex environments (like MuJoCo), EnvPool uses an "Oracle" pattern for validation.
*   **Oracle**: A reference implementation (often the original Python-based environment) used to generate "golden" trajectories.
*   **Validation**: C++ unit tests or Python tests (e.g., `envpool/mujoco/oracle.py`) compare the output of the EnvPool implementation against the Oracle to ensure alignment in physics and logic [envpool/mujoco/oracle.py](), [envpool/dummy/dummy_envpool_test.cc]().

Sources: [docs/content/new_env.rst:116-123](), [envpool/registration.py:170-185](), [envpool/dummy/dummy_envpool_test.cc]()

## 6. Build System Integration (Bazel)

New environments must be added to the Bazel build system.
1.  **`BUILD` file**: Define `cc_library` for the C++ code and `py_library` for the registration [docs/content/new_env.rst:52-53]().
2.  **`envpool/BUILD`**: Add the new environment's registration target to the `//envpool:entry` dependencies to ensure it is included in the final package [envpool/BUILD:31-57]().

Sources: [docs/content/new_env.rst:40-48](), [envpool/BUILD:24-83]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/content/build.rst](docs/content/build.rst)
- [docs/content/new_env.rst](docs/content/new_env.rst)
- [docs/index.rst](docs/index.rst)
- [docs/spelling_wordlist.txt](docs/spelling_wordlist.txt)
- [envpool/BUILD](envpool/BUILD)
- [envpool/atari/BUILD](envpool/atari/BUILD)
- [envpool/atari/api_test.py](envpool/atari/api_test.py)
- [envpool/atari/atari_env.h](envpool/atari/atari_env.h)
- [envpool/atari/atari_envpool_test.py](envpool/atari/atari_envpool_test.py)
- [envpool/atari/registration.py](envpool/atari/registration.py)
- [envpool/core/action_buffer_queue_test.cc](envpool/core/action_buffer_queue_test.cc)
- [envpool/core/async_envpool.h](envpool/core/async_envpool.h)
- [envpool/core/state_buffer_queue.h](envpool/core/state_buffer_queue.h)
- [envpool/entry.py](envpool/entry.py)
- [envpool/mujoco/dmc/registration.py](envpool/mujoco/dmc/registration.py)
- [envpool/mujoco/gym/registration.py](envpool/mujoco/gym/registration.py)
- [envpool/mujoco/mujoco_egl_teardown_test.py](envpool/mujoco/mujoco_egl_teardown_test.py)
- [envpool/mujoco/myosuite/myosuite_oracle_probe.py](envpool/mujoco/myosuite/myosuite_oracle_probe.py)
- [envpool/mujoco/offscreen_renderer.cc](envpool/mujoco/offscreen_renderer.cc)
- [envpool/mujoco/offscreen_renderer.h](envpool/mujoco/offscreen_renderer.h)
- [envpool/mujoco/pixel_observation_test_utils.py](envpool/mujoco/pixel_observation_test_utils.py)
- [envpool/mujoco/robotics/registration.py](envpool/mujoco/robotics/registration.py)
- [envpool/procgen/registration.py](envpool/procgen/registration.py)
- [envpool/python/data.py](envpool/python/data.py)
- [envpool/python/dm_envpool.py](envpool/python/dm_envpool.py)
- [envpool/python/envpool.py](envpool/python/envpool.py)
- [envpool/python/protocol.py](envpool/python/protocol.py)
- [envpool/registration.py](envpool/registration.py)
- [envpool/vizdoom/registration.py](envpool/vizdoom/registration.py)
- [envpool/workspace0.bzl](envpool/workspace0.bzl)
- [scripts/release_installed_wheel_smoke.py](scripts/release_installed_wheel_smoke.py)
- [setup.py](setup.py)

</details>



This glossary defines technical terms, domain concepts, and abbreviations specific to the EnvPool codebase. It serves as a reference for engineers to understand the mapping between reinforcement learning (RL) abstractions and their C++ or Python implementations.

## Core Concepts

### AsyncEnvPool
The primary C++ class template that manages a collection of environment instances. It orchestrates the threading model, allowing for asynchronous execution where the number of environments can exceed the number of execution threads.
*   **Implementation**: Defined in `envpool/core/async_envpool.h`.
*   **Mechanism**: It uses internal queues to manage the flow of actions and states between the Python interface and the C++ environment instances.

### EnvSpec
A specification object that defines the configuration, state space, and action space for an environment family.
*   **C++ Side**: `EnvSpec` is a template class in `envpool/core/async_envpool.h` that uses a "Functions" class (e.g., `AtariEnvFns` in [envpool/atari/atari_env.h:50-89]()) to define default configs and metadata.
*   **Python Side**: The `EnvSpec` protocol in [envpool/python/protocol.py:37-108]() provides access to `observation_space` and `action_space` in various formats (Gymnasium, dm_env).

### StateBufferQueue & ActionBufferQueue
Thread-safe lock-free queues used to pass data between the user-facing `send`/`recv` calls and the internal thread pool workers.
*   **ActionBufferQueue**: Holds actions sent by the agent until a worker thread is available to step the environment [envpool/core/async_envpool.h]().
*   **StateBufferQueue**: Holds the resulting states (observations, rewards, etc.) until the agent calls `recv` [envpool/core/async_envpool.h]().

### REGISTER
A C++ macro used to expose environment implementations to the EnvPool registry. This allows the Python layer to instantiate C++ environments by string ID.
*   **Usage**: Typically found in `registration.cc` files within environment subdirectories (e.g., [envpool/atari/registration.py:16-16]()).

---

## Data Flow and Interaction

The following diagram illustrates the lifecycle of an action as it moves from the Python `step` call into the C++ core and back as a state.

### Action to State Pipeline
```mermaid
graph LR
    subgraph "Python Space"
        A["envpool.step(action)"] --> B["EnvPool._send(action)"]
        G["EnvPool._recv()"] <-- F["State Results"]
    end

    subgraph "C++ Core Space"
        B --> C["ActionBufferQueue"]
        C --> D["Thread Pool Worker"]
        D --> E["Env::Step / Env::Reset"]
        E --> F["StateBufferQueue"]
    end
    
    style A fill:none,stroke-width:2px
    style G fill:none,stroke-width:2px
    style D fill:none,stroke-dasharray: 5 5
```
**Sources:** [envpool/python/protocol.py:184-192](), [envpool/core/async_envpool.h](), [envpool/python/envpool.py:151-175]()

---

## Domain Terms

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Task ID** | A unique string identifier for an environment (e.g., `"Pong-v5"`). | [envpool/registration.py:85-85]() |
| **Frame Skip** | The number of internal simulator steps performed for every one agent action. | [envpool/atari/atari_env.h:54-54]() |
| **Stack Num** | The number of consecutive frames stacked together to form a single observation. | [envpool/atari/atari_env.h:54-54]() |
| **Zero-copy** | The design principle of moving data between C++ and Python (via `pybind11`) without redundant memory allocation. | [envpool/core/async_envpool.h]() |
| **From Pixels** | A configuration flag for MuJoCo environments to return RGB images instead of low-dimensional states. | [envpool/registration.py:108-108]() |
| **Sync/Async Mode** | Sync mode waits for all envs to finish stepping; Async mode returns as soon as `batch_size` envs are ready. | [README.md:38-38]() |

---

## System Components Mapping

This diagram bridges the high-level system components with the specific code entities that implement them.

### Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Concept"
        Registry["Environment Registry"]
        Protocol["API Protocols"]
        Backend["C++ Backend"]
        Assets["Asset Management"]
    end

    subgraph "Code Entity Space"
        Registry --- R_Class["EnvRegistry (envpool/registration.py)"]
        Protocol --- P_Gym["GymnasiumEnvPool (envpool/python/protocol.py)"]
        Protocol --- P_DM["DMEnvPool (envpool/python/protocol.py)"]
        Backend --- B_Async["AsyncEnvPool (envpool/core/async_envpool.h)"]
        Backend --- B_Env["Env (envpool/core/env.h)"]
        Assets --- A_Func["asset_base_path (envpool/registration.py)"]
    end
```
**Sources:** [envpool/registration.py:75-81](), [envpool/python/protocol.py:24-28](), [envpool/core/async_envpool.h](), [envpool/atari/atari_env.h:94-94]()

---

## Technical Abbreviations

*   **ALE**: Arcade Learning Environment. The C++ engine behind Atari games [envpool/atari/atari_env.h:29-29]().
*   **DMC**: DeepMind Control Suite. A set of MuJoCo-based continuous control tasks [envpool/registration.py:44-44]().
*   **EGL**: Embedded-System Graphics Library. Used for hardware-accelerated offscreen rendering in MuJoCo [Makefile:32-32]().
*   **NUMA**: Non-Uniform Memory Access. EnvPool optimizes performance by considering CPU affinity in large multi-core systems [README.md:9-9]().
*   **XLA**: Accelerated Linear Algebra. EnvPool provides a JAX-compatible interface for compiled execution [README.md:45-45]().

**Sources:**
*   [envpool/atari/atari_env.h:29-135]()
*   [envpool/registration.py:38-72]()
*   [envpool/python/protocol.py:1-223]()
*   [envpool/python/envpool.py:1-175]()
*   [README.md:1-77]()
*   [Makefile:1-172]()