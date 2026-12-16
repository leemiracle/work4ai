<!-- source: DeepWiki mcp.deepwiki.com · repo sail-sg/envpool · page 1 Overview · fetched 2026-11-13 -->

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

