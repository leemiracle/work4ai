<!-- source: DeepWiki mcp.deepwiki.com · repo PufferAI/PufferLib · page 7 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [build.sh](build.sh)
- [config/chess.ini](config/chess.ini)
- [config/default.ini](config/default.ini)
- [config/robocode.ini](config/robocode.ini)
- [ocean/craftax/constants.h](ocean/craftax/constants.h)
- [ocean/freeway/freeway.h](ocean/freeway/freeway.h)
- [ocean/osrs/encounters/inferno/encounter_inferno_player_actions.inc](ocean/osrs/encounters/inferno/encounter_inferno_player_actions.inc)
- [ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc](ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc)
- [ocean/osrs/osrs_render.h](ocean/osrs/osrs_render.h)
- [ocean/osrs/tests/test_inferno_attack_styles.c](ocean/osrs/tests/test_inferno_attack_styles.c)
- [resources/freeway/tex_car_body.png](resources/freeway/tex_car_body.png)
- [resources/freeway/tex_car_wheels.png](resources/freeway/tex_car_wheels.png)
- [resources/freeway/tex_truck_body.png](resources/freeway/tex_truck_body.png)
- [resources/freeway/tex_truck_wheels.png](resources/freeway/tex_truck_wheels.png)
- [src/algo.cu](src/algo.cu)
- [src/ini.h](src/ini.h)
- [src/ocean.cu](src/ocean.cu)
- [src/protein.cu](src/protein.cu)
- [src/puffercpu.c](src/puffercpu.c)
- [src/pufferenv.h](src/pufferenv.h)
- [src/pufferl.cu](src/pufferl.cu)

</details>



This page provides definitions for codebase-specific terminology, architectural patterns, and domain concepts used throughout PufferLib. It serves as a technical reference for onboarding engineers to understand the mapping between high-level reinforcement learning concepts and their specific implementations in the PufferLib repository.

---

## Core System Terms

### PuffeRL
The primary training orchestrator. In the current architecture, this refers to the backend created via `create_pufferl` which manages the lifecycle of a training run, including experience collection (rollouts) and PPO optimization.
*   **Implementation**: `create_pufferl` and associated methods in the C++ backend `_C` or `pufferlib.torch_pufferl` [src/pufferl.cu:1-3562]().
*   **Data Flow**: It coordinates between vectorized environments and the policy model to perform `rollouts` and `train` steps [src/pufferl.cu:1-3562]().

### Vectorization (VecEnv)
The subsystem responsible for running multiple environment instances in parallel. PufferLib uses a specialized C-backed vectorization layer for high performance.
*   **Key Logic**: Managed via `pufferenv.h` which defines buffer layouts and environment initialization [src/pufferenv.h:21-31]().
*   **Configuration**: Defined in the `[vec]` section of INI files, controlling `total_agents`, `num_buffers`, and `num_threads` [config/default.ini:31-33]().

### BPTT Horizon
Backpropagation Through Time horizon. In PufferLib, this refers to the sequence length (`horizon`) used for training recurrent policies.
*   **Configuration**: Configured in the `[train]` section of INI files [config/default.ini:101]().
*   **Usage**: It determines the temporal dimension `TT` in policy forward passes [src/pufferl.cu:1-3562]().

### Policy Architecture (Encoder/Decoder Split)
A strict convention where models are split into an `encoder` (perception), a `network` (recurrent/core logic), and a `decoder` (action heads and value function).
*   **Base Classes**: `Encoder`, `Decoder`, and `Network` structs define the interfaces [src/algo.cu:23-77]().
*   **Components**: Custom encoders/decoders can be defined per environment, e.g., `create_nethack_encoder` [src/ocean.cu:57]().
*   **Recurrent Cores**: `MinGRU` is a common recurrent unit used in the `Network` struct [src/algo.cu:1-1747]().

**Training Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Experience Collection"]
        B["Optimization Step"]
        C["Recurrent Sequence"]
    end

    subgraph "Code Entity Space"
        A --> D["RolloutBuf (src/pufferl.cu)"]
        D --> E["VecEnv (src/pufferenv.h)"]
        B --> F["Muon Optimizer (src/algo.cu)"]
        F --> G["PPO Loss (src/algo.cu)"]
        C --> H["horizon (config/default.ini)"]
        H --> I["Network.forward (src/algo.cu)"]
    end
```
*Sources: [src/pufferl.cu:1-3562](), [src/pufferenv.h:21-31](), [config/default.ini:31-33, 101](), [src/algo.cu:23-77,1-1747](), [src/ocean.cu:57]()*

---

## Environment & Binding Terms

### Ocean Environments
High-performance simulation environments written in C/C++. They are designed for zero-copy interaction with the training hardware.
*   **Binding Pattern**: Uses a standard `puf_*` API defined in `pufferenv.h` to interface the C simulation with PufferLib's vectorization [src/pufferenv.h:44-50]().
*   **Initialization**: `puf_init` is called with `Dict` kwargs for configuration [src/pufferenv.h:44]().

### Grid System / Spatial Partitioning
Techniques used in Ocean environments (like `Drive` or `Grid`) to optimize collision detection and observations.
*   **Example**: OSRS environments use tile-based rendering and collision detection [ocean/osrs/osrs_render.h:35-36]().

### Craftax Parity
The verification process for the C-ported version of Craftax to ensure it matches the original JAX implementation exactly.
*   **Verification**: Ensures the C implementation behaves identically to the reference JAX version [src/ocean.cu:53]().

**Environment Binding Architecture**
```mermaid
graph LR
    subgraph "C Backend (ocean/)"
        ENV_STRUCT["Env Struct (pufferenv.h)"]
        PUF_STEP["puf_step()"]
        PUF_RESET["puf_reset()"]
        PUF_RENDER["puf_render()"]
        PUF_LOG["puf_log()"]
    end

    subgraph "Binding Layer (src/pufferenv.h)"
        PUF_INIT["puf_init(Env*, Dict*)"]
        AGENT_STRUCT["Agent Struct (pufferenv.h)"]
    end

    subgraph "Configuration (config/)"
        INI_CONFIG["INI Files (default.ini, robocode.ini)"]
        DICT_KWARGS["Dict kwargs (src/ini.h)"]
    end

    ENV_STRUCT <--> PUF_INIT
    PUF_STEP <--> AGENT_STRUCT
    PUF_RESET <--> AGENT_STRUCT
    PUF_RENDER <--> ENV_STRUCT
    PUF_LOG <--> ENV_STRUCT
    INI_CONFIG --> DICT_KWARGS
    DICT_KWARGS --> PUF_INIT
```
*Sources: [src/pufferenv.h:21-31, 44-50](), [src/ini.h:11-24](), [config/default.ini:70-73](), [config/robocode.ini:35-51](), [ocean/osrs/osrs_render.h:35-36](), [src/ocean.cu:53]()*

---

## Hyperparameter & Sweep Terms

### Protein (Method)
The default Bayesian optimization method used in PufferLib sweeps. It employs Gaussian Process models to suggest optimal hyperparameters.
*   **Configuration**: Set via `metric` and `goal` in the `[sweep]` section [config/default.ini:113-115]().
*   **Implementation**: Core logic for Gaussian Process and acquisition functions is in `src/protein.cu` [src/protein.cu:1-1271]().

### Space
A class representing a searchable hyperparameter range. It handles the transformation between "Natural" values and "Normalized" values used by optimization algorithms.
*   **Types**: `SPACE_LINEAR`, `SPACE_LOG`, `SPACE_POW2`, `SPACE_LOGIT` [src/protein.cu:31-36]().
*   **Normalization**: `space_normalize` and `space_unnormalize` functions handle transformations between raw values and the `[-1, 1]` normalized range [src/protein.cu:59-85]().

### Rollout/Train Buffers
C-side structures that hold experience data and training state, often transposed for performance.
*   **RolloutBuf**: Stores `observations`, `actions`, `rewards`, etc., in `(horizon, agents)` layout [src/pufferl.cu:1-3562]().
*   **TrainGraph**: Transposed layout `(B, T)` for efficient training operations [src/pufferl.cu:1-3562]().

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **SPS** | Steps Per Second. The primary throughput metric. | [src/pufferl.cu:1-3562]() |
| **Pareto Front** | The set of trials where no other trial is better in all objectives. | [config/default.ini:120]() |
| **Distribution** | The mathematical prior for a hyperparameter (e.g., `uniform_pow2`). | [config/default.ini:124-226]() |
| **Dict kwargs** | Key-value pairs passed to environments for configuration, parsed from INI files. | [src/ini.h:11-24](), [src/pufferenv.h:44]() |
| **bf16 observations** | Brain Floating Point 16-bit observations, used for memory and compute efficiency. | [src/pufferenv.h:59-81](), [src/pufferl.cu:49-56]() |
| **cudagraphs** | CUDA Graphs, used to capture and replay sequences of CUDA operations for reduced overhead. | [config/default.ini:19]() |
| **async pipelining** | A Cleanba-style actor/learner pipelining where rollouts use a stale actor snapshot while the learner trains. | [config/default.ini:28-29]() |
| **hist_policy** | Historical policies, used in self-play for opponents. | [config/default.ini:37-40]() |
| **bot ladder** | A sequence of scripted bots used for evaluating policy performance. | [config/default.ini:58-61](), [config/robocode.ini:23-25]() |
| **domain randomization (DR)** | Varying environment parameters during training to improve generalization. | [config/default.ini:71](), [config/robocode.ini:36]() |
| **V-trace** | An off-policy correction algorithm for actor-critic methods. | [config/default.ini:103-105]() |
| **Ocean** | The collection of high-performance C/C++ environments in PufferLib. | [src/ocean.cu:1-92]() |
| **PufferNet** | The neural network architecture used in PufferLib, typically comprising Encoder, Network, and Decoder. | [src/algo.cu:1-1747]() |
| **lab mode** | A debugging mode for environments, often with visualizers. | [ocean/osrs/osrs_render.h:34]() |
| **encounter** | A specific scenario or sub-environment within a larger environment, particularly in OSRS. | [ocean/osrs/osrs_render.h:25]() |
| **curriculum** | A sequence of tasks or environment configurations designed to progressively increase difficulty. | [config/robocode.ini:32-33]() |
| **action mask** | A boolean array indicating which actions are valid in the current state. | [src/pufferenv.h:29](), [src/puffercpu.c:180-192]() |

*Sources: [src/protein.cu:1-1271](), [config/default.ini:113-115, 124-226](), [src/pufferl.cu:1-3562](), [src/ini.h:11-24](), [src/pufferenv.h:29, 44, 59-81](), [config/default.ini:19, 28-29, 37-40, 58-61, 71, 103-105](), [config/robocode.ini:23-25, 32-33, 36](), [src/ocean.cu:1-92](), [src/algo.cu:1-1747](), [ocean/osrs/osrs_render.h:25, 34](), [src/puffercpu.c:180-192]()*

---

## Build System Jargon

### Build.sh
The primary entry point for compiling PufferLib's C extensions and standalone environment binaries.
*   **Modes**: Supports `--cu` (CUDA environment), `--float` (float32 precision), `--debug`, `--web` (Emscripten), `--profile`, and `--cpu` (CPU play/eval binary) [build.sh:5-18]().
*   **Linking**: Handles static linking of `Raylib` and `Box2D` [build.sh:120-131]().

### _C (Compiled Backend)
The shared object produced by the build system that contains the high-performance training loop and environment bindings.
*   **Loading**: The `ENV_HEADER` macro is used to include the specific environment's header or CUDA file during compilation [src/pufferl.cu:65]().

*Sources: [build.sh:1-33, 120-131](), [src/pufferl.cu:65]()*