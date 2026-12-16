<!-- source: DeepWiki mcp.deepwiki.com · repo sail-sg/envpool · page 5 Glossary · fetched 2026-11-13 -->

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