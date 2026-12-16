<!-- source: DeepWiki mcp.deepwiki.com · repo sail-sg/envpool · page 2 Architecture · fetched 2026-11-13 -->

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

