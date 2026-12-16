# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build.sh](build.sh)
- [config/chess.ini](config/chess.ini)
- [config/default.ini](config/default.ini)
- [config/robocode.ini](config/robocode.ini)
- [ocean/pong/pong.h](ocean/pong/pong.h)
- [src/algo.cu](src/algo.cu)
- [src/ini.h](src/ini.h)
- [src/ocean.cu](src/ocean.cu)
- [src/protein.cu](src/protein.cu)
- [src/pufferenv.h](src/pufferenv.h)
- [src/pufferl.cu](src/pufferl.cu)

</details>



PufferLib 5c is a high-performance, pure C/CUDA reinforcement learning framework designed to train tiny, super-human models in seconds [README.md:4](). Unlike previous Python/PyTorch architectures, PufferLib 5c compiles the simulation environment directly into the trainer binary via preprocessor definitions (`ENV_HEADER`), unifying rollout collection, advantage computation, PPO updates, and neural network forward/backward passes into an integrated C/CUDA pipeline [src/pufferl.cu:64-66](), [build.sh:23]().

The framework is driven by hierarchical INI configuration files [config/default.ini:1-29](), managed via command-line interface verbs (`train`, `eval`, `match`, `sweep`) [build.sh:23](), and features the comprehensive **Ocean** environment suite [src/ocean.cu:1-84]().

## System Architecture

PufferLib 5c replaces multi-process Python bridges with a tightly integrated C/CUDA architecture. The system compiles environment logic and tensor operations together, executing rollouts and training epochs entirely on device or through optimized host threads.

**PufferLib 5c High-Level Architecture**

```mermaid
graph TB
    subgraph "Configuration System"
        INI["INI Configuration<br/>config/default.ini"]
    end

    subgraph "Compilation Pipeline"
        Build["Build Script<br/>build.sh"]
        EnvHeader["Environment Header<br/>ENV_HEADER"]
    end

    subgraph "C/CUDA Training Stack"
        PuffeRL["PuffeRL Loop<br/>src/pufferl.cu"]
        Algo["Neural Kernels & GEMM<br/>src/algo.cu"]
        Protein["Bayesian Sweeps<br/>src/protein.cu"]
    end

    subgraph "Ocean Subsystem"
        OceanEnvs["Ocean Environments<br/>ocean/"]
        EnvAPI["Environment Contract<br/>src/pufferenv.h"]
    end

    INI -->|drives parameters| PuffeRL
    Build -->|selects| EnvHeader
    EnvHeader -->|implements| EnvAPI
    OceanEnvs -->|compiles into| PuffeRL
    PuffeRL -->|uses kernels| Algo
    PuffeRL -->|optimizes via| Protein
```

The training lifecycle is coordinated by `src/pufferl.cu`, which instantiates rollout buffers, manages asynchronous actor-learner pipelining, and executes CUDA graphs [src/pufferl.cu:1-3562](). Neural network primitives, including `puf_mm` GEMM operations and custom activation functions, reside in `src/algo.cu` [src/algo.cu:1-1747]().

Sources: [src/pufferl.cu:1-66](), [src/algo.cu:1-150](), [config/default.ini:1-30]()

## Core Components and Child Pages

PufferLib 5c is organized into modular subsystems covering setup, configuration, execution engines, and a vast environment catalog. Detailed documentation for each subsystem is maintained on the following child pages:

- **[Getting Started](#1.1)** — Covers building environments with `./build.sh ENV`, CLI verbs (`train`, `eval`, `match`, `sweep`), command-line config overrides, CPU play binaries, and Emscripten web builds.
- **[Repository Layout](#1.2)** — Provides a tour of top-level directories including `src/`, `ocean/`, `config/`, `resources/`, `tests/`, and `vendor/`.

Sources: [build.sh:1-50](), [config/default.ini:1-30]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build.sh](build.sh)
- [config/chess.ini](config/chess.ini)
- [config/default.ini](config/default.ini)
- [config/robocode.ini](config/robocode.ini)
- [ocean/pong/pong.h](ocean/pong/pong.h)
- [src/algo.cu](src/algo.cu)
- [src/ini.h](src/ini.h)
- [src/ocean.cu](src/ocean.cu)
- [src/protein.cu](src/protein.cu)
- [src/pufferenv.h](src/pufferenv.h)
- [src/pufferl.cu](src/pufferl.cu)

</details>



## Purpose and Scope

This document provides technical instructions for building, running, and configuring PufferLib. It covers compiling environments via the build script (`build.sh`), executing core CLI verbs (`train`, `eval`, `match`, `sweep`), overriding configuration keys from the command line, and generating CPU play binaries and WebAssembly builds.

---

## Building PufferLib (`./build.sh`)

PufferLib uses a compiled-in environment model where a single reinforcement learning environment is bound directly into the execution binary via `ENV_HEADER` [src/pufferl.cu:64-65](). The compilation pipeline is orchestrated by `build.sh` [build.sh:1-24]().

```bash
./build.sh ENV [OUT] [--cu] [--float] [--debug] [--cpu] [--web] [--profile]
```

### Build Flags and Modes
* `ENV`: The target environment directory name under `ocean/` (e.g., `breakout`, `pong`, `robocode`) [build.sh:5]().
* `OUT`: Optional custom output binary name (defaults to `./puffer` or `./ENV`) [build.sh:5-6,31-35]().
* `--cu`: Compiles a GPU-resident environment (`ENV_HEADER=ocean/ENV/ENV.cu`) [build.sh:7]().
* `--float`: Switches precision from `__nv_bfloat16` to 32-bit float (`-DPRECISION_FLOAT`) [src/pufferl.cu:40-56](), [build.sh:9,42]().
* `--debug`: Compiles with `-O0 -g` and enables address/undefined sanitizers on CPU builds [build.sh:14,44,87]().
* `--cpu`: Builds an optimized standalone play/eval binary (`./ENV`) using the C inference engine [build.sh:10,47]().
* `--web`: Produces an Emscripten WebAssembly build in `build/web/ENV/` [build.sh:15,45,121-126]().
* `--profile`: Compiles with kernel profiling hooks enabled [build.sh:18,46]().

### Build Pipeline Architecture

```mermaid
graph TD
    subgraph "CLI_Input"
        BUILD_SH["build.sh script"]
        ENV_ARG["ENV arg: breakout / robocode"]
        MODE_FLAG["Mode Flags: --cpu / --cu / --web"]
    end

    subgraph "Compilation_Substrate"
        PUFFERL_CU["src/pufferl.cu"]
        ENV_HDR["ENV_HEADER (ocean/ENV/ENV.h or .cu)"]
        COMPILER["nvcc / clang compiler"]
    end

    subgraph "Output_Binaries"
        PUFFER_EXE["./puffer (Trainer binary)"]
        CPU_EXE["./ENV (Play / Eval binary)"]
        WEB_DIR["build/web/ENV/ (Wasm files)"]
    end

    BUILD_SH --> ENV_ARG
    BUILD_SH --> MODE_FLAG
    ENV_ARG --> PUFFERL_CU
    MODE_FLAG --> PUFFERL_CU
    PUFFERL_CU --> ENV_HDR
    ENV_HDR --> COMPILER
    COMPILER --> PUFFER_EXE
    COMPILER --> CPU_EXE
    COMPILER --> WEB_DIR
```
Sources: `build.sh:1-51`, `src/pufferl.cu:64-65`

---

## Running the CLI Verbs (`train`, `eval`, `match`, `sweep`)

Once compiled, the resulting binary executes one of four primary command-line verbs [build.sh:23]():

```bash
./puffer train|eval|match|sweep [--section.key=value ...]
```

1. **`train`**: Initializes the VecEnv worker threads, RolloutBuf asynchronous actor/learner pipelining [config/default.ini:25-28](), and executes PPO training epochs over `total_timesteps` [config/default.ini:81]().
2. **`eval`**: Loads a model checkpoint (`load_model_path`) and runs evaluation episodes without gradient updates [config/default.ini:11-13]().
3. **`match`**: Evaluates historical policy pools or scripted bot ladders configured under `[selfplay]` and `[bot_eval]` [config/default.ini:42-67]().
4. **`sweep`**: Executes Bayesian hyperparameter optimization using the Gaussian-Process (`src/protein.cu`) engine across defined search spaces [config/default.ini:112-226](), [src/protein.cu:1-13]().

Sources: `build.sh:23`, `config/default.ini:1-227`, `src/protein.cu:1-13`

---

## Overriding Configuration Keys from Command Line

PufferLib loads runtime hyperparameters hierarchically from INI files (`config/default.ini` merged with per-environment overrides like `config/robocode.ini`) [config/default.ini:1](), [config/robocode.ini:1]() via the parser implemented in `src/ini.h` [src/ini.h:164-168]().

Any configuration key belonging to sections such as `[base]`, `[vec]`, `[train]`, `[policy]`, or `[env]` can be overridden directly from the command line using dot-notation:

```bash
./puffer train --train.learning_rate=0.0005 --vec.total_agents=2048 --env.dr=0.5
```

### Configuration Resolution Flow

```mermaid
graph TD
    subgraph "INI_Configuration"
        DEF_INI["config/default.ini"]
        ENV_INI["config/robocode.ini"]
    end

    subgraph "Parsing_Substrate"
        INI_PARSE["Ini struct (src/ini.h)"]
        DICT_MAP["Dict struct (src/ini.h)"]
        CLI_ARGS["Command-line Overrides (--section.key=val)"]
    end

    subgraph "Runtime_Consumption"
        PUFF_LOOP["src/pufferl.cu (PPO Rollout/Train)"]
        PROTEIN_OPT["src/protein.cu (GP Hyperparameter Sweep)"]
    end

    DEF_INI --> INI_PARSE
    ENV_INI --> INI_PARSE
    INI_PARSE --> DICT_MAP
    CLI_ARGS --> DICT_MAP
    DICT_MAP --> PUFF_LOOP
    DICT_MAP --> PROTEIN_OPT
```
Sources: `config/default.ini:1-122`, `config/robocode.ini:1-50`, `src/ini.h:11-24,164-168`

---

## CPU Play Binaries and Web Builds

### CPU Play Binaries
Building with the `--cpu` flag compiles an optimized standalone executable (e.g., `./pong`, `./osrs_inferno`) [build.sh:10-12,47](). These binaries embed the dependency-free C inference engine (`src/puffercpu.c`) and Raylib rendering hooks (`puf_render`), allowing human play, keyboard/mouse input handling, and policy visualization without a GPU or Python runtime [src/pufferenv.h:48](), [ocean/pong/pong.h:111-127]().

### Web Builds
Building with `--web` invokes Emscripten to generate a WebAssembly package [build.sh:15,45,121-126](). The build process bundles the environment C code, Raylib WebAssembly port (`vendor/minshell.html`), and pre-trained weights into `build/web/ENV/`, which can be deployed directly for browser-based inference [build.sh:15-17]().

Sources: `build.sh:10-17,45-47,121-126`, `src/pufferenv.h:44-49`, `ocean/pong/pong.h:111-127`

---

# Page: Repository Layout

# Repository Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ocean/craftax/constants.h](ocean/craftax/constants.h)
- [ocean/freeway/freeway.h](ocean/freeway/freeway.h)
- [resources/freeway/tex_car_body.png](resources/freeway/tex_car_body.png)
- [resources/freeway/tex_car_wheels.png](resources/freeway/tex_car_wheels.png)
- [resources/freeway/tex_truck_body.png](resources/freeway/tex_truck_body.png)
- [resources/freeway/tex_truck_wheels.png](resources/freeway/tex_truck_wheels.png)
- [resources/trailer/architecture](resources/trailer/architecture)
- [resources/trailer/architecture.c](resources/trailer/architecture.c)
- [resources/trailer/plot_scale.c](resources/trailer/plot_scale.c)
- [resources/trailer/puffer5.c](resources/trailer/puffer5.c)
- [resources/trailer/shots/loop.png](resources/trailer/shots/loop.png)
- [resources/trailer/trailer](resources/trailer/trailer)
- [src/puffercpu.c](src/puffercpu.c)
- [vendor/minshell.html](vendor/minshell.html)

</details>



This page provides a comprehensive tour of the top-level directories in the PufferLib codebase, detailing the organization of source files, environment suites, configuration templates, asset pipelines, testing harnesses, and vendored dependencies.

---

## 1. Core Source Directory (`src/`)

The `src/` directory contains the foundational C and CUDA runtime engines, training loops, neural network primitives, optimization routines, and CPU fallback interpreters. 

Key files and subsystems housed within `src/`:
* **CPU Inference Runtime (`src/puffercpu.c`)**: Implements a dependency-free C inference engine capable of loading flat floating-point tensor weight files via `load_weights` and executing tensor operations such as `_linear`, `_conv2d`, `_embedding`, and `_multidiscrete` sampling `[src/puffercpu.c:20-192]()`.
* **Environment Contract (`src/pufferenv.h`)**: Defines the unified `Env`, `Agent`, and `Log` data structures and the `puf_*` function pointer contracts shared across all Ocean environments.
* **Rollout and Training Stack (`src/pufferl.cu`, `src/algo.cu`)**: Houses the CUDA-resident PPO training loops, asynchronous worker pipelining, and custom fused neural network kernels.
* **Bayesian Optimization (`src/protein.cu`)**: Implements the Gaussian-Process-based hyperparameter search engine.
* **Sweep Visualizer (`src/constellation.c`)**: Provides the dual-mode data aggregation and Raylib-based 2D/3D scatter dashboard runtime.

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["CPU Inference Engine"]
    B["Environment Contract"]
    C["Training Loop & PPO"]
    D["Hyperparameter Sweeps"]
    end

    subgraph "Code Entity Space"
    A --> E["load_weights src/puffercpu.c:20-40"]
    A --> F["_linear src/puffercpu.c:71-81"]
    A --> G["_multidiscrete src/puffercpu.c:181-192"]
    B --> H["pufferenv.h"]
    C --> I["src/pufferl.cu"]
    C --> J["src/algo.cu"]
    D --> K["src/protein.cu"]
    end
```
Sources: `[src/puffercpu.c:1-192]()`

---

## 2. Environment Suite (`ocean/`)

The `ocean/` directory contains roughly 90 diverse reinforcement learning environments implemented in C, ranging from small classic arcade games to massive multi-agent simulations and faithful ports. Each environment adheres strictly to the `pufferenv.h` specification.

Notable families include:
* **Arcade & Classic Games**: High-speed benchmark environments such as `ocean/freeway/freeway.h`, implementing custom game loops, agent structures (`FreewayPlayer`), and enemy tracking (`FreewayEnemy`) `[ocean/freeway/freeway.h:51-76]()`.
* **Large Game Ports**: Complex structured environments like `ocean/craftax/`, which defines comprehensive configuration structures (`SmoothGenConfig`, `DungeonConfig`), asset enumerations (`BlockType`), and achievement maps (`Achievement`) `[ocean/craftax/constants.h:52-256]()`.
* **Specialized Suites**: The OSRS tick-accurate combat simulator suite (`ocean/osrs/`), robotics/physics controls (`ocean/drone/`, `ocean/robot_arm/`), and board games (`ocean/chess/`).

```mermaid
graph TD
    subgraph "Natural Language Space"
    L1["Arcade Environments"]
    L2["Complex Game Ports"]
    L3["Tick-Accurate Sims"]
    end

    subgraph "Code Entity Space"
    L1 --> M1["freeway.h ocean/freeway/freeway.h:51-115"]
    L2 --> M2["constants.h ocean/craftax/constants.h:52-156"]
    L2 --> M3["Achievement ocean/craftax/constants.h:184-252"]
    L3 --> M4["ocean/osrs/"]
    end
```
Sources: `[ocean/craftax/constants.h:1-256](), [ocean/freeway/freeway.h:1-210]()`

---

## 3. Configuration Directory (`config/`)

The `config/` directory stores INI-formatted configuration files that drive every training run, environment initialization, evaluation benchmark, and hyperparameter sweep. 

* **`default.ini`**: The master configuration blueprint containing sections for `[base]`, `[vec]`, `[selfplay]`, `[bot_eval]`, `[env]`, `[policy]`, `[train]`, and `[sweep]`.
* **Per-Environment INI Files**: Specialized overrides tailored to specific Ocean environments (e.g., matching Craftax, NetHack, or OSRS parameters) which inherit from and override the root defaults.

Sources: `[.gitignore:1-199]()`

---

## 4. Resources and Shaders (`resources/`)

The `resources/` directory maintains static assets, level binary maps, textures, and custom shaders required by Raylib-based rendering clients and trailers.

* **Asset Trees**: Directory trees storing domain-specific files such as car body textures `[resources/freeway/tex_car_body.png:1-4]()`, truck components `[resources/freeway/tex_truck_wheels.png:1-4]()`, and OSRS map manifests.
* **Trailers and Visualizers**: Source programs like `resources/trailer/architecture.c` and `resources/trailer/puffer5.c` that render real-time architectural diagrams and record promotional captures.

```mermaid
graph TD
    subgraph "Natural Language Space"
    R1["Asset Manifests & Textures"]
    R2["Raylib Architecture Trailers"]
    end

    subgraph "Code Entity Space"
    R1 --> S1["tex_car_body.png resources/freeway/tex_car_body.png:1-4"]
    R1 --> S2["tex_truck_wheels.png resources/freeway/tex_truck_wheels.png:1-4"]
    R2 --> S3["architecture.c resources/trailer/architecture.c:1-189"]
    R2 --> S4["puffer5.c resources/trailer/puffer5.c:1-110"]
    end
```
Sources: `[resources/trailer/architecture.c:1-189](), [resources/trailer/puffer5.c:1-110](), [resources/freeway/tex_car_body.png:1-4]()`

---

## 5. Testing Suite (`tests/`)

The `tests/` directory houses the Python-based API tests, CUDA kernel correctness verification scripts (checking `protein`, PPO loss functions, advantage calculations, and observation encoders), environment parity harnesses, and microbenchmark utilities.

Sources: `[.gitignore:1-199]()`

---

## 6. Vendored Dependencies (`vendor/`)

The `vendor/` directory contains third-party headers, build utilities, and single-file libraries integrated directly into the repository to ensure a self-contained compilation pipeline.

* Includes headers such as `collections-c`, Raylib auxiliary files, Khronos group definitions (`KHR`), and browser runtime entrypoints like `vendor/minshell.html` for Emscripten web deployments.

Sources: `[.gitignore:1-199]()`

---

# Page: Training Core

# Training Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.sh](build.sh)
- [src/algo.cu](src/algo.cu)
- [src/ini.h](src/ini.h)
- [src/ocean.cu](src/ocean.cu)
- [src/protein.cu](src/protein.cu)
- [src/pufferenv.h](src/pufferenv.h)
- [src/pufferl.cu](src/pufferl.cu)

</details>



The Training Core is PufferLib's high-performance C and CUDA training stack located in `src/`. It manages everything from vectorized environment rollout collection and asynchronous actor-learner pipelining to GPU-accelerated neural network kernels, Bayesian hyperparameter optimization, self-play policy pools, and lightweight CPU inference runtimes. 

This page provides a high-level overview of the training stack components. For detailed technical specifications, algorithms, and implementation deep dives, refer to the respective child pages linked below.

---

## PuffeRL Rollout and Training Loop

The rollout and training loop orchestrates experience collection and gradient updates. Implemented primarily in `src/pufferl.cu`, it manages structures like `RolloutBuf` [src/pufferl.cu:220-232], VecEnv worker threads, asynchronous actor-learner pipelining, CUDA graphs, and the core PPO update sequence. 

Environments step concurrently while GPU kernels evaluate policies, maximizing hardware utilization. Once rollouts fill the horizon, advantages are computed and mini-batch PPO epochs optimize the network parameters.

For details, see [PuffeRL Rollout and Training Loop](#2.1).

### Diagram: Rollout and Training Loop Architecture

```mermaid
graph TB
    subgraph "RolloutCollection [src/pufferl.cu]"
        RolloutBuf["RolloutBuf"]
        VecEnvWorkers["VecEnvWorkerThreads"]
        AsyncPipeline["AsyncActorLearnerPipelining"]
    end
    
    subgraph "OptimizationSequence [src/pufferl.cu]"
        CudaGraphs["CUDAGraphs"]
        AdvantageCompute["AdvantageComputation"]
        PPOEpochs["PPOTrainingEpochs"]
    end
    
    RolloutBuf --> VecEnvWorkers
    VecEnvWorkers --> AsyncPipeline
    AsyncPipeline --> CudaGraphs
    CudaGraphs --> AdvantageCompute
    AdvantageCompute --> PPOEpochs
```
Sources: [src/pufferl.cu:220-252](), [build.sh:5-23]()

---

## Neural Architecture and CUDA Kernels

Neural network primitives, custom encoders, decoders, and loss functions are implemented in `src/algo.cu`. This module provides high-throughput matrix multiplication primitives (`puf_mm`, `puf_mm_tn`, `puf_mm_nn`) [src/algo.cu:118-146], MinGRU prefix-scan forward and backward kernels, fused PPO loss computations [src/algo.cu:67-77], Generalized Advantage Estimation (GAE), and the Muon optimizer.

Custom encoders for complex environments (such as OSRS and NetHack) interface directly with these primitives via standardized function pointer tables (`Encoder`, `Decoder`, `Network`) [src/algo.cu:23-77].

For details, see [Neural Architecture and CUDA Kernels](#2.2).

### Diagram: Neural Architecture and Kernel Subsystems

```mermaid
graph TB
    subgraph "KernelPrimitives [src/algo.cu]"
        PufMM["puf_mm"]
        MinGRU["MinGRU_PrefixScan"]
        FusedLoss["ppo_loss_fwd_bwd"]
        Optimizer["MuonOptimizer"]
    end
    
    subgraph "ModelStructures [src/algo.cu]"
        EncoderStruct["EncoderStruct"]
        DecoderStruct["DecoderStruct"]
        NetworkStruct["NetworkStruct"]
    end
    
    EncoderStruct --> PufMM
    NetworkStruct --> MinGRU
    FusedLoss --> Optimizer
    DecoderStruct --> PufMM
```
Sources: [src/algo.cu:23-146](), [src/ocean.cu:55-84]()

---

## Protein Hyperparameter Sweeps

Automated hyperparameter optimization is handled by `src/protein.cu`, which implements a Gaussian-Process (Matern-3/2 kernel) Bayesian optimizer [src/protein.cu:109-131]. It exposes suggest/observe interfaces, evaluates acquisition functions over search spaces declared in INI configuration files [protein.cu:38-49], and supports robust multi-run management.

For details, see [Protein Hyperparameter Sweeps](#2.3).

Sources: [src/protein.cu:38-131]()

---

## Self-Play, Policy Pools and Bot Ladders

PufferLib supports multi-agent and competitive training via historical policy pools, multi-policy vectorization, opponent resampling, and scripted bot evaluation ladders. These features are configured through `[selfplay]` and `[bot_eval]` sections in the configuration system and executed natively in the training loops.

For details, see [Self-Play, Policy Pools and Bot Ladders](#2.4).

Sources: [src/pufferenv.h:51-57](), [build.sh:23-23]()

---

## PufferCPU Inference Runtime

For lightweight deployment, embedded evaluation, and web execution, `src/puffercpu.c` provides a dependency-free C inference engine. It handles weight loading, linear, convolutional, and embedding layers, MinGRU recurrence, and multidiscrete action sampling without requiring a PyTorch or CUDA runtime.

For details, see [PufferCPU Inference Runtime](#2.5).

Sources: [build.sh:10-17](), [src/pufferenv.h:33-40]()

---

# Page: PuffeRL Rollout and Training Loop

# PuffeRL Rollout and Training Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.sh](build.sh)
- [src/algo.cu](src/algo.cu)
- [src/ini.h](src/ini.h)
- [src/ocean.cu](src/ocean.cu)
- [src/protein.cu](src/protein.cu)
- [src/pufferenv.h](src/pufferenv.h)
- [src/pufferl.cu](src/pufferl.cu)
- [tests/test_league.py](tests/test_league.py)
- [tests/test_pufferl_train.py](tests/test_pufferl_train.py)

</details>



The `src/pufferl.cu` file implements the high-performance C/CUDA rollout, advantage computation, and PPO training loop for PufferLib. It manages synchronous or asynchronous experience collection, tensor layout transpositions (`RolloutBuf` vs training layout), CUDA graph acceleration, mixed-precision (`bf16` / `float32`) casting, checkpointing, and logging.

---

## 1. Rollout Buffer and Memory Allocator Architecture

The training orchestrator manages contiguous memory allocations for model parameters, activation buffers, rollout history, and gradients using a custom flat-memory `Allocator` structure [src/pufferl.cu:220-232](). 

### Data Flow and Buffer Mapping

```mermaid
graph TB
    subgraph "Core_Allocator [src/pufferl.cu]"
        Allocator_Struct["struct Allocator [L226]"]
        AllocEntry["struct AllocEntry [L220]"]
        alloc_register["alloc_register() [L244]"]
    end

    subgraph "Tensor Layouts"
        RolloutBuf["RolloutBuf (T, B, ...)"]
        TrainGraph["TrainGraph (B, T, ...)"]
        Prec["Prec Tensor [L87]"]
    end

    Allocator_Struct --> AllocEntry
    Allocator_Struct --> alloc_register
    alloc_register -. registers .-> Prec
    Prec --> RolloutBuf
    Prec --> TrainGraph
```
Sources: [src/pufferl.cu:67-91](), [src/pufferl.cu:220-252]()

### Buffer Specifications

| Structure / Type | Code Symbol | Layout & Dimensions | Role |
| :--- | :--- | :--- | :--- |
| **Precision Tensor** | `Prec` | `(..., d0, d1)` | Generic device tensor using `precision_t` (either `__nv_bfloat16` or `float`) [src/pufferl.cu:40-56](), [src/pufferl.cu:87-90](). |
| **Allocator** | `Allocator` | Flat byte pointer (`mem`) + `AllocEntry` array | Registers, aligns (16-byte boundaries), and allocates model weights, activations, and gradient buffers contiguously [src/pufferl.cu:226-243](). |
| **Rollout Buffer** | `RolloutBuf` | `(T, B, ...)` | Horizon `T` by Batch `B` storage optimized for sequential environment step writes [src/pufferl.cu:51-124](). |

Sources: [src/pufferl.cu:40-90](), [src/pufferl.cu:220-252]()

---

## 2. VecEnv Worker Threads and Async Actor/Learner Pipelining

Environment execution is driven by vectorized environment structures defined via environment headers (`ENV_HEADER`) [src/pufferl.cu:65]() and managed through OpenMP worker threads or CUDA device execution backends.

```mermaid
sequenceDiagram
    participant Env as "VecEnv Worker / puf_step"
    participant Buf as "RolloutBuf"
    participant Net as "PufferNet Policy"
    participant Learner as "PPO Optimizer"

    loop Rollout Phase
        Env->>Buf: Write observations (bf16/float)
        Net->>Buf: Compute actions & values
        Buf->>Env: Step environment (puf_step)
    end
    Note over Buf, Learner: Async Pipelining & Transpose
    Buf->>Learner: Transpose (T, B) -> (B, T)
    Learner->>Learner: Advantage & PPO Update
```
Sources: [src/pufferl.cu:65](), [src/pufferl.cu:148-217]()

- **Environment Binding**: The environment header is conditionally included at compile time (`-DENV_HEADER`) [src/pufferl.cu:64-65]().
- **Casting Kernels**: Device kernels (`cast`, `cast_rew_term`) handle fast conversion between raw environment formats (`unsigned char`, `float`, `__nv_bfloat16`) and training precision (`precision_t`) [src/pufferl.cu:155-217]().

Sources: [src/pufferl.cu:64-66](), [src/pufferl.cu:155-217]()

---

## 3. CUDA Graphs and Optimization Sequence

Once rollouts are collected across horizon steps, data is transposed and prepared for optimization. The execution pipeline follows a strict sequence:

1. **Rollout Collection**: Synchronous or asynchronous step execution storing observations, actions, rewards, and terminal flags into rollout buffers.
2. **Advantage Computation**: Fused CUDA kernels compute Generalized Advantage Estimation (GAE) and V-trace corrections.
3. **Transpose Phase**: Re-indexing tensor layouts from Rollout format `(T, B)` to Training format `(B, T)` to ensure contiguous memory access patterns for recurrent models and linear layers.
4. **PPO Update Sequence**: Minibatch-based optimization iterations invoking fused loss functions and optimizers (such as Muon or AdamW).
5. **CUDA Graphs**: Static computational graphs capture repeatable forward/backward kernel launches to eliminate CPU dispatch overhead.

```mermaid
graph TD
    Rollout["RolloutCollection"] --> Advantage["AdvantageComputation"]
    Advantage --> Transpose["LayoutTranspose_TB_to_BT"]
    Transpose --> CUDAGraphs["CUDAGraphCapture"]
    CUDAGraphs --> PPOUpdate["PPOUpdateSequence"]
```
Sources: [src/pufferl.cu:40-153](), [src/algo.cu:118-160]()

Sources: [src/pufferl.cu:40-153](), [src/algo.cu:118-160]()

---

## 4. Checkpointing and Logging

The training loop periodically exports states and logs performance metrics:

- **Logging (`puf_log`)**: Aggregates episode returns, lengths, policy entropy, value loss, KL divergence, and clipping fractions.
- **Checkpointing**: Serializes model parameter buffers managed by the `Allocator` structure directly to disk, preserving weight tensors and optimizer states across runs.
- **Metrics Tracking**: Interfaces with host-side structures to compute Steps Per Second (SPS), GPU utilization via NVML, and memory consumption.

Sources: [src/pufferl.cu:220-252](), [src/pufferenv.h:44-50]()

---

# Page: Neural Architecture and CUDA Kernels

# Neural Architecture and CUDA Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.sh](build.sh)
- [ocean/moba/moba.h](ocean/moba/moba.h)
- [profile.sh](profile.sh)
- [src/algo.cu](src/algo.cu)
- [src/ini.h](src/ini.h)
- [src/ocean.cu](src/ocean.cu)
- [src/protein.cu](src/protein.cu)
- [src/pufferenv.h](src/pufferenv.h)
- [src/pufferl.cu](src/pufferl.cu)
- [tests/point_linear_max_kernel.cu](tests/point_linear_max_kernel.cu)
- [tests/point_linear_max_reference.py](tests/point_linear_max_reference.py)
- [tests/profile_kernels.cu](tests/profile_kernels.cu)
- [tests/test_muon.py](tests/test_muon.py)
- [tests/test_point_linear_max.py](tests/test_point_linear_max.py)

</details>



## Purpose and Scope

This page covers the core neural network architecture and high-performance CUDA primitives implemented in `src/algo.cu` and related training infrastructure. PufferLib bypasses standard deep learning frameworks during training loops by utilizing custom CUDA kernels for GEMM operations via `puf_mm` primitives, MinGRU prefix-scan forward and backward passes, Encoder/Decoder vtables and architecture construction, fused PPO loss functions (`ppo_loss_fwd_bwd`), GAE/V-trace advantage estimation, and the Muon optimization algorithm [src/algo.cu:1-1747]().

---

## 1. GEMM Primitives and `src/algo.cu` Architecture

PufferLib defines dense row-major General Matrix Multiplication (GEMM) wrappers around cuBLAS in `src/algo.cu` [src/algo.cu:104-146](). These primitives fold leading tensor dimensions into the batch/row dimension (`M` or `K`), enabling seamless multi-dimensional tensor contractions without explicit reshaping.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Forward Linear Projection"] --> B["Transpose Weight Backward"]
        B --> C["Asynchronous Side-Stream GEMM"]
    end
    subgraph "Code Entity Space [src/algo.cu]"
        D["puf_mm(Prec* a, Prec* b, Prec* out)"] --> E["puf_mm_tn(Prec* a, Prec* b, Prec* out, ..., cublasHandle_t handle)"]
        E --> F["puf_mm_tn_async_after(Prec* a, Prec* b, Prec* out, cudaStream_t main_stream)"]
        F --> G["puf_dw_join(cudaStream_t consumer)"]
    end
    A -.-> D
    B -.-> E
    C -.-> F
```

### Key GEMM Functions
*   `puf_mm`: Computes $C = \alpha \cdot A \times B^T + \beta \cdot C$ where leading dimensions of tensor $A$ are folded into $M$ [src/algo.cu:118-125]().
*   `puf_mm_tn`: Computes $C = \alpha \cdot A^T \times B + \beta \cdot C$ where tensor $A$ is transposed ($M \times K$) [src/algo.cu:128-136]().
*   `puf_mm_nn`: Computes non-transposed matrix multiplication $C = \alpha \cdot A \times B + \beta \cdot C$ [src/algo.cu:138-146]().
*   `puf_mm_tn_async_after` & `puf_dw_join`: Queue weight gradient ($dW$) computations asynchronously on a dedicated side stream (`g_dw_stream`) overlapping with activation backward passes on the main stream [src/algo.cu:148-159]().

Sources: [src/algo.cu:104-170]()

---

## 2. MinGRU Prefix-Scan Forward and Backward

PufferLib incorporates MinGRU architectures to model sequential memory efficiently. The forward and backward passes rely on parallel prefix-scan kernels implemented across horizons to avoid sequential bottlenecks.

```mermaid
graph TD
    subgraph "Code Entity Space [src/algo.cu & tests/profile_kernels.cu]"
        A["mingru_gate"] --> B["PrefixScan fwd scan_h"]
        B --> C["PrefixScan bwd grad_combined"]
        C --> D["Gradient Flow Backpropagation"]
    end
```

### Architecture Details
*   The gating mechanism (`mingru_gate`) fuses update and reset operations over hidden states ($B \times H$) [tests/profile_kernels.cu:140-144]().
*   `PrefixScan` structures manage memory layouts for sequence horizons ($T$), batch dimensions ($B$), and hidden units ($H$), executing parallel scans for training sweeps [tests/profile_kernels.cu:156-195]().

Sources: [tests/profile_kernels.cu:140-195]()

---

## 3. Encoder, Decoder, and Custom Ocean Integration

The PufferNet architecture relies on clean virtual function tables (vtables) defined via `Encoder`, `Decoder`, and `Network` structs in `src/algo.cu` [src/algo.cu:23-77](). Environments plug into this system by overriding initialization, parameter registration, rollout, and training hooks [src/algo.cu:5-22]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Environment Observation"] --> B["Custom Encoder (e.g., NetHack, Craftax, OSRS)"]
        B --> C["Core Linear/Attention Layers"]
        C --> D["Decoder (Policy/Value Heads)"]
    end
    subgraph "Code Entity Space [src/ocean.cu & src/algo.cu]"
        E["create_custom_encoder(Encoder* enc)"] --> F["create_nethack_encoder / create_craftax_encoder"]
        F --> G["Encoder struct { forward, backward, init_weights }"]
        G --> H["Decoder struct { forward, backward, continuous }"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```

### Vtable Definitions
*   `Encoder`: Encapsulates `forward`, `backward`, `init_weights`, `reg_params`, and `reg_train` function pointers alongside input/output dimensions [src/algo.cu:23-33]().
*   `Decoder`: Manages policy distribution heads (discrete/continuous), logstd parameters, and value estimations [src/algo.cu:44-55]().
*   `create_custom_encoder`: Selects environment-specific encoders based on compilation flags such as `PUFFER_NETHACK`, `PUFFER_CRAFTAX`, `PUFFER_NMMO3`, and `PUFFER_OSRS_INFERNO` [src/ocean.cu:56-84]().

Sources: [src/algo.cu:1-77](), [src/ocean.cu:56-92]()

---

## 4. Fused PPO Loss, GAE, and V-Trace

To maximize cache locality and reduce VRAM bandwidth overhead, PufferLib fuses Proximal Policy Optimization (PPO) loss calculations and Generalized Advantage Estimation (GAE) into specialized CUDA kernels [profile.sh:73-89]().

### Loss and Advantage Pipeline
*   `ppo_loss_fwd_bwd`: Computes clipped surrogate policy gradients, value function loss, and entropy bonuses in a single pass over rollout batches [profile.sh:73]().
*   Advantage estimation (`puff_advantage` / GAE) computes returns and temporal difference residuals directly on device buffers [profile.sh:89]().

Sources: [profile.sh:73-89]()

---

## 5. Muon Optimizer

Muon is a high-performance optimizer designed to perform orthogonal updates on hidden weight matrices via Newton-Schulz iteration.

```mermaid
graph TD
    subgraph "Code Entity Space [src/muon.cu]"
        A["Gradient Accumulation"] --> B["ncclAllReduce (Multi-GPU Sync)"]
        B --> C["Nesterov Momentum Application"]
        C --> D["5th-Order Newton-Schulz Orthogonalization"]
        D --> E["Weight Parameter Update"]
    end
```

### Orthogonalization Process
*   The optimizer computes the zero-power of the gradient matrix using fixed Newton-Schulz coefficients to ensure stable gradient updates [tests/test_muon.py:57-72]().
*   Integrated directly into C/CUDA training loops with multi-GPU support via NCCL communication primitives.

Sources: [tests/test_muon.py:57-72]()

---

## 6. Kernel Profiling Infrastructure

Performance tuning is verified using NVIDIA Nsight Systems (`nsys`) and the companion profiling script `profile.sh` [profile.sh:1-12]().

### Kernel Categories
`profile.sh` exports SQLite traces from CUPTI activity data, categorizing kernel execution times into logical buckets:

| Group Name | Kernel Keywords | Description |
| :--- | :--- | :--- |
| `matmul` | `gemm`, `Gemm`, `GEMM`, `cublasLt`, `xmma` | cuBLAS matrix multiplications [profile.sh:68-71]() |
| `ppo_loss` | `ppo_loss`, `ppo_var_mean`, `ppo_loss_reduce` | Fused PPO loss and statistics [profile.sh:73-74]() |
| `mingru` | `mingru`, `scan`, `add_kernel` | MinGRU prefix-scan and gates [profile.sh:75-76]() |
| `muon` | `muon`, `newton`, `ns_step` | Muon orthogonalization steps [profile.sh:77-78]() |
| `advantage` | `advantage`, `puff_advantage`, `gae` | GAE and V-trace calculations [profile.sh:89-90]() |

Sources: [profile.sh:1-112]()

---

# Page: Protein Hyperparameter Sweeps

# Protein Hyperparameter Sweeps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.sh](build.sh)
- [config/chess.ini](config/chess.ini)
- [config/default.ini](config/default.ini)
- [config/robocode.ini](config/robocode.ini)
- [src/algo.cu](src/algo.cu)
- [src/ini.h](src/ini.h)
- [src/ocean.cu](src/ocean.cu)
- [src/protein.cu](src/protein.cu)
- [src/pufferenv.h](src/pufferenv.h)
- [src/pufferl.cu](src/pufferl.cu)
- [tests/test_protein.cu](tests/test_protein.cu)
- [tests/test_protein_sweep.cu](tests/test_protein_sweep.cu)
- [tests/test_sweep.py](tests/test_sweep.py)
- [tests/test_sweep_hyper.py](tests/test_sweep_hyper.py)

</details>



## Purpose and Scope

This document provides a technical specification for PufferLib's hyperparameter optimization subsystem, implemented in `src/protein.cu` [src/protein.cu:1-1271]() and configured via `[sweep]` INI sections [config/default.ini:112-226](). The system uses a GPU-accelerated Gaussian Process (GP) Bayesian optimizer with Matern-3/2 and linear composite kernels to explore complex hyperparameter spaces, execute suggest-observe interfaces, and optimize reinforcement learning agent configurations.

---

## 1. Search-Space Declaration in INI Sections

Hyperparameter search spaces are declared hierarchically in INI configuration files (such as `config/default.ini` [config/default.ini:112-226]() and `config/robocode.ini` [config/robocode.ini:72-140]()). The global `[sweep]` section establishes master constraints and evaluation metrics, while individual subsections define specific hyperparameter bounds, distributions, and scaling rules.

### Configuration Syntax and Distribution Types

Each parameter sweep subsection uses the naming convention `[sweep.section.parameter]`. The C/C++ parser and Python bindings interpret these keys into `Space` structures defined in `src/protein.cu` [src/protein.cu:38-43]().

**Natural Language to Code Entity Mapping**
```mermaid
graph TB
    subgraph "Natural Language Space"
        NLConfig[""Default INI Configuration File<br/>config/default.ini""]
        NLSweepSection[""Global Sweep Settings<br/>[sweep] metric, goal, max_runs""]
        NLParamSub[""Parameter Subsections<br/>[sweep.train.learning_rate]""]
    end

    subgraph "Code Entity Space [src/protein.cu & config/default.ini]"
        IniParser[""ini.h Parser Logic<br/>puf_ini_read_line / dict_set""]
        SpaceTypeEnum[""SpaceType Enum<br/>SPACE_LINEAR, SPACE_LOG, SPACE_POW2, SPACE_LOGIT""]
        SpaceStruct[""Space Struct<br/>type, min, max, scale, is_integer [src/protein.cu:38-43]""]
        SweepSpaceStruct[""SweepSpace Struct<br/>spaces*, num, cost_idx, optimize_direction [src/protein.cu:44-49]""]
    end

    NLConfig --> NLSweepSection
    NLConfig --> NLParamSub
    NLSweepSection --> IniParser
    NLParamSub --> IniParser
    IniParser --> SpaceTypeEnum
    SpaceTypeEnum --> SpaceStruct
    SpaceStruct --> SweepSpaceStruct
```

**Sources:** [config/default.ini:112-226](), [src/protein.cu:31-49](), [src/ini.h:1-250]()

### Supported Distributions and Transformations

The optimizer supports four primary distribution types, mapping raw hyperparameter values to and from normalized interpolation domains `[-1, 1]`:

| Distribution Type | INI String Value | SpaceType Enum | Transformation Function |
|-------------------|------------------|----------------|-------------------------|
| **Linear** | `uniform` / `int_uniform` | `SPACE_LINEAR` | Identity scaling [src/protein.cu:52-57]() |
| **Log-normal** | `log_normal` | `SPACE_LOG` | Base-10 logarithm (`log10f(v)`) [src/protein.cu:52-57]() |
| **Power-of-2** | `uniform_pow2` | `SPACE_POW2` | Base-2 logarithm with rounding (`log2f(v)`) [src/protein.cu:52-57]() |
| **Logit-normal** | `logit_normal` | `SPACE_LOGIT` | Logit scaling (`log10f(1.0f - v)`) [src/protein.cu:52-57]() |

Normalization and unnormalization logic converts parameter values [src/protein.cu:59-85]():

```c
static inline float space_normalize(const Space *s, float value) {
    if (s->type == SPACE_LOGIT) {
        value = fmaxf(s->min, fminf(value, s->max));
    }
    float t = space_fwd(s->type, value);
    float lo = space_fwd(s->type, s->min);
    float hi = space_fwd(s->type, s->max);
    return 2.0f * ((t - lo) / (hi - lo)) - 1.0f;
}
```[src/protein.cu:59-67]()

**Sources:** [config/default.ini:112-226](), [src/protein.cu:31-85]()

---

## 2. Gaussian-Process Bayesian Optimizer Architecture (`src/protein.cu`)

The core optimization engine in `src/protein.cu` constructs Gaussian Process (GP) regression models using Matern-3/2 and linear composite kernels executing directly on CUDA devices [src/protein.cu:109-131]().

### Kernel Execution and Covariance Computation

The GP kernel combines a dot-product linear term with a Matern-3/2 distance metric [src/protein.cu:109-131]():

```cuda
__global__ void matern32lin_k_kernel(const float *__restrict__ X1,
        const float *__restrict__ X2, float *__restrict__ K,
        const float *__restrict__ inv_ells, int n, int m, int d, float sigma_f,
        float diag_noise, float offset) {
    int col = blockIdx.x * GP_BLOCK + threadIdx.x;
    int row = blockIdx.y * GP_BLOCK + threadIdx.y;
    if (row >= n || col >= m) {
        return;
    }
    float dot = 0.0, r2 = 0.0;
    for (int k = 0; k < d; k++) {
        float xr = X1[row * d + k], xc = X2[col * d + k];
        dot += xr * xc;
        float diff = (xr - xc) * inv_ells[k];
        r2 += diff * diff;
    }
    float u = sqrt(3.0) * sqrt(r2);
    float val = sigma_f * (dot + offset + (1.0 + u) * exp(-u));
    if (diag_noise != 0.0 && row == col) {
        val += diag_noise;
    }
    K[col * n + row] = val;
}
```[src/protein.cu:109-131]()

### Fused Marginals and Gradients

To optimize kernel hyperparameters efficiently, `src/protein.cu` implements fused Marginal Log-Likelihood (MLL) gradient kernels that compute parameter partial derivatives in shared memory [src/protein.cu:149-188]():

```cuda
__global__ void matern32lin_mll_grad_fuse(const float *__restrict__ X,
        const float *__restrict__ alpha, const float *__restrict__ Kinv,
        const float *__restrict__ inv_ells, int n, int d, float sigma_f,
        float offset, float *__restrict__ out_partials) {
    extern __shared__ float sh[];
    int col = blockIdx.x * GP_BLOCK + threadIdx.x;
    int row = blockIdx.y * GP_BLOCK + threadIdx.y;
    int tid = threadIdx.y * GP_BLOCK + threadIdx.x;
    int nthreads = GP_BLOCK * GP_BLOCK;
    int nsum = d + 2;
    // ... reduction logic ...
}
```[src/protein.cu:153-188]()

**Optimization Data Flow**
```mermaid
graph TD
    subgraph "GPU Kernel Execution [src/protein.cu]"
        XInput[""Normalized Hyperparameters (X1, X2)<br/>[src/protein.cu:109-112]""]
        KernelExec[""matern32lin_k_kernel<br/>Matern-3/2 + Linear Kernel""]
        GramMatrix[""Gram Covariance Matrix (K)<br/>[src/protein.cu:126-131]""]
        Cholesky[""cusolverDn Spotrs / Cholesky Factorization<br/>[src/protein.cu:190-202]""]
        FusedGrad[""matern32lin_mll_grad_fuse<br/>Hyperparameter Gradients [src/protein.cu:153-188]""]
    end

    XInput --> KernelExec
    KernelExec --> GramMatrix
    GramMatrix --> Cholesky
    Cholesky --> FusedGrad
```

**Sources:** [src/protein.cu:100-202]()

---

## 3. Sweep Suggest/Observe Interface

The Protein optimizer interacts with the training orchestrator through a standard suggest-observe cycle. 

- **`suggest(args)`**: Evaluates acquisition functions across candidate hyperparameter samples, factoring in predicted scores and computational costs, and returns a populated configuration dictionary [tests/test_sweep.py:85-88]().
- **`observe(args, score, cost)`**: Records the outcome of a training run, appending the observed performance and duration to the success observations buffer and triggering GP model retraining when thresholds are met [tests/test_sweep.py:104](), [tests/test_sweep_hyper.py:122]().

**Sources:** [tests/test_sweep.py:50-106](), [tests/test_sweep_hyper.py:118-128]()

---

## 4. Sweep Tests and Verification

The repository includes dedicated test harnesses to verify GP training convergence, kernel correctness, and suggestion validity.

- **`tests/test_protein.cu`**: Tests low-level CUDA Gaussian Process operations, matrix inversions, and Matern kernel evaluations.
- **`tests/test_protein_sweep.cu`**: Verifies end-to-end sweep suggestion and observation loops on device buffers.
- **`tests/test_sweep.py`** & **`tests/test_sweep_hyper.py`**: Python-side regression tests verifying Bayesian optimization convergence on synthetic tasks (linear, log, and percentile tasks) [tests/test_sweep.py:20-49](), [tests/test_sweep_hyper.py:93-155]().

**Sources:** [tests/test_sweep.py:1-182](), [tests/test_protein.cu:1-50](), [tests/test_protein_sweep.cu:1-50]()

---

# Page: Self-Play, Policy Pools and Bot Ladders

# Self-Play, Policy Pools and Bot Ladders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/chess.ini](config/chess.ini)
- [config/default.ini](config/default.ini)
- [config/robocode.ini](config/robocode.ini)
- [ocean/robocode/agent_common.h](ocean/robocode/agent_common.h)
- [ocean/robocode/agent_drussgt.h](ocean/robocode/agent_drussgt.h)
- [ocean/robocode/agent_hawk_on_fire.h](ocean/robocode/agent_hawk_on_fire.h)
- [ocean/robocode/agent_raiko.h](ocean/robocode/agent_raiko.h)
- [ocean/robocode/bot_tournament.c](ocean/robocode/bot_tournament.c)
- [ocean/robocode/bots.h](ocean/robocode/bots.h)
- [ocean/robocode/robocode.h](ocean/robocode/robocode.h)
- [tests/test_league.py](tests/test_league.py)
- [tests/test_pufferl_train.py](tests/test_pufferl_train.py)

</details>



PufferLib provides a high-performance infrastructure for multi-agent self-play, historical policy pools, and scripted bot evaluation ladders. The system handles asynchronous policy updates, multi-policy vectorization across GPU agent slots, opponent resampling, and rigorous post-training evaluation against established bot rosters configured via `[selfplay]` and `[bot_eval]` [config/default.ini:30-68]().

---

## Configuration and INI Schema

Self-play and bot evaluations are driven by sections in the INI configuration files (`config/default.ini`, `config/robocode.ini`). These control vectorization parameters, pool sizes, timeout intervals, and bot ladder rungs [config/default.ini:30-68](), [config/robocode.ini:5-34]().

### Configuration Parameters

| Section | Key | Type | Description |
| :--- | :--- | :--- | :--- |
| **`[vec]`** | `num_policies` | Integer | Total policies including trainable policies[0]. 1 = train only [config/default.ini:34-35]() |
| **`[vec]`** | `hist_policy_hidden_size` | Integer | Hidden size for historical opponent architectures [config/default.ini:37]() |
| **`[vec]`** | `hist_policy_num_layers` | Integer | Number of layers for historical opponent architectures [config/default.ini:38]() |
| **`[vec]`** | `hist_policy_percent` | Float | Fraction of environment slots (0–1) assigned to historical policies [config/default.ini:39-40]() |
| **`[selfplay]`** | `enabled` | Integer | Enable selfplay-pool training (0 or 1) [config/default.ini:49]() |
| **`[selfplay]`** | `max_size` | Integer | Maximum number of historical checkpoints stored in the pool [config/default.ini:50]() |
| **`[selfplay]`** | `opp_timeout_steps` | Integer | Global steps before resampling each historical opponent (0 = never) [config/default.ini:52-53]() |
| **`[selfplay]`** | `eval_bot_games` | Integer | Number of evaluation episodes per bot in the ladder after training [config/default.ini:56-58]() |
| **`[selfplay]`** | `eval_bots` | String/List | Comma-separated list of bot IDs forming the evaluation ladder [config/default.ini:59-61]() |
| **`[bot_eval]`** | (Key-Value) | Section | Per-rung environment overrides (e.g. `dr = 0`) for clean bot ladder runs [config/default.ini:65-68]() |

**Sources:** `config/default.ini:30-68()`, `config/robocode.ini:5-34()`

---

## Multi-Policy Vectorization and Historical Policy Pools

When `num_policies > 1` and self-play is enabled, the vectorized environment allocates a designated fraction of agent slots (`hist_policy_percent`) to execute frozen historical checkpoints rather than the active training policy [config/default.ini:32-40]().

### Policy Bank Layout
*   **Primary Policy:** Occupies index `0` and receives gradient updates from the PPO learner [config/default.ini:34]().
*   **Historical Banks:** Indices `1` through `num_policies - 1` store frozen model snapshots loaded from disk or memory buffers [config/default.ini:34-38]().
*   **Agent Routing (`agent_perm`):** The C/CUDA backend maps logical agent slots to physical policy weights, ensuring batched inference runs efficiently across multiple model variants within a single rollout phase [src/pufferlib.cu:1798-1806]().

**System to Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["PrimaryLearner"]
        B["HistoricalPolicyPool"]
        C["AgentSlotRouting"]
    end

    subgraph "CodeEntitySpace"
        D["trainable_policy_index_0"]
        E["frozen_banks_pointer"]
        F["agent_perm_array"]
    end

    A --> D
    B --> E
    C --> F
```
**Sources:** `config/default.ini:32-40()`, `src/pufferlib.cu:1798-1806()`, `pufferlib/selfplay.py:50-72()`

---

## Opponent Resampling and Curriculum Dynamics

To prevent catastrophic forgetting and maintain a stable learning gradient, historical opponents are periodically resampled from the self-play pool.

### Resampling Triggers and Selection
*   **Opponent Timeout (`opp_timeout_steps`):** Each historical slot tracks global steps independently. When the step count exceeds `opp_timeout_steps`, a new opponent checkpoint is sampled from the pool [config/default.ini:42-44]().
*   **Recency Biasing:** Pool sampling utilizes square-root weighting `(i + 1) ** 0.5` to favor recent, higher-skill policies while preserving historical diversity [pufferlib/selfplay.py:27-32]().
*   **Pool Eviction:** When `max_size` is exceeded, stride-eviction removes entries from the oldest half of the pool [pufferlib/selfplay.py:41-47]().
*   **Logging and Metrics:** Match outcomes and policy win-rates are tracked via `policy_0_score` and `policy_1_score` in the environment `Log` struct [ocean/robocode/robocode.h:46-70]().

**Sources:** `config/default.ini:42-44()`, `pufferlib/selfplay.py:27-47()`, `ocean/robocode/robocode.h:46-70()`

---

## Scripted Bot Evaluation Ladders

Environments such as Robocode feature robust scripted bot evaluation ladders configured via `eval_bots` and `[bot_eval]` [config/default.ini:56-68](), [config/robocode.ini:21-34](). These bots provide standardized benchmarks across training runs.

### Bot Roster Implementation
The Robocode environment suite defines several classic CPU bot policies implemented in `ocean/robocode/bots.h`:
*   **`BOT_STATIONARY` (`0`)**: Stationary target [ocean/robocode/bots.h:26]()
*   **`BOT_MINIMAL` (`1`)**: Basic random/reactive movement [ocean/robocode/bots.h:27]()
*   **`BOT_SURFER` (`2`)**: Basic wave surfer [ocean/robocode/bots.h:28]()
*   **`BOT_WAVE_SURFER` (`3`)**: BeepBoop wave surfer adaptation with kNN danger profiling [ocean/robocode/bots.h:13-18](), [ocean/robocode/bots.h:29]()
*   **`BOT_HAWK_ON_FIRE` (`4`)**: Risk-minimizing positioning with dynamic targeting [ocean/robocode/bots.h:30]()
*   **`BOT_RAIKO` (`5`)**: Orbit movement with guess-factor gun tables [ocean/robocode/bots.h:31](), [ocean/robocode/agent_raiko.h:1-147]()
*   **`BOT_DRUSSGT` (`6`)**: Structural adaptation of DrussGT with wave surfing and kNN guns [ocean/robocode/bots.h:32](), [ocean/robocode/agent_drussgt.h:1-183]()

### Tournament and Ladder Flow
Post-training evaluation runs the trained policy against each rungs specified in `eval_bots` (e.g., `eval_bots = 3,4,5,6`) for `eval_bot_games` episodes [config/default.ini:56-62](). Domain randomization and curriculum noise can be disabled during ladder evaluations using `[bot_eval]` overrides [config/default.ini:65-68](), [config/robocode.ini:30-34]().

**Bot Ladder Execution Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        G["BotEvaluationLadder"]
        H["ScriptedBotRoster"]
        I["EnvironmentOverrides"]
    end

    subgraph "CodeEntitySpace"
        J["puf_set_bot_policy"]
        K["BotMem_struct"]
        L["bot_eval_config_section"]
    end

    G --> J
    H --> K
    I --> L
```
**Sources:** `config/default.ini:56-68()`, `ocean/robocode/robocode.h:163-165()`, `ocean/robocode/bots.h:25-33()`

---

## Technical Implementation and Data Flow

The self-play and bot evaluation pipelines integrate Python orchestration (`pufferlib/selfplay.py`, `pufferlib/league.py`) with C/CUDA environment execution and weight routing [pufferlib/selfplay.py:1-153](), [src/pufferlib.cu:1798-1806]().

### Complete Architecture and Data Flow

```mermaid
graph TD
    subgraph "PythonOrchestration"
        M["pufferlib.selfplay.setup"] -- "config" --> N["pufferlib.pufferl.train"]
        N -- "snapshot_interval" --> O["FrozenBankManager"]
    end

    subgraph "CEnvironmentBackend"
        P["puf_step"] -- "agent_perm" --> Q["RobocodeEnv"]
        Q -- "bot_policy" --> R["bot_mems_scratch"]
        R -- "kNN_queries" --> S["ScriptedBotExecution"]
    end

    O -- "weights" --> Q
    S -- "rewards_and_logs" --> P
```
**Sources:** `pufferlib/selfplay.py:1-153()`, `ocean/robocode/robocode.h:110-161()`, `ocean/robocode/bots.h:110-177()`

Sources: `config/default.ini`, `config/robocode.ini`, `ocean/robocode/robocode.h`, `ocean/robocode/bots.h`, `ocean/robocode/agent_drussgt.h`, `ocean/robocode/bot_tournament.c`, `pufferlib/selfplay.py`, `tests/test_league.py`

---

# Page: PufferCPU Inference Runtime

# PufferCPU Inference Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ocean/craftax/constants.h](ocean/craftax/constants.h)
- [ocean/freeway/freeway.h](ocean/freeway/freeway.h)
- [resources/freeway/tex_car_body.png](resources/freeway/tex_car_body.png)
- [resources/freeway/tex_car_wheels.png](resources/freeway/tex_car_wheels.png)
- [resources/freeway/tex_truck_body.png](resources/freeway/tex_truck_body.png)
- [resources/freeway/tex_truck_wheels.png](resources/freeway/tex_truck_wheels.png)
- [src/puffercpu.c](src/puffercpu.c)
- [tests/test_puffernet.py](tests/test_puffernet.py)

</details>



This page documents the PufferCPU inference engine implemented in `src/puffercpu.c`, a lightweight, dependency-free C runtime used for policy evaluation, CPU play binaries (`--cpu`), and Emscripten-compiled web builds. It handles flat FP32 weight loading, tensor alignment, core neural network layers (linear, convolution, embedding, activations), and stochastic sampling (multidiscrete, Gaussian) without relying on external deep learning frameworks.

Sources: `src/puffercpu.c` [src/puffercpu.c:1-192]()

---

## 1. Weights Loading and Memory Layout

The PufferCPU runtime expects policy checkpoints to be serialized as flat files containing raw floating-point tensors. The `Weights` structure manages this contiguous block of memory and tracks traversal indices during network construction and forward passes.

```c
typedef struct Weights {
    float* data;
    int size;
    int idx;
} Weights;
```

To support quantized or half-precision mixed formats (such as `bf16`), the loader pads the allocated buffer by 8 floats (`+7`) to prevent out-of-bounds reads during vectorized or unaligned access.

```mermaid
graph TD
    A["File Open"] --> B["load_weights"]
    B --> C["Allocate Weights Struct + Data + Pad"]
    C --> D["fread FP32 Stream"]
    D --> E["get_weights_aligned"]
    E --> F["16-byte Alignment Index Update"]

    sub-class "Code Entity Space"
    B --- B_CODE["load_weights()"]
    E --- E_CODE["get_weights_aligned()"]
    end
```

* `load_weights(const char* filename)`: Opens binary weight streams, calculates total float count via `ftell`, allocates the `Weights` container with safety padding, and reads raw weights [src/puffercpu.c:20-40]().
    * `get_weights(Weights* weights, int num_weights)`: Sequential pointer incrementer without alignment constraints [src/puffercpu.c:42-47]().
    * `get_weights_aligned(Weights* weights, int num_weights)`: Advances the internal index to the next 16-byte (8-float) boundary, matching the native backend allocator behavior [src/puffercpu.c:49-57]().

Sources: `src/puffercpu.c` [src/puffercpu.c:13-57]()

---

## 2. Neural Network Primitives and Activation Layers

PufferNet mirrors key PyTorch layers and activation functions in pure C for deterministic execution on CPUs and web runtimes. Each primitive operates over contiguous host memory buffers.

```mermaid
graph TD
    sub-class "Code Entity Space"
    INP["Input Tensor"] --> LIN["_linear()"]
    INP2["Input Tensor"] --> CONV["_conv2d()"]
    INP3["Indices"] --> EMB["_embedding()"]
    LIN --> OUT["Output Buffer"]
    CONV --> OUT2["Output Buffer"]
    EMB --> OUT3["Output Buffer"]
    end
```

* **Activations**: 
  * `_relu(float* input, float* output, int size)`: Computes element-wise `fmaxf(0.0f, x)` [src/puffercpu.c:61-65]().
  * `_sigmoid(float x)`: Computes scalar sigmoid via `1.0f / (1.0f + expf(-x))` [src/puffercpu.c:67-69]().
* **Core Layers**:
  * `_linear`: Performs matrix-vector/matrix-matrix multiplication over `batch_size`, `input_dim`, and `output_dim` with bias addition [src/puffercpu.c:71-81]().
  * `_conv2d`: Implements 2D spatial convolution with customizable width, height, channels, kernel size, and stride [src/puffercpu.c:83-122]().
  * `_embedding`: Index-based embedding table lookup mapping integer indices to feature rows [src/puffercpu.c:124-128]().
  * `_one_hot`: Converts integer class arrays into one-hot encoded representations [src/puffercpu.c:130-142]().

Sources: `src/puffercpu.c` [src/puffercpu.c:59-142](), `tests/test_puffernet.py` [tests/test_puffernet.py:34-104]()

---

## 3. Stochastic Sampling and Probability Kernels

Policy execution requires sampling actions from output logits or distribution parameters. PufferCPU provides Box-Muller Gaussian sampling and multidiscrete categorical sampling.

```mermaid
graph TD
    sub-class "Code Entity Space"
    LOGITS["Logits / Input Buffer"] --> MULTI["_multidiscrete()"]
    GAUSS["Mean / Log-Std"] --> NORM["_gaussian_sample()"]
    NORM --> RAND["_randn()"]
    MULTI --> OUT_M["Discrete Actions"]
    NORM --> OUT_G["Continuous Actions"]
    end
```

* `_randn(double mean, double std)`: Implements the Box-Muller transform with a persistent static spare value to generate normally distributed pseudo-random numbers [src/puffercpu.c:144-164]().
* `_gaussian_sample`: Samples continuous actions given input means and log standard deviations, skipping fused value heads [src/puffercpu.c:166-177]().
* `_multidiscrete`: Evaluates categorical distributions across multiple action heads. Supports hard execution (`arg_max` when `hard=1`) and stochastic sampling (`softmax` when `hard=0`), incorporating optional action validity masks (`mask`) [src/puffercpu.c:179-192]().

Sources: `src/puffercpu.c` [src/puffercpu.c:144-192]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/chess.ini](config/chess.ini)
- [config/default.ini](config/default.ini)
- [config/robocode.ini](config/robocode.ini)

</details>



## Purpose and Scope

The Configuration System provides a hierarchical INI-based configuration engine that drives every run in PufferLib. It manages execution metadata, vectorization scale, neural policy dimensions, PPO training hyperparameters, self-play opponent pools, and hyperparameter sweep spaces. 

Every training or evaluation run starts by loading `config/default.ini`, which defines global baseline values across all subsystems [config/default.ini:1-226](). Environment-specific files (such as `config/robocode.ini` and `config/chess.ini`) override these defaults to tailor physics, rewards, and network architectures to specific tasks [config/robocode.ini:1-140](), [config/chess.ini:1-69]().

For deep technical details on specific keys, see the [default.ini Reference](#3.1). For information on environment-specific overrides and automated hyperparameter optimization, see [Per-Environment Configs and Sweep Spaces](#3.2).

Title: Configuration Hierarchy and Subsystems
```mermaid
graph TB
    subgraph "Configuration Files"
        DEFAULT["config/default.ini<br/>Global Defaults"]
        ENV_INI["config/<env_name>.ini<br/>Environment Overrides"]
    end
    
    subgraph "INI Sections"
        BASE["[base]<br/>Metadata & Paths"]
        VEC["[vec]<br/>Vectorization"]
        SELFPLAY["[selfplay]<br/>Policy Pools"]
        BOT_EVAL["[bot_eval]<br/>Scripted Ladders"]
        ENV["[env]<br/>C-Env Kwargs"]
        POLICY["[policy]<br/>Model Dims"]
        TRAIN["[train]<br/>PPO Hyperparams"]
        SWEEP["[sweep]<br/>Search Spaces"]
    end
    
    DEFAULT --> BASE
    DEFAULT --> VEC
    DEFAULT --> SELFPLAY
    DEFAULT --> BOT_EVAL
    DEFAULT --> ENV
    DEFAULT --> POLICY
    DEFAULT --> TRAIN
    DEFAULT --> SWEEP
    
    ENV_INI -.overrides.-> BASE
    ENV_INI -.overrides.-> VEC
    ENV_INI -.overrides.-> SELFPLAY
    ENV_INI -.overrides.-> ENV
    ENV_INI -.overrides.-> POLICY
    ENV_INI -.overrides.-> TRAIN
    ENV_INI -.overrides.-> SWEEP
```
**Sources:** [config/default.ini:1-226](), [config/robocode.ini:1-140]()

---

## Configuration File Structure

PufferLib organizes configuration files into logical sections, each controlling a distinct subsystem of the C/CUDA training and evaluation pipeline. 

- **`[base]`**: General execution settings including environment name, global random seed, CUDA graph enablement, and logging/checkpoint paths [config/default.ini:1-29]().
- **`[vec]`**: Vectorization parameters controlling total agent count, multi-buffering depth, CPU worker threads, and historical policy allocation [config/default.ini:30-41]().
- **`[selfplay]`**: Self-play policy pool configuration, opponent timeout steps, evaluation pool sizes, and bot ladder integration [config/default.ini:48-64]().
- **`[bot_eval]`**: Per-rung environment overrides for evaluating models against scripted bot ladders [config/default.ini:65-68]().
- **`[env]`**: Arbitrary keyword arguments passed directly to the environment's C binding function (`puf_init`) [config/default.ini:70-74]().
- **`[policy]`**: Neural network architecture dimensions such as hidden layer size and layer depth [config/default.ini:75-78]().
- **`[train]`**: Optimization hyperparameters including learning rate, discount factor ($\gamma$), GAE parameter ($\lambda$), clip coefficients, and entropy bonuses [config/default.ini:79-111]().
- **`[sweep]` and `[sweep.*]`**: Automated optimization configurations and distribution bounds for hyperparameter sweeps [config/default.ini:112-226]().

For a complete section-by-section breakdown of all keys and their runtime meanings, see [default.ini Reference](#3.1).

**Sources:** [config/default.ini:1-226]()

---

## Per-Environment Overrides and Sweep Spaces

Environment-specific configuration files customize default parameters for particular environments in the Ocean suite. For instance, `config/robocode.ini` adjusts agent counts, reward coefficients, domain randomization (`dr`), and bot ladder rungs [config/robocode.ini:1-41](), while `config/chess.ini` configures game-specific limits and transposition rules [config/chess.ini:1-30]().

Additionally, configuration files embed `[sweep.*]` sections that define search distributions (such as `uniform`, `log_normal`, `logit_normal`, and `uniform_pow2`) used by the Bayesian optimization engine to tune hyperparameters automatically.

For detailed examples of environment configuration files and sweep space definitions, see [Per-Environment Configs and Sweep Spaces](#3.2).

**Sources:** [config/robocode.ini:1-140](), [config/chess.ini:1-69]()

---

# Page: default.ini Reference

# default.ini Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/chess.ini](config/chess.ini)
- [config/default.ini](config/default.ini)
- [config/robocode.ini](config/robocode.ini)

</details>



This section provides a complete, section-by-section reference for `config/default.ini`, detailing every configuration key across the `[base]`, `[vec]`, `[selfplay]`, `[bot_eval]`, `[env]`, `[policy]`, `[train]`, and `[sweep]` sections. It explains their runtime semantics, default values, and how they drive the underlying C/CUDA training and evaluation loops in PufferLib.

---

## Configuration Parsing and Initialization Flow

Configuration loading begins at startup where INI files are parsed and mapped into runtime structures used by the rollout, training, and environment subsystems.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Default INI Config"] --> B["Environment Overrides"]
        B --> C["Runtime Execution"]
    end

    subgraph "Code Entity Space"
        D["config/default.ini"] --> E["pufferl.cu:load_config()"]
        E --> F["src/pufferl.cu:RolloutBuf"]
        E --> G["src/algo.cu:init_policy()"]
        E --> H["src/pufferenv.h:puf_init()"]
    end

    A -.-> D
    B -.-> E
    C -.-> F
    C -.-> G
    C -.-> H

    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```
*Sources: [config/default.ini:1-226]()*

---

## Base Configuration (`[base]`)

The `[base]` section controls execution flow, multi-GPU mapping, checkpointing intervals, path directories, and foundational runtime execution flags like CUDA graphs and async actor-learner pipelining.

| Key | Default | Runtime Meaning |
| :--- | :--- | :--- |
| `env_name` | `None` | Identifier for the active environment (e.g., `robocode`, `chess`, `craftax`). |
| `gpu_offset` | `0` | Base GPU device index offset for multi-GPU or distributed deployments [config/default.ini:1-6](). |
| `profile` | `0` | Enables or disables low-level CUDA/CPU performance profiling markers [config/default.ini:1-7](). |
| `checkpoint_dir` | `checkpoints` | Filesystem path where model weights and optimizer states are saved [config/default.ini:1-8](). |
| `log_dir` | `logs` | Filesystem path for metrics output, event logs, and training telemetry [config/default.ini:1-9](). |
| `checkpoint_interval` | `500` | Frequency of checkpoint writes measured in update iterations [config/default.ini:1-10](). |
| `eval_episodes` | `10000` | Number of evaluation episodes executed during test evaluation passes [config/default.ini:1-11](). |
| `eval_agents` | `-1` | Number of parallel evaluation agents (`-1` uses all available vector slots) [config/default.ini:1-12](). |
| `load_model_path` | `'None'` | Path to a pre-trained policy weights file to resume training or evaluate [config/default.ini:1-13](). |
| `load_enemy_model_path` | `'None'` | Path to pre-trained opponent weights for asymmetric self-play or bot suites [config/default.ini:1-14](). |
| `run_id` | `'None'` | Unique run identifier string for experiment tracking dashboards [config/default.ini:1-15](). |
| `result_fd` | `0` | File descriptor index for IPC reporting during hyperparameter sweeps [config/default.ini:1-16](). |
| `cudagraphs` | `1` | Enables CUDA graphs (`>=0`) for rollout/training kernel execution, `-1` disables [config/default.ini:1-18](). |
| `seed` | `73` | Master pseudo-random number generator seed [config/default.ini:1-20](). |
| `reset_every_horizon` | `0` | When true, zeroes recurrent neural network (RNN) states at every horizon boundary; when false (default carry), states persist and reset only on terminal states [config/default.ini:1-21](). |
| `async` | `1` | Enables CleanRL-style actor/learner pipelining where rollouts use a one-epoch-stale actor snapshot while the learner processes the previous horizon [config/default.ini:1-25](). |

Sources: [config/default.ini:1-29]()

---

## Vectorization (`[vec]`)

The `[vec]` section manages parallel environment vectorization parameters, memory layout buffers, thread pool sizing, and multi-policy agent pools.

| Key | Default | Runtime Meaning |
| :--- | :--- | :--- |
| `total_agents` | `4096` | Total count of concurrent agent execution slots across all vector instances [config/default.ini:30-31](). |
| `num_buffers` | `2` | Number of double-buffered rollout spaces allocated for asynchronous pipelining [config/default.ini:30-32](). |
| `num_threads` | `8` | Number of host OpenMP worker threads dedicated to CPU-bound environment stepping [config/default.ini:30-33](). |
| `num_policies` | `1` | Total active policies including trainable policies (`policies[0]`). Setting `1` trains a single policy [config/default.ini:30-34](). |
| `hist_policy_hidden_size` | `0` | Hidden layer width for historical opponent architectures when `num_policies > 1` [config/default.ini:30-37](). |
| `hist_policy_num_layers` | `0` | Layer depth for historical opponent networks [config/default.ini:30-38](). |
| `hist_policy_percent` | `0` | Fraction of environment slots (0.0 to 1.0) assigned to historical policy checkpoints [config/default.ini:30-40](). |

Sources: [config/default.ini:30-41]()

---

## Self-Play and Bot Evaluation (`[selfplay]` & `[bot_eval]`)

Self-play configurations dictate checkpoint pool collection, opponent resampling schedules, and scripted evaluation bot ladders used to score policies.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Self-Play Configuration"] --> B["Opponent Resampling"]
        A --> C["Bot Ladder Evaluation"]
    end

    subgraph "Code EntitySpace"
        D["config/default.ini: [selfplay]"] --> E["src/pufferl.cu:update_selfplay_pool()"]
        E --> F["src/pufferl.cu:sample_historical_opponent()"]
        G["config/default.ini: [bot_eval]"] --> H["src/pufferenv.h:bot_policy"]
    end

    A -.-> D
    B -.-> E
    B -.-> F
    C -.-> G
    C -.-> H

    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```
*Sources: [config/default.ini:48-68](), [config/robocode.ini:14-34]()*

| Key | Default | Runtime Meaning |
| :--- | :--- | :--- |
| `selfplay.enabled` | `0` | Activates self-play opponent pool tracking (`1` = enabled, `0` = disabled) [config/default.ini:48-49](). |
| `selfplay.max_size` | `16` | Maximum number of historical policy snapshots retained in the self-play pool [config/default.ini:48-50](). |
| `selfplay.seed` | `42` | PRNG seed for opponent sampling routines [config/default.ini:48-51](). |
| `selfplay.opp_timeout_steps` | `500000000` | Global training steps between opponent resamplings (`0` = never resample) [config/default.ini:48-53](). |
| `selfplay.eval_pool_size` | `8` | Number of pool opponents matched during post-training win-rate verification [config/default.ini:48-54](). |
| `selfplay.eval_games` | `0` | Number of games played against pool opponents for final score calculation [config/default.ini:48-55](). |
| `selfplay.eval_bot_games` | `0` | Episodes played against each scripted bot in the evaluation ladder after training [config/default.ini:48-58](). |
| `selfplay.eval_bots` | `0` | Comma-separated list of target bot IDs from the environment's header (e.g., `3,4,5,6`) [config/default.ini:48-61](). |
| `selfplay.eval_bot_envs` | `8192` | Number of parallel vector environments dedicated to bot ladder evaluation passes [config/default.ini:48-62](). |
| `selfplay.eval_bot_threads` | `0` | Dedicated host thread count for bot evaluation execution [config/default.ini:48-63](). |
| `bot_eval` | *(empty)* | Key-value pairs for environment overrides during bot evaluation runs (e.g., disabling domain randomization) [config/default.ini:67-68](). |

Sources: [config/default.ini:48-68]()

---

## Environment Parameters (`[env]`)

The `[env]` section groups arguments forwarded directly to the environment's initialization binding (`binding.c` or environment header).

| Key | Default | Runtime Meaning |
| :--- | :--- | :--- |
| `env.dr` | `0` | Domain randomization magnitude or scalar scale factor [config/default.ini:70-71](). |
| `env.num_agents` | `1` | Number of agent entities controlled per environment instance [config/default.ini:70-72](). |
| `env.num_bots` | `0` | Number of scripted or non-learning bot entities present in the simulation [config/default.ini:70-73](). |

Sources: [config/default.ini:70-74](), [config/robocode.ini:35-52]()

---

## Policy Architecture (`[policy]`)

The `[policy]` section determines the internal neural network dimensions instantiated by the core architecture engine.

| Key | Default | Runtime Meaning |
| :--- | :--- | :--- |
| `hidden_size` | `128` | Hidden layer channel width for multi-layer perceptrons or recurrent blocks [config/default.ini:75-76](). |
| `num_layers` | `4` | Number of hidden blocks or recurrent layer stacks in the network encoder [config/default.ini:75-77](). |

Sources: [config/default.ini:75-78]()

---

## Training Hyperparameters (`[train]`)

The `[train]` section configures the PPO optimization loop, GAE coefficients, loss penalties, and gradient clipping thresholds.

| Key | Default | Runtime Meaning |
| :--- | :--- | :--- |
| `gpus` | `1` | Number of physical GPUs utilized during parallel training runs [config/default.ini:79-80](). |
| `total_timesteps` | `10000000` | Target total environment steps executed before training terminates [config/default.ini:79-81](). |
| `learning_rate` | `0.015` | Initial optimizer learning rate [config/default.ini:79-82](). |
| `anneal_lr` | `1` | Linearly anneals learning rate down to zero over training duration [config/default.ini:79-83](). |
| `min_lr_ratio` | `0.0` | Minimum learning rate boundary ratio relative to initial rate [config/default.ini:79-84](). |
| `gamma` | `0.995` | Generalized discount factor ($\gamma$) for future reward accumulation [config/default.ini:79-85](). |
| `gae_lambda` | `0.90` | Generalized Advantage Estimation trade-off parameter ($\lambda$) [config/default.ini:79-86](). |
| `replay_ratio` | `1.0` | Ratio of training optimization epochs to rollout generation cycles [config/default.ini:79-87](). |
| `clip_coef` | `0.2` | PPO policy objective clipping threshold ($\epsilon$) [config/default.ini:79-88](). |
| `vf_coef` | `2.0` | Value function loss coefficient in total gradient updates [config/default.ini:79-89](). |
| `vf_clip_coef` | `0.2` | Value function clipping range margin [config/default.ini:79-90](). |
| `max_grad_norm` | `1.5` | Global gradient norm clipping ceiling [config/default.ini:79-91](). |
| `ent_coef` | `0.001` | Policy entropy bonus coefficient for exploration encouragement [config/default.ini:79-92](). |
| `anneal_ent_coef` | `0` | Enables cosine annealing of entropy coefficient [config/default.ini:79-97](). |
| `min_ent_coef_ratio` | `0.1` | Terminal scaling ratio for entropy annealing [config/default.ini:79-98](). |
| `momentum` | `0.95` | Optimizer momentum or beta factor [config/default.ini:79-99](). |
| `minibatch_size` | `8192` | Number of samples processed per gradient update step [config/default.ini:79-100](). |
| `horizon` | `64` | Number of environment rollout steps gathered per agent before an update epoch [config/default.ini:79-101](). |
| `vtrace` | `0` | Advantage estimator selector (`0` = standard GAE with $\rho=1$, `1` = V-trace clipping $\rho/c$) [config/default.ini:79-103](). |
| `vtrace_rho_clip` | `1.0` | Importance sampling truncation upper bound for V-trace $\rho$ [config/default.ini:79-104](). |
| `vtrace_c_clip` | `1.0` | Temporal difference clipping threshold for V-trace $c$ [config/default.ini:79-105](). |
| `verb_eps` | `0.0` | Verb-epsilon exploration floor for specialized discrete actions [config/default.ini:79-108](). |

Sources: [config/default.ini:79-111]()

---

## Hyperparameter Search Spaces (`[sweep]`)

The `[sweep]` section defines optimization metrics, goal objectives, resource caps, and parameter distribution bounds used by the Bayesian optimization backend (`src/protein.cu`).

| Section / Key | Default | Runtime Meaning |
| :--- | :--- | :--- |
| `[sweep] metric` | `score` | Target optimization metric name reported by training runs [config/default.ini:112-113](). |
| `[sweep] goal` | `maximize` | Optimization objective direction (`maximize` or `minimize`) [config/default.ini:112-115](). |
| `[sweep] max_runs` | `1200` | Maximum number of concurrent or sequential trials generated in a sweep [config/default.ini:112-117](). |
| `[sweep.train.learning_rate]` | `log_normal` | Distribution type (`log_normal`, `uniform`, `uniform_pow2`) with bounds `min = 0.0001`, `max = 1.0` [config/default.ini:165-170](). |
| `[sweep.policy.hidden_size]` | `uniform_pow2` | Power-of-two search distribution with bounds `min = 32`, `max = 1024` [config/default.ini:129-134](). |

Sources: [config/default.ini:112-226]()

---

# Page: Per-Environment Configs and Sweep Spaces

# Per-Environment Configs and Sweep Spaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/affine_lock.ini](config/affine_lock.ini)
- [config/ants.ini](config/ants.ini)
- [config/asteroids.ini](config/asteroids.ini)
- [config/backgammon.ini](config/backgammon.ini)
- [config/bat.ini](config/bat.ini)
- [config/battle.ini](config/battle.ini)
- [config/blastar.ini](config/blastar.ini)
- [config/boids.ini](config/boids.ini)
- [config/boss_fight.ini](config/boss_fight.ini)
- [config/cartpole.ini](config/cartpole.ini)
- [config/chain_reaction.ini](config/chain_reaction.ini)
- [config/chess.ini](config/chess.ini)
- [config/connect4.ini](config/connect4.ini)
- [config/default.ini](config/default.ini)
- [config/drive.ini](config/drive.ini)
- [config/enduro.ini](config/enduro.ini)
- [config/freeway.ini](config/freeway.ini)
- [config/g2048.ini](config/g2048.ini)
- [config/go.ini](config/go.ini)
- [config/impulse_wars.ini](config/impulse_wars.ini)
- [config/matsci.ini](config/matsci.ini)
- [config/memory.ini](config/memory.ini)
- [config/moba.ini](config/moba.ini)
- [config/osrs_colosseum.ini](config/osrs_colosseum.ini)
- [config/osrs_inferno.ini](config/osrs_inferno.ini)
- [config/osrs_zulrah.ini](config/osrs_zulrah.ini)
- [config/pacman.ini](config/pacman.ini)
- [config/pong.ini](config/pong.ini)
- [config/robocode.ini](config/robocode.ini)
- [config/rware.ini](config/rware.ini)
- [config/terraform.ini](config/terraform.ini)
- [config/tetris.ini](config/tetris.ini)
- [config/tower_climb.ini](config/tower_climb.ini)
- [config/tower_defence.ini](config/tower_defence.ini)
- [config/trash_pickup.ini](config/trash_pickup.ini)
- [config/tripletriad.ini](config/tripletriad.ini)
- [config/whisker_racer.ini](config/whisker_racer.ini)
- [ocean/rware/rware.h](ocean/rware/rware.h)

</details>



## Purpose and Scope

This document details the hierarchical configuration system in PufferLib, focusing on how environment-specific INI files override global defaults in `config/default.ini` [config/default.ini:1-226](), and how hyperparameter search spaces are defined for Bayesian optimization via `src/protein.cu`. It covers concrete configuration profiles across diverse domains (such as robocode, chess, OSRS, Go, Drive, and G2048) and explains the semantics of distribution types, scaling rules, and runtime parameter injection.

Sources: `config/default.ini`, `src/protein.cu`

---

## 1. Configuration Inheritance and Override Mechanics

PufferLib uses a tiered configuration system. The foundation is established in `config/default.ini` [config/default.ini:1-226](), which defines global fallback values across seven primary sections: `[base]`, `[vec]`, `[selfplay]`, `[bot_eval]`, `[env]`, `[policy]`, and `[train]`, alongside optimization bounds in `[sweep]` [config/default.ini:1-122]().

When an environment-specific configuration file (e.g., `config/robocode.ini` [config/robocode.ini:1-140]() or `config/chess.ini` [config/chess.ini:1-69]()) is loaded, keys specified within matching sections overwrite the default values. Unspecified keys inherit seamlessly from the global template. Furthermore, CLI arguments can dynamically override any INI parameter at runtime.

### Configuration Loading Data Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        GlobalDefaults["Global System Defaults"]
        EnvSpecificConfigs["Environment-Specific Overrides"]
        CLIArguments["Command Line Overrides"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        DefaultIni["config/default.ini"]
        EnvIni["config/robocode.ini / config/chess.ini"]
        ConfigParser["ConfigParser Python/C Binding"]
        RuntimeStructs["Runtime Hyperparameter Structs"]
    end

    GlobalDefaults --> DefaultIni
    EnvSpecificConfigs --> EnvIni
    CLIArguments --> ConfigParser
    DefaultIni --> ConfigParser
    EnvIni --> ConfigParser
    ConfigParser --> RuntimeStructs
```
Sources: `config/default.ini`, `config/robocode.ini`, `config/chess.ini`

---

## 2. Per-Environment INI Examples Across Domains

Different simulation domains require distinct vectorization densities, neural network topologies, reward weightings, and opponent sampling configurations. Below are concrete patterns extracted from PufferLib’s environment suite.

### 2.1 Multi-Agent Combat: Robocode
Robocode (`config/robocode.ini`) illustrates a complex setup featuring multi-policy vectorization, historical opponent tracking, a scripted bot evaluation ladder, and extensive domain randomization (`dr`) [config/robocode.ini:1-140]().

```ini
[base]
env_name = robocode
checkpoint_interval = 100

[vec]
total_agents = 8192
num_buffers = 4
num_threads = 4
num_policies = 2
hist_policy_hidden_size = 512
hist_policy_num_layers = 7
hist_policy_percent = 0.0645349994

[selfplay]
enabled = 1
max_size = 100
eval_bot_games = 81920
eval_bots = 3,4,5,6
```
*Key features:*
- `num_policies = 2` enables simultaneous training and historical opponent sampling [config/robocode.ini:9]().
- `eval_bots = 3,4,5,6` sets up a evaluation ladder against classic scripted bots (`wave_surfer`, `hawk_on_fire`, `raiko`, `drussgt`) [config/robocode.ini:24-25]().
- Environment-specific reward shapings (`reward_melee_damage_inflicted`, `reward_range_damage_inflicted`, `reward_damage_taken`) are tuned via search spaces [config/robocode.ini:41-45]().

Sources: `config/robocode.ini`

### 2.2 Board Strategy: Chess
Chess (`config/chess.ini`) configures long-horizon turn-based competitive play with high move counts, sparse rewards, and substantial historical policy mixing [config/chess.ini:1-69]().

```ini
[base]
env_name = chess

[selfplay]
enabled = 1
max_size = 500
opp_timeout_steps = 4_000_000_000

[vec]
total_agents = 8192
num_buffers = 1
num_threads = 2
num_policies = 2
hist_policy_percent = 0.1
hist_policy_hidden_size = 512
hist_policy_num_layers = 3

[env]
max_moves = 5000
enable_50_move_rule = 1
enable_threefold_repetition = 1
fen_curric_pct = 0.9
```
*Key features:*
- `fen_curric_pct = 0.9` introduces FEN curriculum randomization to expose the policy to varied board states [config/chess.ini:29]().
- `ent_coef = 0.0984801` paired with `anneal_ent_coef = 1` forces active exploration in massive combinatorial game trees [config/chess.ini:46-47]().

Sources: `config/chess.ini`

### 2.3 Complex MMORPG Encounters: OSRS Inferno and Colosseum
The Old School RuneScape suite (`config/osrs_inferno.ini` and `config/osrs_colosseum.ini`) demonstrates advanced curriculum tiers, supply jitter, and highly granular reward shaping parameters [config/osrs_inferno.ini:1-209](), [config/osrs_colosseum.ini:1-149]().

```ini
[env]
start_wave = 1
damage_reward_coeff = 0.00182373
offensive_prayer_reward_coeff = 0.811011
shield_penalty_coeff = 0.003
tag_reward_coeff = 1.25
curriculum_supply_jitter_mode = 2
curriculum_supply_shared_jitter = 0.28207
curriculum_no_brew_mode = 2
curriculum_no_brew_frac = 0.0712532
classic_curriculum_mode = 1
```
*Key features:*
- Configures multi-wave tactical progression where supply jitter (`curriculum_supply_shared_jitter`) and prayer penalty coefficients govern difficult end-game pve mechanics [config/osrs_inferno.ini:20-25]().
- Extensive sweep parameters allow Bayesian optimization to discover optimal reward coefficients for prayer switching and wave clear bonuses [config/osrs_inferno.ini:97-209](), [config/osrs_colosseum.ini:67-149]().

Sources: `config/osrs_inferno.ini`, `config/osrs_colosseum.ini`

### 2.4 Additional Game Port Profiles
- **Go (`config/go.ini`)**: Configures 9x9 board dynamics, `komi = 7.5`, capture rewards, and invalid move penalties [config/go.ini:1-76]().
- **Drive (`config/drive.ini`)**: Controls vehicle collision penalties, offroad penalties, and multi-map rotation (`num_maps = 500`) [config/drive.ini:1-63]().
- **G2048 (`config/g2048.ini`)**: Integrates a `scaffolding_ratio` parameter to balance tile merging rewards during early training phases [config/g2048.ini:1-45]().
- **Moba (`config/moba.ini`)**: Defines multi-agent spatial coordination via `vision_range`, `agent_speed`, and tower destruction rewards [config/moba.ini:1-61]().

Sources: `config/go.ini`, `config/drive.ini`, `config/g2048.ini`, `config/moba.ini`

---

## 3. Sweep Distributions and Scaling Rules

Hyperparameter sweeps in PufferLib are declared using `[sweep.<section>.<key>]` blocks. These spaces are evaluated by the Gaussian-Process Bayesian optimizer implemented in `src/protein.cu` [src/protein.cu:1-1]().

### 3.1 Supported Distribution Types
Each sweep parameter can specify one of several statistical distributions:
1. `uniform`: Samples linearly between `min` and `max`.
2. `uniform_pow2`: Samples uniformly across powers of 2 (essential for network `hidden_size`, `minibatch_size`, and `horizon`) [config/default.ini:130-132]().
3. `log_normal`: Samples on a logarithmic scale (ideal for `learning_rate`, `total_timesteps`, and coefficients spanning orders of magnitude) [config/default.ini:123-128]().
4. `logit_normal`: Samples within bounded intervals like $(0, 1)$ (used for discount factor `gamma` and `gae_lambda`) [config/default.ini:178-181]().
5. `int_uniform`: Samples discrete integer steps between integer bounds (used for layer counts and curriculum wave thresholds) [config/osrs_colosseum.ini:127-132]().

### 3.2 Scaling Rules and Optimization Architecture

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        DistributionSpecs["Sweep Distribution Declarations"]
        ScalingGuarantees["Scaling & Budget Rules"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        IniParser["INI Config Parser"]
        ProteinOptimizer["src/protein.cu Matern-3/2 Bayesian Optimizer"]
        TrainRunner["PufferL Training Loop"]
    end

    DistributionSpecs --> IniParser
    ScalingGuarantees --> IniParser
    IniParser --> ProteinOptimizer
    ProteinOptimizer --> TrainRunner
```
*Scaling Rules (`scale`):*
- `scale = time`: Adjusts resource allocation proportionally to training duration bounds.
- `scale = auto`: Automatically normalizes parameter search spaces based on gradient stability heuristics.
- Numerical scale factors (e.g., `scale = 0.5`) apply direct non-linear dampening to suggested hyperparameters.

Sources: `config/default.ini`, `src/protein.cu`

---

## Summary Table of Key Sweep Parameters

| Section | Parameter | Distribution | Default Range | Purpose |
|---|---|---|---|---|
| `train` | `total_timesteps` | `log_normal` | `3e7` to `1e11` | Governs total experiment duration [config/default.ini:123-128]() |
| `policy` | `hidden_size` | `uniform_pow2` | `32` to `1024` | Neural network feature width [config/default.ini:130-132]() |
| `train` | `learning_rate` | `log_normal` | `0.0001` to `1.0` | Optimizer step size [config/default.ini:165-169]() |
| `train` | `gamma` | `logit_normal` | `0.8` to `0.9999` | Discount factor for returns [config/default.ini:178-181]() |
| `env` | `dr` | `uniform` | `0` to `0.8` | Domain randomization magnitude [config/robocode.ini:114-119]() |

Sources: `config/default.ini`, `config/robocode.ini`

---

# Page: Environment API

# Environment API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [build.sh](build.sh)
- [ocean/craftax/constants.h](ocean/craftax/constants.h)
- [ocean/freeway/freeway.h](ocean/freeway/freeway.h)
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



This page provides a high-level overview of the `puf_*` C environment contract shared across all Ocean environments, the architectural split between CPU and CUDA backends, visualization and rendering conventions, and the workflow for authoring new environments.

As a parent page, this section introduces the core concepts and links to detailed child pages for each sub-topic.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Contract["Environment Contract"]
        Backend["CPU vs CUDA Backends"]
        Rendering["Rendering & Web Play"]
        Authoring["New Environment Authoring"]
    end

    subgraph "Code Entity Space"
        PufferEnv["src/pufferenv.h"]
        PufferL["src/pufferl.cu"]
        Raylib["puf_render() / Raylib"]
        Templates["ocean/template/"]
    end

    Contract --> PufferEnv
    Backend --> PufferL
    Rendering --> Raylib
    Authoring --> Templates
```
Sources: [src/pufferenv.h:1-60](), [src/pufferl.cu:64-66](), [build.sh:10-18]()

---

## 4.1. puf_* Contract and pufferenv.h

The foundational interface for every environment in PufferLib is defined in `src/pufferenv.h`. It establishes standard data structures (`Env`, `Agent`, `Log`) and function signatures that allow the training core to interact with any simulation without knowing its internal state representation.

Key entry points include `puf_init()` for parameter configuration via INI `Dict` objects, `puf_reset()` for state initialization, `puf_step()` for advancing simulation ticks, and `puf_close()` for resource cleanup. Observations can leverage `bf16` low-precision formats (`f32_to_bf16`, `bf16_to_f32`), and multi-agent setups rely on `action_mask` buffers alongside optional bot policy hooks like `puf_set_bot_policy()`.

For details, see [puf_* Contract and pufferenv.h](#4.1).

```mermaid
graph TD
    subgraph "Environment Contract [src/pufferenv.h]"
        Init["puf_init(Env* env, Dict* kwargs)"]
        Reset["puf_reset(Env* env)"]
        Step["puf_step(Env* env)"]
        Render["puf_render(Env* env)"]
        Close["puf_close(Env* env)"]
        Log["puf_log(Log* log, Dict* out)"]
    end

    subgraph "Data Structures"
        AgentStruct["Agent (observations, actions, rewards, terminals, action_mask)"]
        EnvStruct["Env State Container"]
    end

    Init --> EnvStruct
    Step --> AgentStruct
    Log --> DictStruct["Dict Config"]
```
Sources: [src/pufferenv.h:21-50]()

---

## 4.2. CPU vs CUDA Environments

PufferLib supports two primary execution backends determined by the `PUF_BACKEND` macro (`PUF_CPU` vs `PUF_GPU`):

*   **CPU Backends (`PUF_CPU`)**: Environments executed on host CPUs, parallelized across workers using OpenMP threads. Host memory pointers are managed directly by standard C memory allocation.
*   **CUDA Backends (`PUF_GPU`)**: Device-resident vectorized environments implemented in CUDA (such as `breakout.cu`, `nmmo3.cu`, `admiral.cu`, and `robot_arm.cu`). These execute fully on the GPU via `puf_vec_create` and utilize coalesced observation writes to minimize host-device data transfer overhead.

For details, see [CPU vs CUDA Environments](#4.2).

```mermaid
graph TD
    subgraph "Backend Selector [src/pufferenv.h]"
        CPU["PUF_CPU (OpenMP Host Threads)"]
        GPU["PUF_GPU (Device Vectorized .cu)"]
    end

    subgraph "Execution & Memory"
        HostStep["puf_step() [Host]"]
        DeviceStep["puf_step() [Device Kernel]"]
        Coalesced["Coalesced Observation Writes"]
    end

    CPU --> HostStep
    GPU --> DeviceStep
    DeviceStep --> Coalesced
```
Sources: [src/pufferenv.h:33-40](), [src/pufferl.cu:64-66]()

---

## 4.3. Rendering, Human Play and Web Builds

Visualization and interactivity are built upon Raylib conventions integrated directly into the `puf_render()` function contract. Environments handle their own rendering primitives, UI layers, and camera setups using shared shaders and assets.

By compiling with the `--cpu` flag in `build.sh`, users generate standalone human-play binaries where keyboard inputs substitute policy outputs. Additionally, Emscripten web builds (`--web`) package the environment alongside a minimal C inference runtime into WebAssembly targets using `vendor/minshell.html`.

For details, see [Rendering, Human Play and Web Builds](#4.3).

```mermaid
graph TD
    subgraph "Build Targets [build.sh]"
        Native["./build.sh ENV (Trainer)"]
        Play["./build.sh ENV --cpu (Human Play)"]
        Web["./build.sh ENV --web (Emscripten Web)"]
    end

    subgraph "Rendering Pipeline"
        Render["puf_render(Env* env)"]
        Raylib["Raylib Graphics Engine"]
        Minshell["vendor/minshell.html"]
    end

    Native --> Render
    Play --> Render
    Render --> Raylib
    Web --> Minshell
```
Sources: [build.sh:10-18](), [src/pufferenv.h:47-49]()

---

## 4.4. Writing a New Environment

Creating a new environment within Ocean follows a standardized procedure demonstrated by reference templates such as `ocean/template` and `ocean/minimal`. 

Authors define the environment header layout, configure observation and action spaces, implement logging metrics, and map configuration parameters via INI files. Compiling and verifying integration requires invoking `./build.sh ENV`, which hooks the new environment directly into the PufferLib compilation pipeline via `ENV_HEADER`.

For details, see [Writing a New Environment](#4.4).

```mermaid
graph TD
    subgraph "Authoring Steps"
        Header["1. Define Header Layout (ocean/template/)"]
        State["2. Implement State & Observation Logic"]
        Config["3. Add INI Configuration Profile"]
        Build["4. Compile via ./build.sh ENV"]
    end

    Header --> State
    State --> Config
    Config --> Build
```
Sources: [build.sh:5-23](), [src/pufferl.cu:64-66]()

---

# Page: puf_* Contract and pufferenv.h

# puf_* Contract and pufferenv.h

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.sh](build.sh)
- [config/minimal.ini](config/minimal.ini)
- [ocean/blastar/blastar.h](ocean/blastar/blastar.h)
- [ocean/cartpole/cartpole.h](ocean/cartpole/cartpole.h)
- [ocean/connect4/connect4.h](ocean/connect4/connect4.h)
- [ocean/minimal/minimal.h](ocean/minimal/minimal.h)
- [ocean/shared_pool/shared_pool.h](ocean/shared_pool/shared_pool.h)
- [ocean/snake/snake.h](ocean/snake/snake.h)
- [ocean/whisker_racer/whisker_racer.h](ocean/whisker_racer/whisker_racer.h)
- [src/algo.cu](src/algo.cu)
- [src/ini.h](src/ini.h)
- [src/ocean.cu](src/ocean.cu)
- [src/protein.cu](src/protein.cu)
- [src/pufferenv.h](src/pufferenv.h)
- [src/pufferl.cu](src/pufferl.cu)

</details>



## Purpose and Scope

This page details the core environment interface contract defined in `src/pufferenv.h` [src/pufferenv.h:1-81](). The `puf_*` contract provides a unified, zero-overhead C abstraction layer shared across all Ocean environments, supporting both CPU (OpenMP-threaded) and GPU (CUDA device-resident) execution backends. It governs environment initialization, stepping, reset semantics, logging, memory management for agents, half-precision (`bf16`) observations, action masking, and scripted bot policy hooks.

Sources: [src/pufferenv.h:1-81]()

---

## Core Data Structures

Every environment built within the PufferLib framework conforms to a strict data structure layout defined or referenced by `src/pufferenv.h` [src/pufferenv.h:1-81]() and environment-specific headers (e.g., `ocean/minimal/minimal.h` [ocean/minimal/minimal.h:26-32]()).

### The `Agent` Structure

The `Agent` struct represents an individual actor within an environment instance. It contains raw pointers to observation buffers, continuous/discrete action arrays, scalar rewards, terminal flags, optional action validity masks, and a policy identifier [src/pufferenv.h:24-31]().

```c
typedef struct Agent {
    obs_t* observations;
    float* actions;
    float* rewards;
    float* terminals;
    unsigned char* action_mask;
    int policy;
} Agent;
```
Sources: [src/pufferenv.h:24-31]()

### The `Env` and `Log` Structures

An environment instance (`Env`) manages one or more agents, an internal pseudo-random number generator state, tracking tags, and an embedded `Log` structure [ocean/minimal/minimal.h:26-32](). The `Log` structure accumulates episode metrics (such as score, performance, and episode length) which are exported via the `puf_log` hook [ocean/minimal/minimal.h:26-46]().

### Configuration via `Dict` Kwargs

Initialization parameters are passed into environments using the `Dict` structure defined in `src/ini.h` [src/ini.h:19-24](). The `Dict` structure contains name-value pairs populated from hierarchical INI configuration files (such as `config/default.ini` and per-environment configuration files).

```mermaid
graph TD
    subcode["Code Entity Space"]
    IniParser["Ini (src/ini.h)"] -->|Populates| ConfigurationDict["Dict (src/ini.h)"]
    ConfigurationDict -->|Passed to| PufInit["puf_init(Env* env, Dict* kwargs) (src/pufferenv.h)"]
    PufInit -->|Configures| EnvironmentInstance["Env (src/pufferenv.h)"]
    EnvironmentInstance -->|Contains| AgentPool["Agent[N] (src/pufferenv.h)"]
    AgentPool -->|Exposes| ObservationBuffer["obs_t* observations"]
    AgentPool -->|Exposes| ActionBuffer["float* actions"]
    AgentPool -->|Exposes| MaskBuffer["unsigned char* action_mask"]
    
    classDef default stroke:#000,fill:#fff,stroke-width:1px;
```
*Figure 1: Data Contract Architecture mapping configuration to runtime structures.*

Sources: [src/pufferenv.h:24-57](), [src/ini.h:19-24](), [ocean/minimal/minimal.h:26-32]()

---

## The `puf_*` Function Contract

The environment lifecycle and stepping mechanics are governed by a set of standard `puf_*` functions. Depending on the compilation target, these functions operate on host memory (`PUF_CPU`) or dispatch directly to device memory (`PUF_GPU`) [src/pufferenv.h:33-50]().

| Function Signature | Description |
| :--- | :--- |
| `void puf_init(Env* env, Dict* kwargs)` | Initializes environment parameters from INI-derived `Dict` kwargs [src/pufferenv.h:44](). |
| `void puf_reset(Env* env)` | Resets the environment state, randomizes entity positions, and computes initial observations [src/pufferenv.h:45](). |
| `void puf_step(Env* env)` | Executes one environment tick using actions populated in `Agent` structures, updating observations, rewards, and terminal flags [src/pufferenv.h:46](). |
| `void puf_render(Env* env)` | Renders the current state via Raylib (or headless buffer writes) [src/pufferenv.h:48](). |
| `void puf_close(Env* env)` | Frees allocated textures, windows, and resources [src/pufferenv.h:49](). |
| `void puf_log(Log* log, Dict* out)` | Serializes accumulated episode metrics into the output `Dict` structure [src/pufferenv.h:50](). |

```mermaid
graph TD
    subcode["Code Entity Space"]
    Start["Launch Trainer / Play Binary"] -->|Calls| Init["puf_init(Env* env, Dict* kwargs)"]
    Init --> Reset["puf_reset(Env* env)"]
    Reset --> StepLoop{{"Step Loop"}}
    StepLoop -->|Compute Policy| ActionGen["Agent.actions populated"]
    ActionGen -->|Calls| Step["puf_step(Env* env)"]
    Step -->|Episode Done?| CheckDone{Terminal?}
    CheckDone -->|Yes| LogExport["puf_log(Log* log, Dict* out)"]
    LogExport --> Reset
    CheckDone -->|No| StepLoop
    StepLoop -->|Optional Render| Render["puf_render(Env* env)"]
    StepLoop -->|Exit| Close["puf_close(Env* env)"]

    classDef default stroke:#000,fill:#fff,stroke-width:1px;
```
*Figure 2: Execution Control Flow illustrating the `puf_*` contract lifecycle.*

Sources: [src/pufferenv.h:33-50]()

---

## Observation Types and `bf16` Support

Environments define their observation scalar type via `obs_t` (typically `float` or `uint16_t` for half-precision formats) [src/pufferenv.h:59]() before including `src/pufferenv.h` [src/pufferenv.h:1-12](). 

To optimize memory bandwidth during neural network rollouts, PufferLib includes native Brain Floating Point (`bf16`) conversion utilities and AVX2-accelerated SIMD vector packing routines directly in `src/pufferenv.h` [src/pufferenv.h:59-81]():

* `f32_to_bf16(float f)`: Truncates a 32-bit float to a 16-bit `bf16` representation [src/pufferenv.h:61-65]().
* `bf16_to_f32(bf16 b)`: Expands a `bf16` value back to single-precision float [src/pufferenv.h:67-72]().
* `store_f32x8_as_bf16(bf16* dst, __m256 v)`: AVX2 vectorized conversion routine packing eight `float` lanes into `bf16` destination memory [src/pufferenv.h:74-80]().

Sources: [src/pufferenv.h:59-81]()

---

## Action Masks and Bot Policy Hooks

### Action Masking
Agents may optionally specify an `action_mask` pointer within the `Agent` structure [src/pufferenv.h:29](). When present, the mask is a byte array indicating valid (non-zero) or invalid (zero) discrete action choices, preventing illegal moves in games and structured action spaces.

### Bot Policy Hooks
For environments featuring scripted opponents or multi-policy ladders (e.g., OSRS encounters or strategy games), environments define `PUF_HAS_BOT_POLICY` and assign `env->bot_policy` using the `puf_set_bot_policy` hook [src/pufferenv.h:51-57](). This allows training loops to dynamically adjust opponent difficulty or swap policy rungs between rollouts without re-initializing the host binary.

Sources: [src/pufferenv.h:24-57]()

---

# Page: CPU vs CUDA Environments

# CPU vs CUDA Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/admiral.ini](config/admiral.ini)
- [config/breakout.ini](config/breakout.ini)
- [ocean/admiral/admiral.cu](ocean/admiral/admiral.cu)
- [ocean/admiral/admiral.h](ocean/admiral/admiral.h)
- [ocean/breakout/breakout.cu](ocean/breakout/breakout.cu)
- [ocean/breakout/breakout.h](ocean/breakout/breakout.h)
- [ocean/craftax/craftax.cu](ocean/craftax/craftax.cu)
- [ocean/g2048/g2048.h](ocean/g2048/g2048.h)
- [ocean/minimal/minimal.cu](ocean/minimal/minimal.cu)
- [ocean/nmmo3/nmmo3.cu](ocean/nmmo3/nmmo3.cu)
- [ocean/nmmo3/nmmo3.h](ocean/nmmo3/nmmo3.h)
- [ocean/nmmo3/nmmo3_net.h](ocean/nmmo3/nmmo3_net.h)
- [ocean/osrs/osrs_entity_encoder.cu](ocean/osrs/osrs_entity_encoder.cu)
- [ocean/robot_arm/robot_arm.cu](ocean/robot_arm/robot_arm.cu)

</details>



## Purpose and Scope
This document details the execution model divergence between OpenMP-threaded CPU environments and device-resident GPU vectorized environments (`.cu`) within the PufferLib framework. It covers the `PUF_BACKEND` macro split (`PUF_CPU` vs `PUF_GPU`), bulk initialization via `puf_vec_create`, device state management, and memory coalescing strategies for observation writes in environments such as `breakout.cu`, `admiral.cu`, `robot_arm.cu`, and `nmmo3.cu`.

Sources: [ocean/breakout/breakout.cu:8-9](), [ocean/robot_arm/robot_arm.cu:4-80]()

---

## 1. The Backend Architecture Split (`PUF_CPU` vs `PUF_GPU`)

PufferLib abstracts environment execution through the contract defined in `src/pufferenv.h`, but bifurcates runtime execution paths using the `PUF_BACKEND` preprocessor macro. 

* **`PUF_CPU` (Host / OpenMP):** Environments compiled for CPU execution rely on standard C structs allocated in host memory. Parallelism across the vector dimension (`vec.total_agents`) is managed via OpenMP thread pools or multi-process workers that step individual environment instances sequentially or concurrently on CPU cores.
* **`PUF_GPU` (Device-Resident CUDA):** Environments compiled with `.cu` source files reside entirely in global GPU memory (`Env* envs`). Steps, resets, and observation computations execute directly inside CUDA kernel grids, eliminating host-device synchronization overhead during rollout loops.

```mermaid
graph TD
    sub5["Host CPU Execution"]
    sub6["Device CUDA Execution"]
    sub5 -->|OpenMP/Host Threads| A["puf_step (CPU Env)"]
    sub6 -->|CUDA Stream Kernel Grid| B["puf_step (Device Env)"]
    A -->|Host Memory Access| C["Host Rollout Buffer"]
    B -->|Direct Device Memory| D["Device Rollout Buffer (D2D)"]

    classDef default stroke:#000,fill:none;
```
Sources: [ocean/breakout/breakout.cu:8-9](), [ocean/robot_arm/robot_arm.cu:4-80]()

---

## 2. Vectorized Initialization and Memory Management (`puf_vec_create`)

Unlike CPU backends where individual environments are instantiated on the heap, GPU-backed environments utilize `puf_vec_create` to allocate contiguous device memory blocks for the entire batch of environments.

For instance, in `ocean/robot_arm/robot_arm.cu`, `puf_vec_create` initializes a host-side array of `Env` structures, populates their internal states and random seeds, and subsequently copies the entire batch to the device using `cudaMemcpyHostToDevice` [ocean/robot_arm/robot_arm.cu:47-80]().

```mermaid
graph TD
    sub1["Initialization Flow"]
    sub1 -->|Call| A["puf_vec_create(n, kwargs, obs, actions, rewards, terminals)"]
    A -->|Allocate Host| B["Host Env* host_envs = calloc(n, sizeof(Env))"]
    B -->|Loop & Fill| C["ra_fill(&host_envs[i], i + 1)"]
    C -->|Allocate Device| D["cudaMalloc((void**)&envs, n * sizeof(Env))"]
    D -->|Transfer| E["cudaMemcpy(envs, host_envs, ..., cudaMemcpyHostToDevice)"]
    E -->|Register pointers| F["Store g_gpu pointers (observations, actions, rewards, terminals)"]

    classDef default stroke:#000,fill:none;
```
Sources: [ocean/robot_arm/robot_arm.cu:47-80]()

---

## 3. Device-Resident Vectorized Environments (`.cu`)

Vectorized CUDA environments implement distinct internal models optimized for massive parallelism without branching divergence where possible.

### Breakout (`breakout.cu`)
`ocean/breakout/breakout.cu` defines a device-resident breakout simulation [ocean/breakout/breakout.cu:1-105](). It stores brick states as packed bitsets (`unsigned int brick_mask[BREAKOUT_GPU_BRICK_WORDS]`) rather than flat floating-point arrays, enabling atomic updates and warp-level bit manipulation [ocean/breakout/breakout.cu:103-126]().

### Admiral (`admiral.cu`)
`ocean/admiral/admiral.cu` manages multi-ship naval combat simulations on the GPU [ocean/admiral/admiral.cu:1-100](). It utilizes constant memory (`__constant__ GpuAdmiralConfig d_admiral`) for curriculum levels, wind vectors, and movement coefficients, while individual ship dynamics execute across thread blocks [ocean/admiral/admiral.cu:80-99]().

### Robot Arm (`robot_arm.cu`)
`ocean/robot_arm/robot_arm.cu` integrates Franka Panda kinematics and physics kernels (`ra_kinit`, `ra_kbegin`, `ra_kphys`, `ra_kfin`) operating across CUDA streams (`cudaStream_t stream`) [ocean/robot_arm/robot_arm.cu:91-111]().

### Neural MMO 3 (`nmmo3.cu`)
`ocean/nmmo3/nmmo3.cu` implements GPU-accelerated spatial observation encoding, featuring `n3_c1_im2col_obs`, embedding scatter-gather operations with fixed-point atomics (`N3_FXP`), and multi-channel convolutions [ocean/nmmo3/nmmo3.cu:1-70]().

Sources: [ocean/breakout/breakout.cu:1-126](), [ocean/admiral/admiral.cu:1-100](), [ocean/robot_arm/robot_arm.cu:91-111](), [ocean/nmmo3/nmmo3.cu:1-70]()

---

## 4. Coalesced Observation Writes

To maximize memory bandwidth utilization when writing environment observations to the global rollout buffers, GPU environments implement cooperative warp-level storage routines.

In `ocean/breakout/breakout.cu`, `gpu_breakout_compute_observations_coop` assigns threads across a warp (`lane` in `[0, nlanes)`) to map adjacent environment observation elements to contiguous 128-byte memory transactions [ocean/breakout/breakout.cu:192-204](). Floating-point environment metrics are converted directly to bfloat16 (`__nv_bfloat16`) via `gpu_breakout_store_obs` before being written to the device buffer [ocean/breakout/breakout.cu:165-167]().

Sources: [ocean/breakout/breakout.cu:165-204]()

---

# Page: Rendering, Human Play and Web Builds

# Rendering, Human Play and Web Builds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocean/osrs/web.sh](ocean/osrs/web.sh)
- [ocean/osrs_colosseum/web.sh](ocean/osrs_colosseum/web.sh)
- [ocean/osrs_inferno/web.sh](ocean/osrs_inferno/web.sh)
- [ocean/osrs_pvp/web.sh](ocean/osrs_pvp/web.sh)
- [ocean/osrs_zulrah/web.sh](ocean/osrs_zulrah/web.sh)
- [resources/moba/bloom_shader_100.fs](resources/moba/bloom_shader_100.fs)
- [resources/moba/bloom_shader_330.fs](resources/moba/bloom_shader_330.fs)
- [resources/moba/dota_map.png](resources/moba/dota_map.png)
- [resources/moba/map_shader_100.fs](resources/moba/map_shader_100.fs)
- [resources/moba/map_shader_330.fs](resources/moba/map_shader_330.fs)
- [resources/moba/moba_assets.png](resources/moba/moba_assets.png)
- [resources/nmmo3/map_shader_100.fs](resources/nmmo3/map_shader_100.fs)
- [resources/nmmo3/map_shader_330.fs](resources/nmmo3/map_shader_330.fs)
- [tests/puffer_render.h](tests/puffer_render.h)
- [vendor/minshell.html](vendor/minshell.html)

</details>



## Purpose and Scope
This page details the rendering subsystem, interactive human play binaries, and WebAssembly compilation pipeline in PufferLib. It covers how environments leverage Raylib for real-time visualization, manage custom GLSL shaders and vertex-cache asset formats (`.pva`), handle interactive input via the `--cpu` execution mode, and compile directly to the browser using Emscripten shell configurations and asset preloading manifests.

---

## Raylib Rendering Conventions and Vertex-Cache Animation

PufferLib environments use Raylib for visualization, providing a lightweight cross-platform context for both desktop evaluation and web builds. For complex meshes and animated entities, environments utilize custom vertex-cache animation files (`.pva`). 

The vertex-cache loader defined in `tests/puffer_render.h` implements structures like `PvaClip` and `PvaMeshClip` to stream vertex positions and normals frame-by-frame without heavy skeletal bone skinning overhead [tests/puffer_render.h:11-26]().

```c
typedef struct PvaMeshClip {
    int vertex_count;
    uint16_t* positions;
    uint16_t* normals;
} PvaMeshClip;

typedef struct PvaClip {
    Model model;
    int frame_count;
    int frame_start;
    int frame_end;
    int mesh_count;
    float fps;
    unsigned int flags;
    PvaMeshClip* meshes;
} PvaClip;
```

When rendering animated models, functions such as `pva_set_mesh_frame` unpack half-float vertex attributes (`pva_half_to_float`), recompute flat face normals when normal streams are omitted (`pva_compute_flat_normals`), and push updates directly to GPU buffers using Raylib's `UpdateMeshBuffer` [tests/puffer_render.h:93-184]().

```
+-------------------------------------------------------+
|                 PvaClip (Animation Data)              |
|          [tests/puffer_render.h:18-26]()              |
+---------------------------+---------------------------+
                            |
                            v
+-------------------------------------------------------+
|             pva_set_mesh_frame(...)                   |
|         [tests/puffer_render.h:159-184]()             |
+---------------------------+---------------------------+
                            |
         Unpacks half-floats & updates buffers
                            v
+-------------------------------------------------------+
|               Raylib GPU Mesh Buffers                 |
|          [tests/puffer_render.h:178-183]()            |
+-------------------------------------------------------+
```

### Diagram: Vertex-Cache Rendering Architecture
**Title:** "PVA Animation Pipeline to Raylib Buffers"

```mermaid
graph TD
    A["File_Input_PVA_File"] --> B["pva_load_clip"]
    B --> C["PvaClip_Struct"]
    C --> D["pva_set_mesh_frame"]
    D --> E["pva_half_to_float"]
    E --> F["pva_compute_flat_normals"]
    F --> G["UpdateMeshBuffer"]
    G --> H["Raylib_GPU_Context"]

    style A fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```
Sources: `tests/puffer_render.h:1-219`

---

## Shared Resources and Custom Shaders

Environments implement specialized visual effects using custom GLSL fragment shaders targeting both desktop OpenGL (Version 330 core) and WebGL / OpenGL ES 3 (Version 100 / ES 3). 

Key shader assets include:
*   **Terrain and Map Shaders:** `resources/nmmo3/map_shader_330.fs` [resources/nmmo3/map_shader_330.fs:1-67]() and `resources/nmmo3/map_shader_100.fs` handle high-performance tile-sheet indexing, byte-encoded terrain values from textures, and animated tile offsets based on uniform elapsed time.
*   **Multiplayer Online Battle Arena (MOBA) Shaders:** `resources/moba/map_shader_330.fs` [resources/moba/map_shader_330.fs:1-150]() implements scaled texture coordinate mapping, border glow detection, and dynamic color interleaving.
*   **Post-Processing Bloom:** `resources/moba/bloom_shader_330.fs` [resources/moba/bloom_shader_330.fs:1-39]() provides multi-sample fragment blurring for glow effects.

---

## The `--cpu` Play Binary and Human Interactive Loop

For human play, evaluation, and debugging, PufferLib supports compiled binaries that bypass or augment the neural network inference engine with real-time human inputs. 

The execution loop switches from autonomous VecEnv rollouts to a single-instance interactive loop where keyboard and mouse events collected via Raylib (`IsKeyDown`, `GetMousePosition`) are translated into environment actions (`puf_step`). This allows developers to step through environments interactively using the same `puf_*` C contract defined in `src/pufferenv.h`.

---

## Emscripten Web Builds and Shell Configurations

Ocean environments can be compiled to WebAssembly using Emscripten shell scripts and asset preloading pipelines. For instance, `ocean/osrs/web.sh` generates browser-ready builds by parsing asset manifests, setting up file preloads, and invoking `emcc` with optimized link arguments [ocean/osrs/web.sh:1-67]().

```bash
emcc \
    -o "build/web/$ENV/game.html" \
    "$SRC_FILE" \
    -O3 -Wall -Wno-narrowing \
    "${LINK_ARCHIVES[@]}" \
    -I. -Isrc -I"$SRC_DIR" -Ivendor "${INCLUDES[@]}" \
    -L. -L./"$RAYLIB_NAME"/lib \
    -sASSERTIONS=2 -gsource-map \
    -sUSE_GLFW=3 -sUSE_WEBGL2=1 -sASYNCIFY -sFILESYSTEM -sFORCE_FILESYSTEM=1 \
    -sLZ4=1 \
    --js-library vendor/puf_web_vsync.js \
    --shell-file ocean/osrs/osrs_shell.html \
    -sINITIAL_MEMORY=512MB -sALLOW_MEMORY_GROWTH -sSTACK_SIZE=512KB \
    -DPLATFORM_WEB -DGRAPHICS_API_OPENGL_ES3 \
    "${OSRS_PRELOAD[@]}" \
    "${EXTRA_CFLAGS[@]}"
```

### Web Shell and File Saving
The fallback minimal shell `vendor/minshell.html` provides the HTML wrapper, canvas sizing, logging output redirection, and file export helpers (`saveFileFromMEMFSToDisk`) using `FileSaver.js` [vendor/minshell.html:1-98]().

```
+-------------------------------------------------------+
|             osrs_asset_manifest.py                    |
+---------------------------+---------------------------+
                            |
                            v
+-------------------------------------------------------+
|                ocean/osrs/web.sh                      |
|             [ocean/osrs/web.sh:7-13]()                |
+---------------------------+---------------------------+
                            |
     Generates --preload-file parameters & invokes emcc
                            v
+-------------------------------------------------------+
|                    emcc Compiler                      |
|             [ocean/osrs/web.sh:44-59]()               |
+---------------------------+---------------------------+
                            |
          Bundles WASM binary with minshell.html
                            v
+-------------------------------------------------------+
|           build/web/[ENV]/game.html                   |
|             [ocean/osrs/web.sh:45]()                  |
+-------------------------------------------------------+
```

### Diagram: Web Build Pipeline
**Title:** "Emscripten Compilation Flow for Web Deployments"

```mermaid
graph TD
    A["osrs_asset_manifest_json"] --> B["osrs_asset_manifest_py"]
    B --> C["web_sh_script"]
    C --> D["emcc_compiler"]
    E["vendor_minshell_html"] --> D
    F["Environment_Source_Files"] --> D
    D --> G["WebAssembly_Output_Directory"]

    style A fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
Sources: `ocean/osrs/web.sh:1-68`, `vendor/minshell.html:1-99`

---

# Page: Writing a New Environment

# Writing a New Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/convert_circle.ini](config/convert_circle.ini)
- [config/minimal.ini](config/minimal.ini)
- [config/template.ini](config/template.ini)
- [ocean/minimal/minimal.h](ocean/minimal/minimal.h)
- [ocean/squared_continuous/squared_continuous.h](ocean/squared_continuous/squared_continuous.h)

</details>



## Purpose and Scope

This document provides a technical guide for authoring a new C-backed environment in the PufferLib `ocean/` suite, using `ocean/template` and `ocean/minimal` as architectural references. It details the required header layout, observation and action design, telemetry logging, configuration INI files, and compilation using `./build.sh`.

---

## C Environment Contract and Header Layout

Every Ocean environment must implement the `puf_*` function contract defined by `src/pufferenv.h` and structure its state around standard `Env`, `Agent`, and `Log` types. 

### Core Struct Definitions

The environment header must declare `struct Log`, `struct Env`, and implement the required lifecycle hooks (`puf_init`, `puf_reset`, `puf_step`, `puf_render`, `puf_close`, `puf_log`).

```mermaid
graph TD
    subgraph "Natural Language Space: Simulation Lifecycle"
        Init["Initialization"] --> Reset["Reset State"]
        Reset --> Step["Step Simulation & Physics"]
        Step --> Render["Render Graphics (Raylib)"]
        Step --> Log["Export Metrics"]
        Step --> Close["Cleanup & Shutdown"]
    end

    subgraph "Code Entity Space: C Environment Contract"
        InitC["puf_init(Env* env, Dict* kwargs)"] --> ResetC["puf_reset(Env* env)"]
        ResetC --> StepC["puf_step(Env* env)"]
        StepC --> RenderC["puf_render(Env* env)"]
        StepC --> LogC["puf_log(Log* log, Dict* out)"]
        StepC --> CloseC["puf_close(Env* env)"]
    end

    Init --> InitC
    Reset --> ResetC
    Step --> StepC
    Render --> RenderC
    Log --> LogC
    Close --> CloseC
```

**Sources:** [ocean/minimal/minimal.h:25-46](), [ocean/minimal/minimal.h:64-140]()

### Struct Layout Rules

An environment's `Env` struct must maintain specific fields to interface correctly with the vectorization layer and trainer:
1. `Log log`: Must be placed at or near the top; fields must be floats only, with `n` as the final field [ocean/minimal/minimal.h:25-29]().
2. `int num_agents`: Declares the active agent count per environment instance [ocean/minimal/minimal.h:29]().
3. `unsigned int rng`: Seed state for deterministic random number generation via `rand_r` [ocean/minimal/minimal.h:29]().
4. `Agent agents[AGENTS]`: Array of agent structures holding pointers to observations, actions, rewards, and terminals [ocean/minimal/minimal.h:30]().

```c
struct Log { float perf, score, n; };
struct Env {
    Log log; int num_agents; unsigned int rng;
    Agent agents[AGENTS]; int tag, boundary_reached;
    Entity entities[AGENTS + TARGETS]; Texture2D sprites;
};
```
*Citation:* [ocean/minimal/minimal.h:26-32]()

**Sources:** [ocean/minimal/minimal.h:25-32]()

---

## Observation and Action Design

Environments define their action and observation configurations via macro constants and typdefs in the header.

### Configuration Macros

- `obs_t`: Typedef for observation values (typically `float` or `unsigned char`) [ocean/minimal/minimal.h:5]().
- `ACT_SIZES`: Array defining the cardinality of each action dimension (e.g., `{9, 5}` for discrete or `{1, 1}` for continuous) [ocean/minimal/minimal.h:10](), [ocean/squared_continuous/squared_continuous.h:12]().
- `OBS_SIZE`: Total size of the flat observation vector per agent [ocean/minimal/minimal.h:11]().
- `NUM_ATNS`: Number of action dimensions [ocean/minimal/minimal.h:12]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentObs["Agent Field-of-View"] --> FlatObs["Contiguous Observation Buffer (obs_t)"]
        NeuralPolicy["Neural Network Policy Outputs"] --> ActionHeads["Multi-Discrete / Continuous Action Heads"]
    end

    subgraph "Code Entity Space"
        FlatObs --> ObsCode["compute_observations(Env* env)"]
        ObsCode --> AgentObsPtr["env->agents[a].observations"]
        NeuralPolicy --> ActionCode["env->agents[i].actions[0]"]
        ActionCode --> StepLogic["puf_step(Env* env)"]
    end
```

**Sources:** [ocean/minimal/minimal.h:5-13](), [ocean/minimal/minimal.h:48-62]()

### Writing Observations and Processing Actions

Observations are written directly into `env->agents[a].observations` during `puf_reset` and `puf_step`.

```c
void compute_observations(Env* env) {
    for (int a=0; a<AGENTS ; a++) {
        int idx = 0; obs_t* obs = env->agents[a].observations;
        Entity* agent = &env->entities[a];
        obs[idx++] = agent->heading / (2*PI);
        obs[idx++] = agent->speed / SPEED;
        // Populate relative entity coordinates
    }
}
```
*Citation:* [ocean/minimal/minimal.h:48-62]()

Actions are retrieved from `env->agents[i].actions` arrays, where each action dimension contains floating-point values representing logits or scaled continuous values.

**Sources:** [ocean/minimal/minimal.h:48-62](), [ocean/minimal/minimal.h:75-111]()

---

## Telemetry and Logging

The logging system relies on the `Log` struct and `puf_log` function to stream custom performance metrics back to the Python trainer (`PuffeRL`).

### Implementing `puf_log`

All metrics must be floats. The final field of `struct Log` must be `n` (representing the episode/metric count denominator).

```c
void puf_log(Log* log, Dict* out) {
    dict_set(out, "perf", log->perf);
    dict_set(out, "score", log->score);
    dict_set(out, "n", log->n);
}
```
*Citation:* [ocean/minimal/minimal.h:42-46]()

During `puf_step`, metrics are accumulated into `env->log`:
```c
env->log.perf += clip(MIN_TICKS/agent->ticks, 0.0f, 1.0f);
env->log.score -= agent->ticks;
env->log.n++;
```
*Citation:* [ocean/minimal/minimal.h:98-100]()

**Sources:** [ocean/minimal/minimal.h:25-29](), [ocean/minimal/minimal.h:42-46](), [ocean/minimal/minimal.h:97-101]()

---

## Configuration File Creation

To link the new environment into PufferLib's configuration system, create an INI file under `config/` (e.g., `config/minimal.ini` or `config/template.ini`).

### Example INI Configuration

```ini
[base]
env_name = minimal
reset_every_horizon = 1

[vec]
total_agents = 8192

[policy]
hidden_size = 128
num_layers = 4

[train]
total_timesteps = 200_000_000
```
*Citation:* [config/minimal.ini:1-16]()

The configuration specifies base execution parameters, vectorization sizing (`total_agents`), neural network architectures (`hidden_size`, `num_layers`), and optimization hyperparameters (`total_timesteps`).

**Sources:** [config/minimal.ini:1-16](), [config/template.ini:1-8]()

---

## Building and Testing with `./build.sh`

Once the environment header (`ocean/new_env/new_env.h`) and config (`config/new_env.ini`) are created, compile and run the training pipeline using the build script.

```bash
./build.sh new_env
```

### Build Pipeline Stages
1. **Header Resolution**: `./build.sh` locates `ocean/new_env/new_env.h` based on the environment name argument.
2. **Cython Compilation**: Generates C extensions linking the environment simulation loop to Python.
3. **Trainer Attachment**: Binds zero-copy memory buffers to `PuffeRL` for high-throughput GPU/CPU rollouts.

**Sources:** [ocean/minimal/minimal.h:1-140](), [config/minimal.ini:1-16]()

---

# Page: Ocean Environment Catalog

# Ocean Environment Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocean/ants/ants.h](ocean/ants/ants.h)
- [ocean/asteroids/asteroids.cu](ocean/asteroids/asteroids.cu)
- [ocean/asteroids/asteroids.h](ocean/asteroids/asteroids.h)
- [ocean/backgammon/backgammon.h](ocean/backgammon/backgammon.h)
- [ocean/bat/bat.h](ocean/bat/bat.h)
- [ocean/boids/boids.h](ocean/boids/boids.h)
- [ocean/boss_fight/boss_fight.h](ocean/boss_fight/boss_fight.h)
- [ocean/enduro/enduro.h](ocean/enduro/enduro.h)
- [ocean/pacman/pacman.h](ocean/pacman/pacman.h)
- [ocean/tetris/tetris.h](ocean/tetris/tetris.h)
- [ocean/trash_pickup/trash_pickup.h](ocean/trash_pickup/trash_pickup.h)
- [ocean/tripletriad/tripletriad.h](ocean/tripletriad/tripletriad.h)

</details>



## Purpose and Scope

The Ocean environment catalog encompasses approximately 90 high-performance reinforcement learning environments implemented in pure C and CUDA. Located under `ocean/`, these environments provide extreme throughput by executing core simulation loops natively on CPU threads or GPU devices, communicating zero-copy observation and action buffers directly with the PufferLib training stack.

This page serves as a high-level catalog overview, grouping the environments into six primary domains. For detailed technical breakdowns of specific suites, refer to the child pages linked below.

**Sources**: [ocean/tetris/tetris.h:1-20](), [ocean/asteroids/asteroids.h:1-25]()

---

## Domain Groupings Overview

The catalog is organized into functional domains, ranging from faithful game ports and physics engines to arcade classics and massive multi-agent simulations.

```mermaid
graph TB
  subgraph "Natural Language Space"
    OSRS["OSRS Combat Suite"]
    Ports["Large Game Ports"]
    Physics["Physics & Robotics"]
    Board["Board & Strategy Games"]
    Arcade["Arcade & Classic Games"]
    MultiAgent["Multi-Agent Sims"]
  end
  subgraph "Code Entity Space"
    OSRSCode["ocean/osrs/osrs_encounter.h"]
    PortsCode["ocean/craftax/craft_world.h"]
    PhysicsCode["ocean/drone/drone.h"]
    BoardCode["ocean/tripletriad/tripletriad.h"]
    ArcadeCode["ocean/asteroids/asteroids.h"]
    MultiCode["ocean/trash_pickup/trash_pickup.h"]
  end
  OSRS --> OSRSCode
  Ports --> PortsCode
  Physics --> PhysicsCode
  Board --> BoardCode
  Arcade --> ArcadeCode
  MultiAgent --> MultiCode
```

**Sources**: [ocean/asteroids/asteroids.h:1-15](), [ocean/tripletriad/tripletriad.h:1-10](), [ocean/trash_pickup/trash_pickup.h:1-10]()

### OSRS Environment Suite (#5.1)
The OSRS suite models tick-accurate Old School RuneScape combat encounters, featuring shared core mechanics (pathfinding, collision, prayer logic, and combat math) across multiple challenging boss fights and a full 3D Raylib visualizer. For details, see [OSRS Environment Suite](#5.1).

**Sources**: [ocean/boss_fight/boss_fight.h:1-20]()

### Large Game Ports: Craftax and NetHack (#5.2)
Faithful, highly optimized C ports of complex procedural survival games. Craftax features full world generation and parity testing against JAX implementations, while NetHack delivers fast-nle integration with factored action spaces and action masking. For details, see [Large Game Ports: Craftax and NetHack](#5.2).

**Sources**: [ocean/tetris/tetris.h:1-15]()

### Physics, Robotics and Control Environments (#5.3)
Continuous-control benchmarks featuring SIMD-accelerated drone simulation (hover, racing, and formation tasks), CUDA-backed robotic arms (`robot_arm`), docking, double pendulum, cartpole, and environmental systems (`wef`, `terraform`). For details, see [Physics, Robotics and Control Environments](#5.3).

**Sources**: [ocean/bat/bat.h:1-20]()

### Board, Puzzle and Strategy Games (#5.4)
Two-player and combinatorial puzzle environments, including Chess, Go, Hex, Connect4, Backgammon (`ocean/backgammon/backgammon.h:1-25`), Triple Triad (`ocean/tripletriad/tripletriad.h:1-15`), 2048, Tetris (`ocean/tetris/tetris.h:1-35`), Dr. Mario, Boxoban, and LightsOut. For details, see [Board, Puzzle and Strategy Games](#5.4).

**Sources**: [ocean/backgammon/backgammon.h:1-25](), [ocean/tripletriad/tripletriad.h:1-15](), [ocean/tetris/tetris.h:1-35]()

### Arcade and Classic Games (#5.5)
Lightweight, ultra-fast classic arcade benchmarks used for rapid algorithm iteration, including Breakout, Pong, Snake, Freeway, Enduro (`ocean/enduro/enduro.h:1-20`), Pacman (`ocean/pacman/pacman.h:1-15`), Asteroids (`ocean/asteroids/asteroids.h:1-25`), and Blastar. For details, see [Arcade and Classic Games](#5.5).

**Sources**: [ocean/asteroids/asteroids.h:1-25](), [ocean/pacman/pacman.h:1-15](), [ocean/enduro/enduro.h:1-20]()

### Multi-Agent and Simulation Environments (#5.6)
Large-scale multi-agent worlds and competitive scenarios, such as Admiral naval combat, Robocode bot ladders, MOBA, NMMO3, Waymo-derived driving (`drive`), Impulse Wars, RWare, Trash Pickup (`ocean/trash_pickup/trash_pickup.h:1-25`), Boids (`ocean/boids/boids.h:1-30`), and Ants (`ocean/ants/ants.h:1-20`). For details, see [Multi-Agent and Simulation Environments](#5.6).

**Sources**: [ocean/trash_pickup/trash_pickup.h:1-25](), [ocean/boids/boids.h:1-30](), [ocean/ants/ants.h:1-20]()

---

## Environment Execution Lifecycle

All environments in the catalog adhere to a standardized execution contract (`pufferenv.h`), mapping high-level simulator lifecycle events directly to C functions.

Diagram: Environment API Lifecycle
```mermaid
graph TB
  subgraph "Natural Lifecycle"
    Init["Initialize Environment"]
    Reset["Reset State & RNG"]
    Step["Execute Simulation Tick"]
    Render["Raylib GUI Display"]
  end
  subgraph "Code Entity Space"
    InitFn["init() / puf_init()<br/>ocean/tetris/tetris.h:124"]
    ResetFn["puf_reset()<br/>ocean/boids/boids.h:120"]
    StepFn["puf_step()<br/>ocean/boids/boids.h:128"]
    RenderFn["puf_render()<br/>ocean/asteroids/asteroids.h:1-50"]
  end
  Init --> InitFn
  Reset --> ResetFn
  Step --> StepFn
  Render --> RenderFn
```

**Sources**: [ocean/tetris/tetris.h:124-141](), [ocean/boids/boids.h:120-128]()

---

# Page: OSRS Environment Suite

# OSRS Environment Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/osrs_colosseum.ini](config/osrs_colosseum.ini)
- [config/osrs_inferno.ini](config/osrs_inferno.ini)
- [config/osrs_zulrah.ini](config/osrs_zulrah.ini)
- [ocean/osrs/encounters/colosseum/encounter_colosseum_movement.inc](ocean/osrs/encounters/colosseum/encounter_colosseum_movement.inc)
- [ocean/osrs/osrs_collision.h](ocean/osrs/osrs_collision.h)
- [ocean/osrs/osrs_encounter.h](ocean/osrs/osrs_encounter.h)
- [ocean/osrs/osrs_puffer_render.h](ocean/osrs/osrs_puffer_render.h)
- [ocean/osrs/osrs_render_scene.h](ocean/osrs/osrs_render_scene.h)
- [ocean/osrs/tests/test_osrs_npc_movement.c](ocean/osrs/tests/test_osrs_npc_movement.c)
- [ocean/osrs/tests/test_osrs_player_step.c](ocean/osrs/tests/test_osrs_player_step.c)
- [ocean/osrs_colosseum/osrs_colosseum.h](ocean/osrs_colosseum/osrs_colosseum.h)
- [ocean/osrs_inferno/osrs_inferno.h](ocean/osrs_inferno/osrs_inferno.h)
- [ocean/osrs_pvp/osrs_pvp.h](ocean/osrs_pvp/osrs_pvp.h)
- [ocean/osrs_zulrah/osrs_zulrah.h](ocean/osrs_zulrah/osrs_zulrah.h)
- [tests/test_osrs_puffer_render.py](tests/test_osrs_puffer_render.py)

</details>



The OSRS Environment Suite represents the largest and most intricate family of reinforcement learning environments within PufferLib's Ocean catalog. It implements a tick-accurate combat simulator for Old School RuneScape (OSRS), featuring deterministic game logic, shared core pathfinding and collision systems, high-performance C encounters, and a full 3D Raylib rendering and human-play GUI pipeline.

```mermaid
graph TD
    sub51["OSRS Environment Suite (5.1)"] --> sub511["OSRS Core Engine (5.1.1)"]
    sub51 --> sub512["Inferno Encounter (5.1.2)"]
    sub51 --> sub513["Colosseum Encounter (5.1.3)"]
    sub51 --> sub514["Zulrah and PvP Encounters (5.1.4)"]
    sub51 --> sub515["OSRS Rendering, GUI and Assets (5.1.5)"]

    sub511 -.->|"defines structs"| enc_hdr["ocean/osrs/osrs_encounter.h"]
    sub512 -.->|"config & state"| inf_ini["config/osrs_inferno.ini"]
    sub513 -.->|"config & movement"| col_ini["config/osrs_colosseum.ini"]
    sub514 -.->|"wrappers"| zul_hdr["ocean/osrs_zulrah/osrs_zulrah.h"]
    sub515 -.->|"rendering"| ren_hdr["ocean/osrs/osrs_puffer_render.h"]
```

Sources: `ocean/osrs/osrs_encounter.h` [ocean/osrs/osrs_encounter.h:1-24], `config/osrs_inferno.ini` [config/osrs_inferno.ini:1-210], `config/osrs_colosseum.ini` [config/osrs_colosseum.ini:1-150], `ocean/osrs_zulrah/osrs_zulrah.h` [ocean/osrs_zulrah/osrs_zulrah.h:1-55]

---

## 5.1.1. OSRS Core Engine

The OSRS Core Engine serves as the foundational library supporting all OSRS encounters. It defines the tick model, encounter framework primitives (`osrs_encounter.h`), tile collision mapping, A* and BFS pathfinding routines, combat hit-calculation logic, inventory and item effect tables, and entity observation encoders. 

The core coordinate and collision systems are managed via spatial hashing structures (`CollisionMap`, `CollisionRegion`) defined in `ocean/osrs/osrs_collision.h` [ocean/osrs/osrs_collision.h:35-53], which evaluate line-of-sight and step traversability flags [ocean/osrs/osrs_collision.h:120-180]. Action contracts like single-click per tick rule enforcement are validated in shared test harnesses such as `test_osrs_player_step.c` [ocean/osrs/tests/test_osrs_player_step.c:1-10].

For comprehensive technical details, see [OSRS Core Engine](#5.1.1).

```mermaid
graph TD
    subgraph CoreEngine ["OSRS Core Engine Code Entities"]
        enc["ocean/osrs/osrs_encounter.h"] -->|includes| col["ocean/osrs/osrs_collision.h"]
        col -->|manages| cmap["CollisionMap & CollisionRegion"]
        enc -->|routes| step["osrs_encounter_player.h"]
        step -->|tested by| test_step["ocean/osrs/tests/test_osrs_player_step.c"]
    end
```

Sources: `ocean/osrs/osrs_encounter.h` [ocean/osrs/osrs_encounter.h:1-24], `ocean/osrs/osrs_collision.h` [ocean/osrs/osrs_collision.h:35-53], `ocean/osrs/tests/test_osrs_player_step.c` [ocean/osrs/tests/test_osrs_player_step.c:1-10]

---

## 5.1.2. Inferno Encounter

The Inferno encounter models the 69-wave TzHaar challenge culminating in a fight against Zuk. Configured via `config/osrs_inferno.ini` [config/osrs_inferno.ini:1-210] and initialized through `ocean/osrs_inferno/osrs_inferno.h` [ocean/osrs_inferno/osrs_inferno.h:30-44], the environment simulates complex multi-NPC aggro mechanics, wave spawn schedules, defensive prayer timing, and food/brew consumption management.

The encounter incorporates advanced curriculum schedules, custom reward profiles (`joseph_reward_mode`), and granular action masks designed to stabilize PPO training over long episodes.

For deep technical specifications, see [Inferno Encounter](#5.1.2).

```mermaid
graph TD
    subgraph InfernoCode ["Inferno Encounter Entities"]
        ini["config/osrs_inferno.ini"] -->|drives kwargs| hdr["ocean/osrs_inferno/osrs_inferno.h"]
        hdr -->|defines| env_struct["struct Env"]
        env_struct -->|wraps state| istate["InfernoState & InfernoContext"]
    end
```

Sources: `config/osrs_inferno.ini` [config/osrs_inferno.ini:1-210], `ocean/osrs_inferno/osrs_inferno.h` [ocean/osrs_inferno/osrs_inferno.h:30-44]

---

## 5.1.3. Colosseum Encounter

The Fortis Colosseum encounter simulates wave-based arena combat with dynamic modifiers, boss encounters (Sol Heredit), and specialized movement restriction zones. Configuration parameters and hyperparameter search distributions are declared in `config/osrs_colosseum.ini` [config/osrs_colosseum.ini:1-150].

The environment state, metrics logging (`Log`), and observation dispatch are structured in `ocean/osrs_colosseum/osrs_colosseum.h` [ocean/osrs_colosseum/osrs_colosseum.h:29-122], while spatial movement rules, LOS calculations, and NPC collision prefixes are implemented in files such as `ocean/osrs/encounters/colosseum/encounter_colosseum_movement.inc` [ocean/osrs/encounters/colosseum/encounter_colosseum_movement.inc:1-74].

For implementation details, see [Colosseum Encounter](#5.1.3).

```mermaid
graph TD
    subgraph ColosseumCode ["Colosseum Code Entities"]
        cini["config/osrs_colosseum.ini"] -->|loads config| chdr["ocean/osrs_colosseum/osrs_colosseum.h"]
        chdr -->|defines struct| cenv["Env & Log"]
        cenv -->|uses movement logic| cmov["ocean/osrs/encounters/colosseum/encounter_colosseum_movement.inc"]
    end
```

Sources: `config/osrs_colosseum.ini` [config/osrs_colosseum.ini:1-150], `ocean/osrs_colosseum/osrs_colosseum.h` [ocean/osrs_colosseum/osrs_colosseum.h:29-122], `ocean/osrs/encounters/colosseum/encounter_colosseum_movement.inc` [ocean/osrs/encounters/colosseum/encounter_colosseum_movement.inc:1-74]

---

## 5.1.4. Zulrah and PvP Encounters

The Zulrah and PvP suite covers boss pattern recognition and player-versus-player combat simulations. Zulrah simulation handles deterministic rotation phases, toxic cloud positioning, gear tier sampling (`config/osrs_zulrah.ini` [config/osrs_zulrah.ini:1-121]), and observation/action mapping in `ocean/osrs_zulrah/osrs_zulrah.h` [ocean/osrs_zulrah/osrs_zulrah.h:41-55].

The No-Honor (NH) PvP encounter (`ocean/osrs_pvp/osrs_pvp.h` [ocean/osrs_pvp/osrs_pvp.h:41-55]) models micro-heavy combat including gear switching, spellbook casting, special attack energy management, and pending-hit delay calculations.

For full details, see [Zulrah and PvP Encounters](#5.1.4).

```mermaid
graph TD
    subgraph ZulrahPvpCode ["Zulrah & PvP Code Entities"]
        zini["config/osrs_zulrah.ini"] -->|configures| zh["ocean/osrs_zulrah/osrs_zulrah.h"]
        zh -->|defines| zenv["Env struct"]
        ph["ocean/osrs_pvp/osrs_pvp.h"] -->|defines| penv["NhPvpState & Env struct"]
    end
```

Sources: `config/osrs_zulrah.ini` [config/osrs_zulrah.ini:1-121], `ocean/osrs_zulrah/osrs_zulrah.h` [ocean/osrs_zulrah/osrs_zulrah.h:41-55], `ocean/osrs_pvp/osrs_pvp.h` [ocean/osrs_pvp/osrs_pvp.h:41-55]

---

## 5.1.5. OSRS Rendering, GUI and Assets

The visualization and interactive debugging layer for the OSRS suite is anchored by `osrs_render.h` and `osrs_puffer_render.h`. The `RenderClient` constructs 3D scenes, renders terrain geometry, animates player and NPC models, tracks projectile trajectories, and manages GUI inventory interaction (clicks, drags, and equipment swaps).

Assets are integrated via a manifest pipeline configured through scripts like `setup-data.sh`, enabling headless training as well as interactive evaluation and human play.

For complete GUI and rendering documentation, see [OSRS Rendering, GUI and Assets](#5.1.5).

```mermaid
graph TD
    subgraph RenderCode ["Rendering & GUI Entities"]
        puf_ren["ocean/osrs/osrs_puffer_render.h"] -->|creates client| rclient["RenderClient"]
        rclient -->|renders scene| rscene["osrs_render_scene.h"]
        setup["setup-data.sh"] -->|prepares assets| assets["resources/ asset tree"]
    end
```

Sources: `ocean/osrs/osrs_puffer_render.h` [ocean/osrs/osrs_puffer_render.h:1-20], `ocean/osrs/osrs_render_scene.h` []

---

# Page: OSRS Core Engine

# OSRS Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocean/osrs/encounters/colosseum/encounter_colosseum_movement.inc](ocean/osrs/encounters/colosseum/encounter_colosseum_movement.inc)
- [ocean/osrs/encounters/encounter_colosseum.h](ocean/osrs/encounters/encounter_colosseum.h)
- [ocean/osrs/encounters/encounter_nh_pvp.h](ocean/osrs/encounters/encounter_nh_pvp.h)
- [ocean/osrs/encounters/encounter_zulrah.h](ocean/osrs/encounters/encounter_zulrah.h)
- [ocean/osrs/osrs_collision.h](ocean/osrs/osrs_collision.h)
- [ocean/osrs/osrs_combat.h](ocean/osrs/osrs_combat.h)
- [ocean/osrs/osrs_encounter.h](ocean/osrs/osrs_encounter.h)
- [ocean/osrs/osrs_encounter_player.h](ocean/osrs/osrs_encounter_player.h)
- [ocean/osrs/osrs_pathfinding.h](ocean/osrs/osrs_pathfinding.h)
- [ocean/osrs/osrs_pvp_movement.h](ocean/osrs/osrs_pvp_movement.h)
- [ocean/osrs/osrs_terrain.h](ocean/osrs/osrs_terrain.h)
- [ocean/osrs/osrs_types.h](ocean/osrs/osrs_types.h)
- [ocean/osrs/osrs_visual_net.h](ocean/osrs/osrs_visual_net.h)
- [ocean/osrs/tests/test_osrs_inventory_actions.c](ocean/osrs/tests/test_osrs_inventory_actions.c)
- [ocean/osrs/tests/test_osrs_npc_movement.c](ocean/osrs/tests/test_osrs_npc_movement.c)
- [ocean/osrs/tests/test_osrs_player_step.c](ocean/osrs/tests/test_osrs_player_step.c)

</details>



## Purpose and Scope
The OSRS Core Engine provides the shared foundational systems for all Old School RuneScape (OSRS) environments within the PufferLib Ocean suite (`ocean/osrs/`). It implements tick-accurate simulation models, deterministic spatial pathfinding, collision maps, line-of-sight (LoS) calculations, combat math, inventory/equipment management, and entity state representations. These shared systems are consumed by specialized encounter environments such as the Inferno, Colosseum, Zulrah, and NH PvP.

---

## 1. Tick Model and Encounter Framework
The encounter framework revolves around the central `EncounterState` and `EncounterContext` abstractions defined in `ocean/osrs/osrs_encounter.h` [ocean/osrs/osrs_encounter.h:25-28](). The engine operates on a strict 0.6-second tick model. Every tick processes agent commands, updates world entities, resolves movement and collisions, updates pending damage queues, and computes observation vectors and action masks.

Delayed damage and incoming hits are tracked via `EncounterPendingHit` structures managed inside an `EncounterPendingHitQueue` [ocean/osrs/osrs_encounter.h:63-83](). Hits are resolved when thrown using `encounter_pending_hit_resolved_at_throw`, which computes protection prayers and determines accuracy and frozen damage [ocean/osrs/osrs_encounter.h:85-105]().

```mermaid
graph TD
    A["EncounterTickInit"] --> B["osrs_encounter_player_step"]
    B --> C["encounter_pending_hit_queue_push"]
    C --> D["osrs_barrage_resolve"]
    D --> E["encounter_pending_hit_queue_earliest"]
    E --> F["EncounterStateUpdate"]
    
    sub: "Code Entities"
    A["osrs_encounter.h"]
    B["osrs_encounter_player.h"]
    C["encounter_pending_hit_queue_push"]
    D["osrs_barrage_resolve"]
    E["encounter_pending_hit_queue_earliest"]
```
*Sources: `ocean/osrs/osrs_encounter.h` [ocean/osrs/osrs_encounter.h:25-137]*, `ocean/osrs/osrs_encounter_player.h` [ocean/osrs/osrs_encounter_player.h:51-85]*

---

## 2. Collision and Pathfinding System
Spatial queries and movement rely on `CollisionMap` and `CollisionRegion` arrays (`ocean/osrs/osrs_collision.h`) [ocean/osrs/osrs_collision.h:38-52](). Regions are hashed spatially using bit shifts [ocean/osrs/osrs_collision.h:54-58](), and tile flags store directional walls, impenetrable barriers, and blocked states [ocean/osrs/osrs_collision.h:12-34]().

Line-of-sight and reachability checks are handled through `OsrsLosQuery` structures (`ocean/osrs/osrs_pathfinding.h`), which support open, blocker-based, tile-blocked, and flag-based query modes [ocean/osrs/osrs_pathfinding.h:65-117](). The `osrs_los_clear` function validates raycasts between entities based on these query configurations [ocean/osrs/osrs_pathfinding.h:150-214]().

```mermaid
graph TD
    H["SpatialQuery"] --> I["collision_get_flags"]
    I --> J["CollisionMap"]
    H --> K["osrs_los_clear"]
    K --> L["OsrsLosQuery"]
    H --> M["encounter_route_solve"]
    
    sub: "Code Entities"
    H["osrs_pathfinding.h"]
    I["collision_get_flags"]
    J["CollisionMap"]
    K["osrs_los_clear"]
    L["OsrsLosQuery"]
    M["encounter_route_solve"]
```
*Sources: `ocean/osrs/osrs_collision.h` [ocean/osrs/osrs_collision.h:38-129]*, `ocean/osrs/osrs_pathfinding.h` [ocean/osrs/osrs_pathfinding.h:65-214]*

---

## 3. Combat Math and Pending Hits
Combat calculations in `ocean/osrs/osrs_combat.h` implement official OSRS accuracy and max-hit formulas. The core hit probability is computed via `osrs_hit_chance`, mapping attack and defense rolls to a success probability between 0 and 1 [ocean/osrs/osrs_combat.h:13-18](). Specialized mechanics, such as the Twisted Bow accuracy and damage multipliers (`osrs_tbow_acc_mult`, `osrs_tbow_dmg_mult`), adjust multipliers based on target magic levels [ocean/osrs/osrs_combat.h:20-41]().

Area-of-effect spells like Ancient Magicks are resolved via `osrs_barrage_resolve`, which evaluates primary targets with optional double accuracy rolls and propagates splash damage and freeze timers to adjacent entities within a 1-tile Chebyshev radius [ocean/osrs/osrs_combat.h:145-192]().

*Sources: `ocean/osrs/osrs_combat.h` [ocean/osrs/osrs_combat.h:13-192]*

---

## 4. Player Commands and Inventory Actions
Player interactions enforce the strict OSRS rule of **one click per tick**, preventing simultaneous initiation of attacks and ground movement [ocean/osrs/osrs_encounter_player.h:23-28](). Player actions are encapsulated in `OsrsPlayerCommand` and evaluated through `osrs_encounter_player_step` [ocean/osrs/osrs_encounter_player.h:30-75]().

Inventory management handles equipment slot assignments, consumption of food and potions (such as restoring prayer points or tracking dose counts), and two-handed weapon constraints (`ocean/osrs/tests/test_osrs_inventory_actions.c`) [ocean/osrs/tests/test_osrs_inventory_actions.c:41-101]().

*Sources: `ocean/osrs/osrs_encounter_player.h` [ocean/osrs/osrs_encounter_player.h:23-137]*, `ocean/osrs/tests/test_osrs_inventory_actions.c` [ocean/osrs/tests/test_osrs_inventory_actions.c:41-150]*

---

# Page: Inferno Encounter

# Inferno Encounter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocean/osrs/encounters/inferno/encounter_inferno_combat.inc](ocean/osrs/encounters/inferno/encounter_inferno_combat.inc)
- [ocean/osrs/encounters/inferno/encounter_inferno_forecast.inc](ocean/osrs/encounters/inferno/encounter_inferno_forecast.inc)
- [ocean/osrs/encounters/inferno/encounter_inferno_lab.inc](ocean/osrs/encounters/inferno/encounter_inferno_lab.inc)
- [ocean/osrs/encounters/inferno/encounter_inferno_model.inc](ocean/osrs/encounters/inferno/encounter_inferno_model.inc)
- [ocean/osrs/encounters/inferno/encounter_inferno_movement.inc](ocean/osrs/encounters/inferno/encounter_inferno_movement.inc)
- [ocean/osrs/encounters/inferno/encounter_inferno_obs_mask.inc](ocean/osrs/encounters/inferno/encounter_inferno_obs_mask.inc)
- [ocean/osrs/encounters/inferno/encounter_inferno_player_actions.inc](ocean/osrs/encounters/inferno/encounter_inferno_player_actions.inc)
- [ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc](ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc)
- [ocean/osrs/encounters/inferno/encounter_inferno_reset_spawn.inc](ocean/osrs/encounters/inferno/encounter_inferno_reset_spawn.inc)
- [ocean/osrs/encounters/inferno/encounter_inferno_reward_step.inc](ocean/osrs/encounters/inferno/encounter_inferno_reward_step.inc)
- [ocean/osrs/osrs_item_obs_generated.h](ocean/osrs/osrs_item_obs_generated.h)
- [ocean/osrs/osrs_render.h](ocean/osrs/osrs_render.h)
- [ocean/osrs/tests/test_inferno_attack_styles.c](ocean/osrs/tests/test_inferno_attack_styles.c)
- [ocean/osrs/tests/test_inferno_golden.c](ocean/osrs/tests/test_inferno_golden.c)
- [ocean/osrs/tests/test_inferno_lab.c](ocean/osrs/tests/test_inferno_lab.c)
- [ocean/osrs/tests/test_inferno_render_lab_forecast.c](ocean/osrs/tests/test_inferno_render_lab_forecast.c)
- [ocean/osrs/tools/gen_osrs_item_obs_table.c](ocean/osrs/tools/gen_osrs_item_obs_table.c)
- [ocean/osrs_inferno/osrs_inferno.c](ocean/osrs_inferno/osrs_inferno.c)

</details>



The Inferno encounter is a core component of the Old School RuneScape (OSRS) environment suite within PufferLib. This page details its implementation, covering wave spawns, NPC models, player action heads, prayer and eating mechanics, observation masks, reward shaping, and debugging tools like the forecast and lab modes, as well as golden tests for verification.

## Wave Spawns and NPC Models

The Inferno environment simulates the progression through waves of various Non-Player Characters (NPCs). The arena dimensions and starting player/NPC positions are defined by macros such as `INF_ARENA_MIN_X`, `INF_ARENA_MAX_X`, `INF_PLAYER_START_X`, and `INF_ZUK_X` [ocean/osrs/encounters/inferno/encounter_inferno_model.inc:2-24](). The environment supports a total of `INF_NUM_WAVES` (69) waves [ocean/osrs/encounters/inferno/encounter_inferno_model.inc:46-47](), culminating in the TzKal-Zuk encounter.

NPCs are categorized by `InfNPCType` [ocean/osrs/encounters/inferno/encounter_inferno_model.inc:52-68](), which includes types like `INF_NPC_NIBBLER`, `INF_NPC_BAT`, `INF_NPC_BLOB`, `INF_NPC_MELEER`, `INF_NPC_RANGER`, `INF_NPC_MAGER`, `INF_NPC_JAD`, `INF_NPC_ZUK`, and various healers. Each `InfNPCType` is associated with a unique OSRS definition ID (`INF_NPC_DEF_IDS`) [ocean/osrs/encounters/inferno/encounter_inferno_model.inc:75-90]() and a human-readable name [ocean/osrs/encounters/inferno/encounter_inferno_model.inc:92-107]().

The combat statistics and behaviors for each NPC type are stored in `InfNPCStats` [ocean/osrs/encounters/inferno/encounter_inferno_model.inc:112-139]() and `InfNPCOverlay` [ocean/osrs/encounters/inferno/encounter_inferno_model.inc:141-152]() structures. These include attributes like hitpoints (`hp`), attack speed (`attack_speed`), attack range (`attack_range`), size (`size`), default attack style (`default_style`), and combat levels (`att_level`, `str_level`, etc.) [ocean/osrs/encounters/inferno/encounter_inferno_model.inc:113-139](). The `inf_build_npc_stats` function initializes these statistics from a global `MONSTER_DATABASE` [ocean/osrs/encounters/inferno/encounter_inferno_model.inc:190-196]().

Pillars, which are crucial for player strategy, are defined by `INF_NUM_PILLARS` (3) and their positions (`INF_PILLAR_POS`) [ocean/osrs/encounters/inferno/encounter_inferno_model.inc:26-34]().

### NPC Type to Monster Index Mapping

```mermaid
graph TD
    subgraph "InfNPCType Enum"
        INF_NPC_NIBBLER["INF_NPC_NIBBLER (0)"]
        INF_NPC_BAT["INF_NPC_BAT (1)"]
        INF_NPC_BLOB["INF_NPC_BLOB (2)"]
        INF_NPC_MELEER["INF_NPC_MELEER (6)"]
        INF_NPC_RANGER["INF_NPC_RANGER (7)"]
        INF_NPC_MAGER["INF_NPC_MAGER (8)"]
        INF_NPC_JAD["INF_NPC_JAD (9)"]
        INF_NPC_ZUK["INF_NPC_ZUK (10)"]
        INF_NPC_HEALER_JAD["INF_NPC_HEALER_JAD (11)"]
        INF_NPC_HEALER_ZUK["INF_NPC_HEALER_ZUK (12)"]
        INF_NPC_ZUK_SHIELD["INF_NPC_ZUK_SHIELD (13)"]
    end

    subgraph "MonsterIndex Enum"
        MON_JAL_NIB["MON_JAL_NIB"]
        MON_JAL_MEJRAH["MON_JAL_MEJRAH"]
        MON_JAL_AK["MON_JAL_AK"]
        MON_JAL_IMKOT["MON_JAL_IMKOT"]
        MON_JAL_XIL["MON_JAL_XIL"]
        MON_JAL_ZEK["MON_JAL_ZEK"]
        MON_JALTOK_JAD["MON_JALTOK_JAD"]
        MON_TZKAL_ZUK["MON_TZKAL_ZUK"]
        MON_YT_HURKOT["MON_YT_HURKOT"]
        MON_JAL_MEJJAK["MON_JAL_MEJJAK"]
        MON_ZUK_SHIELD["MON_ZUK_SHIELD"]
    end

    INF_NPC_NIBBLER --> MON_JAL_NIB
    INF_NPC_BAT --> MON_JAL_MEJRAH
    INF_NPC_BLOB --> MON_JAL_AK
    INF_NPC_MELEER --> MON_JAL_IMKOT
    INF_NPC_RANGER --> MON_JAL_XIL
    INF_NPC_MAGER --> MON_JAL_ZEK
    INF_NPC_JAD --> MON_JALTOK_JAD
    INF_NPC_ZUK --> MON_TZKAL_ZUK
    INF_NPC_HEALER_JAD --> MON_YT_HURKOT
    INF_NPC_HEALER_ZUK --> MON_JAL_MEJJAK
    INF_NPC_ZUK_SHIELD --> MON_ZUK_SHIELD
```
Sources: [ocean/osrs/encounters/inferno/encounter_inferno_model.inc:52-68](), [ocean/osrs/encounters/inferno/encounter_inferno_model.inc:154-168]()

## Action Heads

The Inferno environment uses a factored action space, defined by `INF_NUM_ACTION_HEADS` [ocean/osrs/encounters/inferno/encounter_inferno_model.inc:50]() and `INF_ACTION_DIMS` [ocean/osrs/encounters/inferno/encounter_inferno_player_actions.inc:12](). These action heads allow for distinct control over different aspects of the player's behavior.

Key action heads include:
*   `INF_HEAD_PRIMARY`: Handles movement and primary attacks. The primary attack actions are mapped to observation slots of NPCs using `inf_primary_attack_action_for_obs_slot` [ocean/osrs/encounters/inferno/encounter_inferno_player_actions.inc:19-26]().
*   `INF_HEAD_PRAYER`: Controls overhead prayers.
*   `INF_HEAD_EQUIP_SLOT(slot)`: Manages equipping items into specific gear slots.
*   `INF_HEAD_EAT`: Triggers eating consumables.
*   `INF_HEAD_DRINK`: Triggers drinking potions.
*   `INF_HEAD_SPELL`: Selects and casts spells.
*   `INF_HEAD_SPEC`: Activates special attacks.
*   `INF_HEAD_OFFENSIVE`: Controls offensive prayers.

The total size of the action mask is `INF_ACTION_MASK_SIZE` [ocean/osrs/encounters/inferno/encounter_inferno_player_actions.inc:13](). The `inf_action_head_mask_offset` function calculates the starting index for a given action head within the flattened action mask [ocean/osrs/encounters/inferno/encounter_inferno_player_actions.inc:15-17]().

### Inferno Action Heads

```mermaid
graph TD
    A[Player Actions] --> B{Action Heads}

    B --> PrimaryHead["INF_HEAD_PRIMARY"]
    B --> PrayerHead["INF_HEAD_PRAYER"]
    B --> EquipHead["INF_HEAD_EQUIP_SLOT(slot)"]
    B --> EatHead["INF_HEAD_EAT"]
    B --> DrinkHead["INF_HEAD_DRINK"]
    B --> SpellHead["INF_HEAD_SPELL"]
    B --> SpecHead["INF_HEAD_SPEC"]
    B --> OffensiveHead["INF_HEAD_OFFENSIVE"]

    PrimaryHead --> Movement["Movement (e.g., North, South)"]
    PrimaryHead --> AttackNPC["Attack NPC (via obs_slot)"]

    PrayerHead --> OverheadPrayers["Overhead Prayers"]
    EquipHead --> GearSlots["Equip items to GEAR_SLOT_HEAD, etc."]
    EatHead --> ConsumablesEat["Eat food items"]
    DrinkHead --> ConsumablesDrink["Drink potions"]
    SpellHead --> Spells["Cast spells (e.g., Blood Barrage)"]
    SpecHead --> SpecialAttacks["Activate special attacks"]
    OffensiveHead --> OffensivePrayers["Offensive Prayers"]

    style PrimaryHead fill:#f9f,stroke:#333,stroke-width:2px
    style PrayerHead fill:#bbf,stroke:#333,stroke-width:2px
    style EquipHead fill:#bfb,stroke:#333,stroke-width:2px
    style EatHead fill:#ffb,stroke:#333,stroke-width:2px
    style DrinkHead fill:#ffb,stroke:#333,stroke-width:2px
    style SpellHead fill:#fbb,stroke:#333,stroke-width:2px
    style SpecHead fill:#fbf,stroke:#333,stroke-width:2px
    style OffensiveHead fill:#bbf,stroke:#333,stroke-width:2px
```
Sources: [ocean/osrs/encounters/inferno/encounter_inferno_player_actions.inc:2-13]()

## Prayer and Eating Logic

The player's interaction with prayers and consumables is a critical aspect of the Inferno encounter.

### Prayer
The `inf_record_offensive_prayer_attack` function [ocean/osrs/encounters/inferno/encounter_inferno_player_actions.inc:33-51]() tracks whether the player's offensive prayer matches the NPC's attack style. This is used for reward shaping. The `encounter_offensive_prayer_for_style` function determines the required prayer for a given attack style.

### Eating and Drinking
Consumables like brews and super restores are managed through the player's inventory. The `inf_seed_potion_cells` function [ocean/osrs/encounters/inferno/encounter_inferno_reset_spawn.inc:15-32]() populates the inventory with potions based on the `InfSupplyDoses` structure [ocean/osrs/encounters/inferno/encounter_inferno_reset_spawn.inc:5-11](). The `inf_seed_inventory_cells` function [ocean/osrs/encounters/inferno/encounter_inferno_reset_spawn.inc:35-71]() handles seeding the entire inventory, including gear and consumables. The `OSRS_CONSUMABLE_BREW` and `OSRS_CONSUMABLE_SUPER_RESTORE` are examples of consumables [ocean/osrs/tools/gen_osrs_item_obs_table.c:28-35]().

The healing amounts for brews and restores are defined by `INF_BREW_HEAL` and `INF_RESTORE_AMOUNT` [ocean/osrs/encounters/inferno/encounter_inferno_player_actions.inc:161-162](). The `inf_apply_blood_barrage_heal_damage` function [ocean/osrs/encounters/inferno/encounter_inferno_player_actions.inc:188-193]() applies healing from blood barrage spells.

## Observation Masks

The observation space for the Inferno environment is carefully constructed to provide relevant information to the agent. The total observation size is `INF_NUM_OBS` (530) [ocean/osrs/encounters/inferno/encounter_inferno_obs_mask.inc:26-49]().

Key observation components include:
*   `INF_ENCOUNTER_OBS_SIZE` (14 features): General encounter-specific observations [ocean/osrs/encounters/inferno/encounter_inferno_obs_mask.inc:2]().
*   `INF_PILLAR_OBS_SIZE` (9 features): Information about the pillars, with `INF_PILLAR_FEATURES` (3) features per pillar [ocean/osrs/encounters/inferno/encounter_inferno_obs_mask.inc:3-4]().
*   `INF_TOTAL_NPC_OBS_SIZE` (182 features): Detailed information about observed NPCs, with `INF_NPC_SLOT_FEATURES` (13) features per NPC slot [ocean/osrs/encounters/inferno/encounter_inferno_obs_mask.inc:5-6](). The `INF_OBS_SLOT_ORDER` [ocean/osrs/encounters/inferno/encounter_inferno_obs_mask.inc:112-120]() defines the priority order for NPC observation slots.
*   `INF_PENDING_HIT_OBS_SIZE` (96 features): Details about incoming hits, with `INF_FEATURES_PER_HIT` (3) features per hit [ocean/osrs/encounters/inferno/encounter_inferno_obs_mask.inc:7-11]().
*   `INF_PENDING_SPARK_OBS_SIZE` (128 features): Information about pending sparks, with `INF_FEATURES_PER_SPARK` (4) features per spark [ocean/osrs/encounters/inferno/encounter_inferno_obs_mask.inc:8-13]().

The `inf_refresh_current_obs_slots_ctx` function [ocean/osrs/encounters/inferno/encounter_inferno_obs_mask.inc:145-183]() dynamically updates the `current_obs_slots` based on active and phantom NPCs, ensuring that the most relevant NPCs are observed.

### Inferno Observation Space Structure

```mermaid
graph TD
    ObsSpace["Inferno Observation Space (INF_NUM_OBS)"] --> SharedObs["OSRS_SHARED_OBS_SIZE (101)"]
    ObsSpace --> EncounterObs["INF_ENCOUNTER_OBS_SIZE (14)"]
    ObsSpace --> PillarObs["INF_PILLAR_OBS_SIZE (9)"]
    ObsSpace --> NPCObs["INF_TOTAL_NPC_OBS_SIZE (182)"]
    ObsSpace --> PendingHitObs["INF_PENDING_HIT_OBS_SIZE (96)"]
    ObsSpace --> PendingSparkObs["INF_PENDING_SPARK_OBS_SIZE (128)"]

    SharedObs --> PlayerStats["Player Stats (HP, Prayer, etc.)"]
    EncounterObs --> WaveInfo["Wave, Zuk Attack Timer, Stamina"]
    PillarObs --> PillarFeatures["Pillar Active, HP, etc. (3 features/pillar)"]
    NPCObs --> NPCFeatures["NPC Type, Position, HP, Attack Timer, Target (13 features/NPC)"]
    PendingHitObs --> HitFeatures["Damage, Type, Target (3 features/hit)"]
    PendingSparkObs --> SparkFeatures["Position, Ticks Remaining (4 features/spark)"]

    style ObsSpace fill:#f9f,stroke:#333,stroke-width:2px
    style SharedObs fill:#bbf,stroke:#333,stroke-width:2px
    style EncounterObs fill:#bfb,stroke:#333,stroke-width:2px
    style PillarObs fill:#ffb,stroke:#333,stroke-width:2px
    style NPCObs fill:#fbb,stroke:#333,stroke-width:2px
    style PendingHitObs fill:#fbf,stroke:#333,stroke-width:2px
    style PendingSparkObs fill:#bbf,stroke:#333,stroke-width:2px
```
Sources: [ocean/osrs/encounters/inferno/encounter_inferno_obs_mask.inc:2-49]()

## Reward Shaping

Reward shaping in the Inferno environment is crucial for guiding the agent's learning. The `inf_compute_reward_ctx` function [ocean/osrs/encounters/inferno/encounter_inferno_reward_step.inc:169-180]() calculates the reward at each step.

Key reward components and coefficients are configurable via the `InfConfig` structure and set through `inf_put_float_ctx` [ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc:71-141]():
*   `damage_reward_coeff`: Reward for dealing damage [ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc:80]().
*   `offensive_prayer_reward_coeff`: Bonus for using the correct offensive prayer [ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc:81-83](). This is calculated by `inf_offensive_prayer_damage_reward` [ocean/osrs/encounters/inferno/encounter_inferno_reward_step.inc:128-135]().
*   `shield_penalty_coeff`: Penalty for taking damage while behind a shield [ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc:85]().
*   `tag_reward_coeff`: Reward for "tagging" NPCs, especially healers [ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc:86]().
*   `death_penalty_coeff`: Penalty for player death [ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc:88-91]().
*   `phase_900_bonus`, `phase_600_bonus`, `phase_300_bonus`: Bonuses for reaching specific Zuk HP thresholds [ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc:92-94]().
*   `supply_milestone_brew_reward_coeff`, `supply_milestone_restore_reward_coeff`: Rewards for reaching supply milestones [ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc:120-127](). The `test_supply_milestone_surplus_reward` function [ocean/osrs/tests/test_inferno_attack_styles.c:86-92]() is used in tests to evaluate this.
*   `jad_damage_reward_coeff`, `zuk_healer_damage_reward_coeff`, `set_damage_reward_coeff`: Specific damage rewards for different NPC types [ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc:128-130]().
*   `jad_kill_bonus`, `zuk_healer_kill_bonus`, `set_kill_bonus`: Bonuses for killing specific NPC types [ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc:131-133]().

The `inf_zuk_low_watermark_reward` function [ocean/osrs/encounters/inferno/encounter_inferno_reward_step.inc:74-108]() provides rewards based on Zuk's HP dropping below certain thresholds. The `inf_joseph_heal_damped_damage` function [ocean/osrs/encounters/inferno/encounter_inferno_reward_step.inc:110-115]() applies a damping factor to damage dealt to healing NPCs, preventing agents from exploiting healing mechanics for excessive reward.

## Forecast and Lab Debugging

The Inferno environment includes powerful debugging and analysis tools: the "lab" mode and the "forecast" system.

### Lab Mode
The lab mode allows for precise control over the environment state, enabling developers to set up specific scenarios for testing and analysis. Commands are applied using `inf_lab_apply_command_ctx` [ocean/osrs/encounters/inferno/encounter_inferno_lab.inc:184-228]().

Available lab commands (`InfLabCommandKind`) include [ocean/osrs/encounters/inferno/encounter_inferno_lab.inc:4-18]():
*   `INF_LAB_COMMAND_RESET`: Resets the environment.
*   `INF_LAB_COMMAND_SET_PLAYER`: Sets the player's position.
*   `INF_LAB_COMMAND_SPAWN_NPC`: Spawns an NPC at a specific location with optional HP and timer.
*   `INF_LAB_COMMAND_MOVE_NPC`: Moves an existing NPC.
*   `INF_LAB_COMMAND_DELETE_NPC`, `INF_LAB_COMMAND_KILL_NPC`: Removes or kills an NPC.
*   `INF_LAB_COMMAND_SET_NPC_HP`, `INF_LAB_COMMAND_SET_NPC_TIMER`: Modifies NPC attributes.
*   `INF_LAB_COMMAND_SET_PILLAR`: Changes pillar state (active/removed, HP).
*   `INF_LAB_COMMAND_SPAWN_WAVE`: Spawns a specific wave of NPCs.
*   `INF_LAB_COMMAND_CLEAR_NPCS`: Clears all NPCs.
*   `INF_LAB_COMMAND_STEP_TICKS`: Advances the simulation by a specified number of ticks.

The `test_lab_typed_commands_mutate_state` [ocean/osrs/tests/test_inferno_lab.c:36-94]() and `test_lab_spawn_wave_and_delete` [ocean/osrs/tests/test_inferno_lab.c:158-171]() tests demonstrate the usage and verification of these commands. The `inf_lab_alloc_json_ctx` function [ocean/osrs/tests/test_inferno_lab.c:140]() can dump the current state and forecast into a JSON string for external analysis.

### Forecast System
The forecast system, implemented by `inf_build_step_out_forecast_ctx` [ocean/osrs/encounters/inferno/encounter_inferno_forecast.inc:10-11](), predicts the outcomes of various player actions over a short horizon. This is particularly useful for understanding the immediate consequences of actions, such as which NPCs will attack and when.

The `test_lab_script_reaches_exact_forecast` test [ocean/osrs/tests/test_inferno_lab.c:111-131]() verifies the accuracy of the forecast system by setting up a specific scenario and checking the predicted outcomes. The `InfStepOutForecast` structure [ocean/osrs/encounters/inferno/encounter_inferno_forecast.inc:13-24]() contains details about the forecast, including `InfStepOutForecastAction` [ocean/osrs/encounters/inferno/encounter_inferno_forecast.inc:26-39]() for each possible action.

## Golden Tests

Golden tests are used to ensure the deterministic behavior and correctness of the Inferno environment. The `test_inferno_golden.c` file [ocean/osrs/tests/test_inferno_golden.c]() implements these tests.

The `run_episode` function [ocean/osrs/tests/test_inferno_golden.c:105-170]() simulates an episode for a given `start_wave` and `seed`, collecting hashes of the environment state, reward, action mask, and observations at each tick. These hashes are stored in a `TraceHashes` structure [ocean/osrs/tests/test_inferno_golden.c:53-55]().

The `hash_core_state` function [ocean/osrs/tests/test_inferno_golden.c:56-76]() computes a hash of the core environment state, including player attributes, pillars, NPCs, pending hits, and inventory. The `hash_semantic_mask` function [ocean/osrs/tests/test_inferno_golden.c:78-103]() hashes the action mask, ensuring that the available actions are consistent across runs.

A set of predefined `GoldenConfig` [ocean/osrs/tests/test_inferno_golden.c:173-176]() entries, such as "wave1_a", "meleer_a", "jad_a", and "zuk_a" [ocean/osrs/tests/test_inferno_golden.c:178-194](), are used to run episodes with specific starting conditions and seeds. The generated hashes are then compared against known "golden" values to detect any regressions or non-deterministic behavior.

Sources: [ocean/osrs/tests/test_inferno_golden.c:1-198]()

## Rendering

The Inferno environment supports rendering for visualization and human play. The `osrs_render.h` file [ocean/osrs/osrs_render.h]() defines the rendering constants and structures.

Key rendering components include:
*   `RENDER_TILE_SIZE`, `RENDER_WINDOW_W`, `RENDER_WINDOW_H`: Define the tile size and window dimensions [ocean/osrs/osrs_render.h:35-37]().
*   `COLOR_BG`, `COLOR_GRID`, `COLOR_HP_GREEN`, `COLOR_HP_RED`: Various color definitions for rendering elements [ocean/osrs/osrs_render.h:77-97]().
*   `FlightProjectile`: Structure for rendering projectiles, including their trajectory and animation [ocean/osrs/osrs_render.h:105-142]().
*   `PlayerComposite`: Structure for rendering the player model, handling equipped gear and animations [ocean/osrs/osrs_render.h:148-168]().
*   `ConvexHull2D`: Used for computing click hulls for interactive elements [ocean/osrs/osrs_render.h:178-180]().

The rendering system integrates with `raylib` for graphics [ocean/osrs/osrs_render.h:4]().

Sources: [ocean/osrs/osrs_render.h:1-206]()

---

# Page: Colosseum Encounter

# Colosseum Encounter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocean/osrs/encounters/colosseum/encounter_colosseum_boss.inc](ocean/osrs/encounters/colosseum/encounter_colosseum_boss.inc)
- [ocean/osrs/encounters/colosseum/encounter_colosseum_combat.inc](ocean/osrs/encounters/colosseum/encounter_colosseum_combat.inc)
- [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc](ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc)
- [ocean/osrs/encounters/colosseum/encounter_colosseum_lab_json.inc](ocean/osrs/encounters/colosseum/encounter_colosseum_lab_json.inc)
- [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc](ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc)
- [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc](ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc)
- [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc](ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc)
- [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc](ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc)
- [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc](ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc)
- [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc](ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc)
- [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc](ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc)
- [ocean/osrs/encounters/colosseum/encounter_colosseum_reward_step.inc](ocean/osrs/encounters/colosseum/encounter_colosseum_reward_step.inc)
- [ocean/osrs/tests/test_colosseum_golden.c](ocean/osrs/tests/test_colosseum_golden.c)
- [ocean/osrs/tests/test_colosseum_modifiers.c](ocean/osrs/tests/test_colosseum_modifiers.c)
- [ocean/osrs_colosseum/colosseum_profile.h](ocean/osrs_colosseum/colosseum_profile.h)

</details>



The Fortis Colosseum encounter in PufferLib's OSRS environment suite is a detailed simulation of the Old School RuneScape Colosseum. This page describes its technical implementation, covering wave modifiers, NPC spawn and reset logic, player and NPC movement, combat mechanics, boss handling, observation masks, reward shaping, and the golden/modifier tests used for validation.

## Wave Modifiers

The Colosseum encounter features a dynamic modifier system that alters gameplay. Modifiers are selected by the agent at the start of each wave through a "draft" process.

### Modifier Selection
At the beginning of each wave, if `s->modifiers.draft_pending` is true, the agent is presented with a selection of modifiers. The `col_modifier_open_draft` function [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:47-82]() populates `s->modifiers.draft_options` with eligible modifiers. For the first wave, a fixed set of modifiers (`COLO_FIRST_DRAFT_OPTIONS`) is offered [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:34-45](). For subsequent waves, modifiers are drawn from a pool based on eligibility (`col_modifier_eligible`) and weighted by `col_modifier_draft_weight` [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:27-33]().

The agent's action on `COLO_HEAD_MODIFIER_SELECT` [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:12-12]() determines the chosen modifier. `col_modifier_apply_selection` [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:84-103]() activates the selected modifier by setting the corresponding bit in `s->modifiers.active_mask` and incrementing its tier in `s->modifiers.tier`.

### Modifier Effects
Active modifiers influence various aspects of the encounter:
*   **`COLO_MOD_FRAILTY`**: Reduces player's maximum hitpoints [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:102-102]().
*   **`COLO_MOD_RED_FLAG`**: Changes Minotaur NPC behavior, preventing them from blocking other NPCs [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:24-26]().
*   **`COLO_MOD_VOLATILITY`**: Triggers explosions on NPC death [ocean/osrs/encounters/colosseum/encounter_colosseum_combat.inc:143-148]().
*   **`COLO_MOD_MANTIMAYHEM`**: Affects Manticore orb attack patterns [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:77-96]().

The `col_mod_active` and `col_mod_tier` functions [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:5-11]() are used throughout the codebase to check for active modifiers and their tiers.

### Late Start State
The `late_start_state_mode` configuration [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:45-52]() allows starting the encounter at a later wave. When this is active, `col_apply_late_start_entry_state` [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:29-30]() is called during reset. This function synthesizes a modifier history using `col_synthesize_draft_history` [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:128-143]() and drains player supplies based on `late_start_supply_fraction_per_wave` [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:150-166]().

Sources:
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:5-11]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:27-33]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:34-45]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:47-82]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:84-103]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:102-102]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:128-143]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:150-166]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:12-12]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:45-52]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:24-26]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:77-96]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_combat.inc:143-148]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:29-30]()

## Spawn and Reset Logic

The Colosseum environment manages NPC spawns and resets for each wave.

### Arena Layout
The Colosseum arena is defined by `COLO_ARENA_MIN_X`, `COLO_ARENA_MAX_X`, `COLO_ARENA_MIN_Y`, `COLO_ARENA_MAX_Y` [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:3-6](). It includes static collision elements like walls (`COLO_WALL_SPANS`) and pillars (`COLO_PILLARS`) [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:38-81](). NPCs spawn from predefined `COLO_SPAWN_ANCHORS` [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:86-91]().

### Resetting the Encounter
The `col_reset_ctx` function [ocean/osrs/tests/test_colosseum_golden.c:72-72]() initializes the `ColosseumState` and `ColosseumContext`. This involves:
1.  Clearing all NPCs and collision flags [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:153-156]().
2.  Setting the player's starting position (`COLO_PLAYER_START_X`, `COLO_PLAYER_START_Y`) [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:10-11]().
3.  Applying any `late_start_state_mode` configurations [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:29-30]().
4.  Spawning the first wave of NPCs via `col_spawn_wave` [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:4-7]().

### Wave Spawning
`col_spawn_wave` is responsible for populating the arena with NPCs for the current wave.
*   It first clears any existing NPCs [ocean/osrs/tests/test_colosseum_modifiers.c:116-123]().
*   It then selects spawn locations from `COLO_SPAWN_ANCHORS` that are not too close to the player (`col_spawn_excluded_near_player`) and are free of other collisions (`col_spawn_footprint_free`) [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:178-195]().
*   NPCs are initialized using `col_init_npc` [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:107-137]() and placed in the arena using `col_spawn_npc_at` [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:139-145]().
*   The `wave_spawn_delay` [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:19-26]() introduces a delay before the next wave fully begins, during which the agent might be able to select modifiers.

### NPC Management
*   `COLO_MAX_NPCS` defines the maximum number of NPCs in the arena [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:34-34]().
*   `col_find_free_npc` [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:41-46]() finds an available slot for a new NPC.
*   `col_deactivate_npc` [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:61-74]() marks an NPC as inactive and clears its collision footprint.
*   `col_stamp_npc_collision` [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:28-32]() updates the `npc_collision_flags` grid.

Sources:
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:4-7]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:29-30]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:3-6]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:10-11]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:19-26]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:34-34]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:38-81]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:86-91]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:41-46]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:28-32]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:61-74]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:107-137]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:139-145]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:153-156]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:178-195]()
*   [ocean/osrs/tests/test_colosseum_golden.c:72-72]()
*   [ocean/osrs/tests/test_colosseum_modifiers.c:116-123]()

## Movement and Combat

Both the player and NPCs engage in movement and combat within the arena.

### Player Movement
Player movement is handled by actions on `COLO_HEAD_PRIMARY` [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:3-3](). The `col_primary_action_valid` function [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:3-23]() checks if a movement action is valid, considering arena boundaries and collisions. The `col_player_walkable_ctx` function determines if a tile is walkable.

### NPC Movement
NPCs have their own movement logic, which can be influenced by modifiers. For example, Minotaurs usually block other NPCs, but not when the `COLO_MOD_RED_FLAG` modifier is active [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:24-26](). The `col_tick_npcs_ctx` function [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:8-8]() orchestrates NPC actions, including movement.

### Combat Mechanics
Combat involves both player and NPC attacks, damage calculation, and status effects.
*   **Player Attacks**: The agent selects targets using `COLO_HEAD_PRIMARY` actions [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:3-3](). `col_resolve_player_projectiles_on_npcs_ctx` [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:12-13]() processes player attacks that land on NPCs.
*   **NPC Attacks**: NPCs attack the player based on their type and attack speed. Damage is calculated and applied to the player's hitpoints.
*   **Damage Scaling**: Incoming damage to the player can be scaled by `ctx->config.player_damage_received_scale` [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:123-129]().
*   **Special Attacks**: The player can use special attacks via `COLO_HEAD_SPEC` [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:10-10]().
*   **Prayers**: The agent can activate overhead prayers (`COLO_HEAD_PRAYER`) and offensive prayers (`COLO_HEAD_OFFENSIVE`) [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:4-4, 11-11](). Prayer switching can fail based on `prayer_switch_fail_prob` [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:115-122]().
*   **Consumables**: The agent can eat food (`COLO_HEAD_EAT`) and drink potions (`COLO_HEAD_DRINK`) from their inventory [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:7-8](). Divine potions have specific effects and timers [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:122-146]().
*   **Thralls**: The player can summon thralls, which have a limited lifetime and attack NPCs [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:46-57]().

Sources:
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:8-8]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:12-13]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:46-57]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:3-23]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:3-3]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:4-4]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:7-8]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:10-10]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:11-11]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:122-146]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:115-122]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:123-129]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:24-26]()

## Boss Handling

The final wave of the Colosseum encounter features the boss, Sol Heredit.

### Boss Arena
When the boss wave (`COLO_WAVE_BOSS`) is reached, the player is moved to a specific boss arena defined by `COLO_BOSS_ARENA_MIN_X`, `COLO_BOSS_ARENA_MIN_Y`, etc. [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:127-131](). The player's starting position in the boss arena is `COLO_BOSS_PLAYER_START_X`, `COLO_BOSS_PLAYER_START_Y` [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:133-134](). The `col_sol_begin_boss_arena` function [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:21-21]() initiates this transition.

### Sol Heredit Mechanics
Sol Heredit has unique attack patterns and phases. The `col_sol_boss_tick` function [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:20-20]() manages the boss's actions, including:
*   **Parry Cues**: The boss provides parry cues (`COLO_SOL_PARRY_CUE_LEAD_TIME`, etc.) [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc:37-44]() that the agent must react to by using the `COLO_HEAD_GRAPPLE_PARRY` action [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:14-14]().
*   **Hazards**: Sol Heredit can deploy various hazards like AOEs, crystal lasers, and molten sand [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc:46-51]().
*   **Phases**: The boss fight progresses through multiple phases, tracked by `s->sol.phase`. Rewards are given for advancing through phases [ocean/osrs/encounters/colosseum/encounter_colosseum_reward_step.inc:164-168]().

Sources:
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:20-20]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:21-21]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:127-131]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:133-134]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:16-17]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc:37-44]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc:46-51]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:14-14]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reward_step.inc:164-168]()

## Observation Masks

The Colosseum environment provides a comprehensive observation space to the agent, including various masks to indicate valid actions.

### Observation Structure
The total observation size `COLO_NUM_OBS` [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc:79-82]() is a sum of several components:
*   `OSRS_SHARED_OBS_SIZE`: Shared OSRS observations (player stats, etc.).
*   `COLO_NPC_OBS_SIZE`: Information about NPCs, including their type, core stats, and "tells" [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc:21-28]().
*   `COLO_MODIFIER_OBS_SIZE`: Flags for active modifiers and draft options [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc:32-34]().
*   `COLO_WAVE_OBS_SIZE`: Current wave information.
*   `COLO_BOSS_OBS_SIZE`: Boss-specific observations, including parry cues and hazard information [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc:64-65]().
*   `COLO_PENDING_HIT_OBS_SIZE`: Details about incoming hits.
*   `COLO_THREAT_LOS_OBS_SIZE`: Line-of-sight information for threats.
*   `COLO_THRALL_DC_OBS_SIZE`: Thrall-related observations.
*   `COLO_SPAWN_OBS_SIZE`: Spawn phase and blocked anchor information [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc:77-78]().

The `col_write_obs_ctx` function [ocean/osrs/tests/test_colosseum_modifiers.c:81-81]() populates the observation array.

### Action Masks
The `col_write_mask_ctx` function [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:25-144]() generates a mask indicating which actions are currently valid.
*   **Primary Actions**: Masks movement and attack actions based on walkability and live NPC targets [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:35-39]().
*   **Prayer Actions**: Masks prayer switches based on current prayer points [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:41-50]().
*   **Inventory Actions**: Masks equip, eat, and drink actions based on inventory contents and player state, unless `mask_inventory_heads` is disabled [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:52-91]().
*   **Spell Actions**: Masks spell casts, including `OSRS_SPELL_DEATH_CHARGE` based on cooldowns and draft state [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:93-103]().
*   **Special Attack Actions**: Masks special attacks based on special energy and armed status [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:105-112]().
*   **Modifier Selection**: Masks modifier selection actions during the draft phase [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:128-135]().
*   **Grapple Parry**: Masks grapple parry actions when the boss's grapple is active [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:137-143]().

Sources:
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc:21-28]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc:32-34]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc:64-65]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc:77-78]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc:79-82]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:25-144]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:35-39]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:41-50]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:52-91]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:93-103]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:105-112]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:128-135]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:137-143]()
*   [ocean/osrs/tests/test_colosseum_modifiers.c:81-81]()

## Reward Steps

The reward function in the Colosseum environment is designed to encourage agents to progress through waves, deal damage, and defeat the boss efficiently.

### Reward Components
The `col_shaped_reward` function [ocean/osrs/encounters/colosseum/encounter_colosseum_reward_step.inc:153-170]() calculates the immediate reward for each tick, composed of:
*   **Damage Dealt**: `damage_reward_coeff` multiplied by `fresh_damage_dealt` (damage to new HP pools) and `boss_damage_reward_coeff` for damage to the boss [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:90-90, 100-101]().
*   **Boss Phase Bonus**: `boss_phase_bonus` is awarded when the agent progresses to a new boss phase [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:103-103]().
*   **Wave Clear Bonus**: `wave_clear_bonus` is awarded upon clearing a wave [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:102-102]().
*   **Win Bonus**: `win_bonus` is given for successfully completing the entire encounter [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:104-104]().
*   **Death Penalty**: `death_penalty_coeff` is applied if the player dies [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:105-105]().
*   **Timeout Penalty**: `timeout_penalty` is applied if the episode ends due to a timeout [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:106-106]().

### Episode Outcome Score
The `col_episode_outcome_score` function [ocean/osrs/encounters/colosseum/encounter_colosseum_reward_step.inc:77-86]() calculates a final score for the episode, which is a function of waves cleared and progress within the current wave or boss fight. This score is recorded in `s->log.outcome_score` at the end of the episode [ocean/osrs/encounters/colosseum/encounter_colosseum_reward_step.inc:88-90]().

### Reward Accumulation and Logging
The `col_accumulate_tick_stats` function [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:3-3]() aggregates various statistics and rewards per tick into the `s->log` structure. This includes total damage dealt, damage received, prayer correctness, and avoidance metrics.

Sources:
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:3-3]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reward_step.inc:77-86]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reward_step.inc:88-90]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reward_step.inc:153-170]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:90-90]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:100-101]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:102-102]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:103-103]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:104-104]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:105-105]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:106-106]()

## Golden and Modifier Tests

The Colosseum environment includes robust testing to ensure deterministic behavior and correct modifier application.

### Golden Tests
The `test_colosseum_golden.c` file [ocean/osrs/tests/test_colosseum_golden.c:1-236]() implements "golden" tests. These tests run a fixed set of episodes with predefined seeds and actions, then compare the resulting FNV hash of observations, rewards, and state variables against a baseline [ocean/osrs/tests/test_colosseum_golden.c:185-198]().
*   `run_episode` [ocean/osrs/tests/test_colosseum_golden.c:61-93]() simulates an episode, collecting observations and calculating the hash.
*   `fill_actions` [ocean/osrs/tests/test_colosseum_golden.c:45-59]() generates actions using a pseudo-random number generator (`splitmix64`) to ensure reproducibility.
*   The `CONFIGS` array [ocean/osrs/tests/test_colosseum_golden.c:95-180]() defines various test scenarios, including different starting waves and seeds.

### Modifier Tests
The `test_colosseum_modifiers.c` file [ocean/osrs/tests/test_colosseum_modifiers.c:1-9366]() specifically tests the behavior of individual modifiers. It uses a similar approach of setting up specific scenarios and asserting expected outcomes.
*   `assert_child_aborts` [ocean/osrs/tests/test_colosseum_modifiers.c:23-41]() is a utility to test conditions that are expected to cause an `abort()`, such as invalid configuration values.
*   Functions like `advance_to_wave_spawn` [ocean/osrs/tests/test_colosseum_modifiers.c:84-98]() and `complete_open_draft` [ocean/osrs/tests/test_colosseum_modifiers.c:107-114]() are used to control the environment state for testing modifier interactions.

### Determinism
The use of fixed seeds (`env_seed`, `action_seed`) and deterministic pseudo-random number generators (`splitmix64`) is crucial for ensuring that the environment behaves identically across runs, which is a cornerstone of reinforcement learning research.

Sources:
*   [ocean/osrs/tests/test_colosseum_golden.c:1-236]()
*   [ocean/osrs/tests/test_colosseum_golden.c:45-59]()
*   [ocean/osrs/tests/test_colosseum_golden.c:61-93]()
*   [ocean/osrs/tests/test_colosseum_golden.c:95-180]()
*   [ocean/osrs/tests/test_colosseum_golden.c:185-198]()
*   [ocean/osrs/tests/test_colosseum_modifiers.c:1-9366]()
*   [ocean/osrs/tests/test_colosseum_modifiers.c:23-41]()
*   [ocean/osrs/tests/test_colosseum_modifiers.c:84-98]()
*   [ocean/osrs/tests/test_colosseum_modifiers.c:107-114]()

## Colosseum Encounter Architecture

```mermaid
graph TD
    subgraph "PufferLib OSRS Colosseum Environment"
        A[puf_init] --> B(ColosseumContext col_init_context_typed)
        B --> C{ColosseumState col_reset_ctx}
        C -- "Initial State" --> D[col_spawn_wave]
        D -- "Wave NPCs" --> E[col_init_npc]
        E --> F[col_stamp_npc_collision]

        subgraph "Main Loop (puf_step)"
            G[col_player_pretick] --> H{Player Actions}
            H -- "COLO_HEAD_MODIFIER_SELECT" --> I[col_modifier_apply_selection]
            H -- "COLO_HEAD_PRIMARY (Move/Attack)" --> J[col_primary_action_valid]
            H -- "COLO_HEAD_PRAYER/OFFENSIVE" --> K[encounter_apply_overhead_action/offensive_action]
            H -- "COLO_HEAD_EAT/DRINK" --> L[osrs_can_eat_consumable_kind/col_drink_has_effect]
            H -- "COLO_HEAD_SPEC" --> M[osrs_spec_cost]
            H -- "COLO_HEAD_GRAPPLE_PARRY" --> N[Sol Heredit Parry Logic]

            O[col_tick_player_ctx] --> P[col_resolve_player_projectiles_on_npcs_ctx]
            P --> Q[col_apply_npc_death]
            Q --> R[col_hazard_on_npc_death]
            Q --> S[col_mod_on_owner_death]

            T[col_tick_npcs_ctx] --> U[NPC Movement Logic]
            U --> V[NPC Attack Logic]
            V --> W[col_damage_player_from]

            X[col_sol_boss_tick] -- "If COLO_WAVE_BOSS" --> Y[Sol Heredit Mechanics]

            Z[col_accumulate_tick_stats] --> AA[col_shaped_reward]
            AA --> BB[Reward Calculation]
            BB --> CC[col_record_reward_clamp_headroom]

            DD[col_write_obs_ctx] --> EE[Observation Generation]
            DD --> FF[col_write_mask_ctx]
            FF --> GG[Action Masking]

            HH{Episode Over?} -- "col_is_terminal_ctx" --> II[col_episode_outcome_score]
        end
    end

    subgraph "Configuration and Testing"
        J[INI Config] --> B
        J --> C
        J --> I
        J --> AA

        K[test_colosseum_golden.c] --> C
        K --> G
        K --> DD
        K --> AA
        K --> HH

        L[test_colosseum_modifiers.c] --> C
        L --> I
        L --> DD
    end

    style A fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style B fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style C fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style D fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style E fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style F fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style G fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style H fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style I fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style J fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style K fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style L fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style M fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style N fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style O fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style P fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style Q fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style R fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style S fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style T fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style U fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style V fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style W fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style X fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style Y fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style Z fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style AA fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style BB fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style CC fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style DD fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style EE fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style FF fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style GG fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style HH fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style II fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style J fill:#CCEEFF,stroke:#0055AA,stroke-width:2px
    style K fill:#CCEEFF,stroke:#0055AA,stroke-width:2px
    style L fill:#CCEEFF,stroke:#0055AA,stroke-width:2px
```
Title: Colosseum Encounter High-Level Data Flow
Sources:
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_combat.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reward_step.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc]()
*   [ocean/osrs/tests/test_colosseum_golden.c]()
*   [ocean/osrs/tests/test_colosseum_modifiers.c]()

```mermaid
graph TD
    subgraph "ColosseumState (s)"
        S_Player[Player player]
        S_Npcs[ColoNPC npcs[COLO_MAX_NPCS]]
        S_Modifiers[ColoModifiers modifiers]
        S_Sol[ColoSolState sol]
        S_Wave[int wave, wave_spawn_delay]
        S_Rng[uint32_t rng_state]
        S_Log[ColoLog log]
        S_TickScratch[ColoTickScratch tick_scratch]
        S_LoadoutStats[EncounterLoadoutStats loadout_stats_live]
        S_Effects[OsrsEquipmentEffectProfile effects_live]
        S_Reward[float reward]
        S_EpisodeOver[int episode_over]
    end

    subgraph "ColosseumContext (ctx)"
        C_Config[ColConfig config]
        C_Topology[EncounterArenaTopology* route_topology]
        C_RenderHits[int npc_render_hit_count[], npc_render_hit_damage[][]]
    end

    subgraph "Key Functions"
        F_InitContext(col_init_context_typed)
        F_Reset(col_reset_ctx)
        F_Step(col_step_ctx)
        F_WriteObs(col_write_obs_ctx)
        F_WriteMask(col_write_mask_ctx)
        F_GetReward(col_get_reward_ctx)
        F_IsTerminal(col_is_terminal_ctx)
        F_SpawnWave(col_spawn_wave)
        F_ApplyModifier(col_modifier_apply_selection)
        F_TickPlayer(col_tick_player_ctx)
        F_TickNpcs(col_tick_npcs_ctx)
        F_TickBoss(col_sol_boss_tick)
        F_ShapedReward(col_shaped_reward)
        F_AccumulateStats(col_accumulate_tick_stats)
    end

    S_Player -- "Player state" --> F_TickPlayer
    S_Npcs -- "NPC states" --> F_TickNpcs
    S_Npcs -- "NPC states" --> F_WriteObs
    S_Modifiers -- "Active modifiers" --> F_ApplyModifier
    S_Modifiers -- "Active modifiers" --> F_WriteMask
    S_Sol -- "Boss state" --> F_TickBoss
    S_Wave -- "Current wave" --> F_SpawnWave
    S_Rng -- "Randomness" --> F_Reset
    S_Rng -- "Randomness" --> F_SpawnWave
    S_Log -- "Episode stats" --> F_AccumulateStats
    S_TickScratch -- "Tick-specific stats" --> F_ShapedReward
    S_LoadoutStats -- "Player combat stats" --> F_TickPlayer
    S_Effects -- "Player item effects" --> F_TickPlayer
    S_Reward -- "Current reward" --> F_GetReward
    S_EpisodeOver -- "Terminal flag" --> F_IsTerminal

    C_Config -- "Environment parameters" --> F_Reset
    C_Config -- "Environment parameters" --> F_ShapedReward
    C_Topology -- "Arena layout" --> F_SpawnWave
    C_RenderHits -- "Render data" --> F_TickPlayer
    C_RenderHits -- "Render data" --> F_TickNpcs

    F_InitContext --> C_Config
    F_Reset --> S_Player
    F_Reset --> S_Npcs
    F_Reset --> S_Modifiers
    F_Reset --> S_Sol
    F_Reset --> S_Wave
    F_Reset --> S_Rng
    F_Reset --> S_Log
    F_Reset --> S_TickScratch

    F_Step -- "Updates" --> S_Player
    F_Step -- "Updates" --> S_Npcs
    F_Step -- "Updates" --> S_Modifiers
    F_Step -- "Updates" --> S_Sol
    F_Step -- "Updates" --> S_Wave
    F_Step -- "Updates" --> S_Log
    F_Step -- "Updates" --> S_TickScratch
    F_Step -- "Updates" --> S_Reward
    F_Step -- "Updates" --> S_EpisodeOver

    F_TickPlayer --> F_ShapedReward
    F_TickNpcs --> F_ShapedReward
    F_TickBoss --> F_ShapedReward
    F_ShapedReward --> S_Reward
    F_AccumulateStats --> S_Log
```
Title: Colosseum Encounter State and Context Interaction
Sources:
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_combat.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reward_step.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc]()
*   [ocean/osrs_colosseum/colosseum_profile.h]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_boss.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_lab_json.inc]()

---

# Page: Zulrah and PvP Encounters

# Zulrah and PvP Encounters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocean/osrs/encounters/encounter_nh_pvp.h](ocean/osrs/encounters/encounter_nh_pvp.h)
- [ocean/osrs/encounters/encounter_zulrah.h](ocean/osrs/encounters/encounter_zulrah.h)
- [ocean/osrs/osrs_encounter_player.h](ocean/osrs/osrs_encounter_player.h)
- [ocean/osrs/osrs_pathfinding.h](ocean/osrs/osrs_pathfinding.h)
- [ocean/osrs/osrs_pvp_actions.h](ocean/osrs/osrs_pvp_actions.h)
- [ocean/osrs/osrs_pvp_api.h](ocean/osrs/osrs_pvp_api.h)
- [ocean/osrs/osrs_pvp_movement.h](ocean/osrs/osrs_pvp_movement.h)
- [ocean/osrs/osrs_pvp_observations.h](ocean/osrs/osrs_pvp_observations.h)
- [ocean/osrs/tests/test_osrs_pvp_pending_hits.c](ocean/osrs/tests/test_osrs_pvp_pending_hits.c)
- [ocean/osrs/tests/test_zulrah_hit_delay.c](ocean/osrs/tests/test_zulrah_hit_delay.c)
- [ocean/osrs_colosseum/osrs_colosseum.c](ocean/osrs_colosseum/osrs_colosseum.c)
- [ocean/osrs_pvp/osrs_pvp.c](ocean/osrs_pvp/osrs_pvp.c)
- [ocean/osrs_zulrah/osrs_zulrah.c](ocean/osrs_zulrah/osrs_zulrah.c)

</details>



This page details the implementation of two distinct Old School RuneScape (OSRS) encounters within the PufferLib Ocean environment suite: Zulrah and the NH PvP encounter. It covers the simulation of Zulrah's rotation mechanics and the complex player-versus-player (PvP) dynamics, including movement, actions, observations, and pending-hit timing. It also describes their standalone environment wrappers.

## Zulrah Rotation Simulation

The Zulrah encounter simulates the boss fight against Zulrah, a serpentine boss with distinct attack styles and rotation phases. The environment is defined in [ocean/osrs/encounters/encounter_zulrah.h]().

### Zulrah State and Context

The `ZulrahState` struct holds the dynamic state of the Zulrah encounter, including the player's status, Zulrah's current form, position, and health, as well as active clouds and snakelings. The `ZulrahContext` struct provides static information about the arena, such as the `CollisionMap` and `EncounterArenaTopology` [ocean/osrs/encounters/encounter_zulrah.h:32-38]().

```c
typedef struct {
    const CollisionMap* collision_map;
    const EncounterArenaTopology* route_topology;
    OsrsActorRouteCache player_route_cache;
    int world_offset_x;
    int world_offset_y;
} ZulrahContext;
```
Sources:
- [ocean/osrs/encounters/encounter_zulrah.h:32-38]()

### Zulrah Forms and Positions

Zulrah can take on three forms: Green, Red, and Blue, each with different attack styles [ocean/osrs/encounters/encounter_zulrah.h:142-146](). It also moves between four fixed positions in the arena: North, South, East, and West [ocean/osrs/encounters/encounter_zulrah.h:39-50]().

```c
typedef enum {
    ZUL_FORM_GREEN = 0,
    ZUL_FORM_RED,
    ZUL_FORM_BLUE,
} ZulrahForm;

static const int ZUL_FORM_MONSTER_IDX[] = {
    [ZUL_FORM_GREEN] = MON_ZULRAH_GREEN,
    [ZUL_FORM_RED]   = MON_ZULRAH_RED,
    [ZUL_FORM_BLUE]  = MON_ZULRAH_BLUE,
};
```
Sources:
- [ocean/osrs/encounters/encounter_zulrah.h:142-146]()
- [ocean/osrs/encounters/encounter_zulrah.h:39-50]()

### Rotation Phases and Actions

The core of the Zulrah simulation is its rotation, which is a sequence of `ZulRotationPhase` structs. Each phase defines Zulrah's position, form, recommended player standing location, stall ticks, and a series of actions (`ZulAction`) [ocean/osrs/encounters/encounter_zulrah.h:174-181](). Actions can include ranged attacks, magic attacks, melee attacks, Jad-style attacks, cloud spawns, and snakeling spawns [ocean/osrs/encounters/encounter_zulrah.h:155-165](). There are four predefined rotations (`ZUL_ROT1` through `ZUL_ROT4`) that Zulrah follows [ocean/osrs/encounters/encounter_zulrah.h:226-228]().

```c
typedef enum {
    ZA_END = 0,
    ZA_RANGED,
    ZA_MAGIC_RANGED,
    ZA_MELEE,
    ZA_JAD_RM,
    ZA_JAD_MR,
    ZA_CLOUDS,
    ZA_SNAKELINGS,
    ZA_SNAKECLOUD_ALT,
    ZA_CLOUDSNAKE_ALT,
} ZulActionType;

typedef struct {
    uint8_t type;
    uint8_t count;
} ZulAction;

typedef struct {
    uint8_t position;
    uint8_t form;
    uint8_t stand;
    uint8_t stall;
    uint8_t phase_ticks;
    ZulAction actions[ZUL_MAX_PHASE_ACTIONS];
} ZulRotationPhase;
```
Sources:
- [ocean/osrs/encounters/encounter_zulrah.h:174-181]()
- [ocean/osrs/encounters/encounter_zulrah.h:155-165]()
- [ocean/osrs/encounters/encounter_zulrah.h:226-228]()

### Observation and Action Space

The Zulrah environment provides a detailed observation space (`ZUL_NUM_OBS`) and action space (`ZUL_NUM_ACTION_HEADS`, `ZUL_ACTION_MASK_SIZE`) for the agent. These include shared OSRS observations, as well as Zulrah-specific information like its current form, position, and the state of clouds and snakelings [ocean/osrs/encounters/encounter_zulrah.h:115-140]().

### Standalone Environment Wrapper

The `osrs_zulrah.c` file provides a standalone wrapper for the Zulrah encounter, enabling it to be run as a visual simulation. It defines `OSRS_VISUAL_DEFAULT_ENCOUNTER` as "zulrah" and `OSRS_VISUAL_WINDOW_TITLE` as "OSRS Zulrah Simulator" [ocean/osrs_zulrah/osrs_zulrah.c:1-4]().

## NH PvP Encounter

The NH (No-Honor) PvP encounter simulates a player-versus-player combat scenario in a wilderness setting. This environment focuses on complex interactions between two agents, including movement, combat, and item usage. The environment is defined in [ocean/osrs/encounters/encounter_nh_pvp.h]().

### PvP State and Context

The `NhPvpState` struct encapsulates the entire OSRS environment (`OsrsEnv`) for the PvP encounter [ocean/osrs/encounters/encounter_nh_pvp.h:15-17](). The `NhPvpContext` struct holds static information like the `CollisionMap` and `EncounterArenaTopology` for pathfinding [ocean/osrs/encounters/encounter_nh_pvp.h:20-23]().

```c
typedef struct {
    OsrsEnv env;
} NhPvpState;

typedef struct {
    const CollisionMap* collision_map;
    const EncounterArenaTopology* route_topology;
    OsrsActorRouteCache player_route_cache[NUM_AGENTS];
} NhPvpContext;
```
Sources:
- [ocean/osrs/encounters/encounter_nh_pvp.h:15-17]()
- [ocean/osrs/encounters/encounter_nh_pvp.h:20-23]()

### PvP Movement

PvP movement is crucial and involves pathfinding within the wilderness arena. The `pvp_topology_destination_selectable` function checks if a tile is within the wilderness and is walkable according to the `EncounterArenaTopology` [ocean/osrs/osrs_pvp_movement.h:10-27](). The `select_closest_candidate_tile` and `select_closest_adjacent_tile` functions help agents find optimal movement targets [ocean/osrs/osrs_pvp_movement.h:29-89]().

A `PvpRouteTopologyOwner` caches local move routes to optimize pathfinding for common movement actions [ocean/osrs/osrs_pvp_movement.h:92-98](). This cache is built by `pvp_local_move_routes_build` [ocean/osrs/osrs_pvp_movement.h:118-159]() and looked up by `pvp_local_move_route_lookup` [ocean/osrs/osrs_pvp_movement.h:161-188]().

#### Diagram: PvP Movement Data Flow

```mermaid
graph TD
    A[Player Action] --> B{Is Move Action?};
    B -- Yes --> C[Calculate Target Tile];
    C --> D{Is Target Selectable?};
    D -- Yes --> E[Find Closest Candidate Tile];
    E --> F[Build/Lookup Local Move Route];
    F --> G[Apply Route to Player Position];
    D -- No --> H[No Movement];

    subgraph "osrs_pvp_movement.h"
        D -- "pvp_topology_destination_selectable" --> E;
        E -- "select_closest_candidate_tile" --> F;
        F -- "pvp_local_move_routes_build" --> F;
        F -- "pvp_local_move_route_lookup" --> G;
    end

    subgraph "osrs_encounter_player.h"
        G -- "osrs_player_step_apply_route" --> PlayerState;
    end

    subgraph "osrs_pathfinding.h"
        D -- "encounter_arena_topology_tile_blocked" --> D;
    end
```
Sources:
- [ocean/osrs/osrs_pvp_movement.h:10-27]()
- [ocean/osrs/osrs_pvp_movement.h:29-89]()
- [ocean/osrs/osrs_pvp_movement.h:92-98]()
- [ocean/osrs/osrs_pvp_movement.h:118-159]()
- [ocean/osrs/osrs_pvp_movement.h:161-188]()
- [ocean/osrs/osrs_pathfinding.h]()
- [ocean/osrs/osrs_encounter_player.h]()

### PvP Actions

Agents in the PvP environment can perform a wide range of actions, including:
*   **Movement**: Controlled by `OSRS_HEAD_PRIMARY` action head, allowing movement to adjacent tiles or specific destinations [ocean/osrs/osrs_pvp_actions.h:63-77]().
*   **Prayer**: Activating overhead prayers (`OSRS_HEAD_OVERHEAD`) and offensive prayers (`OSRS_HEAD_OFFENSIVE`) [ocean/osrs/osrs_pvp_actions.h:78-79]().
*   **Attacks**: Basic weapon attacks, or casting spells like Ice Barrage or Blood Barrage (`OSRS_HEAD_SPELL`) [ocean/osrs/osrs_pvp_actions.h:81-86]().
*   **Consumables**: Eating food (`OSRS_HEAD_EAT`) like sharks or karambwans, and drinking potions (`OSRS_HEAD_DRINK`) such as brews, restores, or combat potions [ocean/osrs/osrs_pvp_actions.h:88-110](). The `pvp_apply_drink_one_dose_effect` function applies the effects of drinking potions [ocean/osrs/osrs_pvp_actions.h:127-170]().
*   **Special Attacks**: Using special attacks (`OSRS_HEAD_SPECIAL`) [ocean/osrs/osrs_pvp_actions.h:124-125]().
*   **Equipment Swapping**: Equipping items from the inventory (`OSRS_HEAD_EQUIP_SLOT`) [ocean/osrs/osrs_pvp_actions.h:35-37]().

The `human_to_pvp_actions` function translates human input commands into the environment's action format [ocean/osrs/osrs_pvp_actions.h:57-125]().

### PvP Observations

The observation space for the NH PvP environment (`NH_PVP_NUM_OBS`) includes shared OSRS observations and PvP-specific details. These include the opponent's health, prayer, relative position, active prayers, special energy, attack timer, consumable timers, frozen status, vengeance status, and observed spellbook [ocean/osrs/osrs_pvp_observations.h:125-156]().

```c
#define NH_PVP_SPECIFIC_OBS_SIZE 32
#define NH_PVP_NUM_OBS (OSRS_SHARED_OBS_SIZE + NH_PVP_SPECIFIC_OBS_SIZE)
```
Sources:
- [ocean/osrs/osrs_pvp_observations.h:12-13]()
- [ocean/osrs/osrs_pvp_observations.h:125-156]()

### Pending-Hit Timing

A critical aspect of OSRS combat, including PvP, is the timing of pending hits. Attacks do not deal damage instantly but are queued and resolved on subsequent ticks. The `test_zulrah_hit_delay.c` test file demonstrates how hit delays are calculated based on distance and attack style, matching game mechanics [ocean/osrs/tests/test_zulrah_hit_delay.c:7-19](). The `ticks_until_player_hit` and `ticks_until_zulrah_hit` functions simulate this process for Zulrah [ocean/osrs/tests/test_zulrah_hit_delay.c:64-95]().

The `test_osrs_pvp_pending_hits.c` file includes tests for the pending hit queue in PvP, ensuring it handles capacity and compaction correctly [ocean/osrs/tests/test_osrs_pvp_pending_hits.c:36-85]().

#### Diagram: Pending Hit Resolution

```mermaid
graph TD
    A[Attack Initiated] --> B{Queue Hit};
    B --> C[Pending Hit Queue];
    C --> D{Tick Advances};
    D --> E[Resolve Pending Hits];
    E -- "Damage Applied" --> F[Player/NPC Health Update];
    E -- "Hit Lands" --> G[Visual Event];

    subgraph "osrs_combat.h"
        B -- "queue_hit" --> C;
    end

    subgraph "osrs_encounter.h"
        E -- "encounter_resolve_player_pending_hits_observed" --> F;
    end

    subgraph "ocean/osrs/tests/test_zulrah_hit_delay.c"
        A -- "zul_attack_ranged/magic" --> B;
        E -- "ticks_until_player_hit" --> F;
        E -- "ticks_until_zulrah_hit" --> F;
    end

    subgraph "ocean/osrs/tests/test_osrs_pvp_pending_hits.c"
        B -- "queue_test_hit" --> C;
    end
```
Sources:
- [ocean/osrs/tests/test_zulrah_hit_delay.c:7-19]()
- [ocean/osrs/tests/test_zulrah_hit_delay.c:64-95]()
- [ocean/osrs/tests/test_osrs_pvp_pending_hits.c:36-85]()

### Standalone Environment Wrapper

Similar to Zulrah, the `osrs_pvp.c` file provides a standalone wrapper for the NH PvP encounter, allowing it to be run as a visual simulation. It sets `OSRS_VISUAL_DEFAULT_ENCOUNTER` to "nh_pvp" and `OSRS_VISUAL_WINDOW_TITLE` to "OSRS NH PvP Simulator" [ocean/osrs_pvp/osrs_pvp.c:1-4]().

Sources:
- [ocean/osrs_pvp/osrs_pvp.c:1-4]()

---

# Page: OSRS Rendering, GUI and Assets

# OSRS Rendering, GUI and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocean/osrs/asset_manifest.json](ocean/osrs/asset_manifest.json)
- [ocean/osrs/encounters/inferno/encounter_inferno_helpers.inc](ocean/osrs/encounters/inferno/encounter_inferno_helpers.inc)
- [ocean/osrs/encounters/inferno/encounter_inferno_player_actions.inc](ocean/osrs/encounters/inferno/encounter_inferno_player_actions.inc)
- [ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc](ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc)
- [ocean/osrs/osrs_asset_raylib.h](ocean/osrs/osrs_asset_raylib.h)
- [ocean/osrs/osrs_assets.h](ocean/osrs/osrs_assets.h)
- [ocean/osrs/osrs_assets_generated.h](ocean/osrs/osrs_assets_generated.h)
- [ocean/osrs/osrs_combat_visuals_generated.h](ocean/osrs/osrs_combat_visuals_generated.h)
- [ocean/osrs/osrs_encounter_visual_events.h](ocean/osrs/osrs_encounter_visual_events.h)
- [ocean/osrs/osrs_env_profile.h](ocean/osrs/osrs_env_profile.h)
- [ocean/osrs/osrs_gui.h](ocean/osrs/osrs_gui.h)
- [ocean/osrs/osrs_human_input.h](ocean/osrs/osrs_human_input.h)
- [ocean/osrs/osrs_inventory_clicks.h](ocean/osrs/osrs_inventory_clicks.h)
- [ocean/osrs/osrs_inventory_drag.h](ocean/osrs/osrs_inventory_drag.h)
- [ocean/osrs/osrs_models.h](ocean/osrs/osrs_models.h)
- [ocean/osrs/osrs_objects.h](ocean/osrs/osrs_objects.h)
- [ocean/osrs/osrs_puffer_render.c](ocean/osrs/osrs_puffer_render.c)
- [ocean/osrs/osrs_render.h](ocean/osrs/osrs_render.h)
- [ocean/osrs/osrs_visual.c](ocean/osrs/osrs_visual.c)
- [ocean/osrs/scripts/osrs_asset_manifest.py](ocean/osrs/scripts/osrs_asset_manifest.py)
- [ocean/osrs/scripts/setup-data.sh](ocean/osrs/scripts/setup-data.sh)
- [ocean/osrs/tests/test_inferno_attack_styles.c](ocean/osrs/tests/test_inferno_attack_styles.c)
- [ocean/osrs/tests/test_osrs_inventory_clicks.c](ocean/osrs/tests/test_osrs_inventory_clicks.c)
- [tests/test_osrs_asset_manifest_preload.py](tests/test_osrs_asset_manifest_preload.py)

</details>



This page details the rendering, graphical user interface (GUI), and asset management systems within the Old School RuneScape (OSRS) environment suite in PufferLib. It covers the `RenderClient` in `osrs_render.h`, the rendering of the game scene including models, terrain, and projectiles, the GUI for inventory interactions, human input processing, and the asset manifest pipeline used for managing game resources.

## RenderClient and Scene Rendering

The `RenderClient` struct, defined in [ocean/osrs/osrs_render.h](), is the central component for managing the visual state of the OSRS environment. It orchestrates the rendering of the 3D scene, including terrain, objects, NPCs, and player models. The rendering is built upon the Raylib library.

The `osrs_puffer_render_create` function [ocean/osrs/osrs_puffer_render.c:18-34]() initializes the renderer, loading collision maps and setting up the initial render scene. The `osrs_puffer_render_draw` function [ocean/osrs/osrs_puffer_render.c:37-72]() is called each frame to update and draw the scene. It handles tick-based updates, resetting visual state on episode restarts, and advancing the visual state based on game ticks.

### Scene Components

The OSRS rendering system visualizes several key components:

*   **Terrain**: The environment's ground and elevation are rendered using terrain data. This is managed by `osrs_terrain.h` and loaded during initialization.
*   **Models**: Player and NPC models are composite structures (`PlayerComposite` [ocean/osrs/osrs_render.h:148-168]()) that combine base vertices, vertex skins, and face indices. These models can be animated using `AnimModelState` [ocean/osrs/osrs_render.h:163]().
*   **Objects**: Static and interactive objects in the environment are rendered.
*   **Projectiles**: Spells and ranged attacks are visualized as `FlightProjectile` objects [ocean/osrs/osrs_render.h:105-142](). These projectiles have properties like source/destination coordinates, speed, height, curve, and associated models or graphical effects. The `osrs_emit_projectile_with_spec` function [ocean/osrs/osrs_encounter_visual_events.h:221-233]() is used to create and launch these visual projectiles.

### Rendering Pipeline

The rendering process involves:
1.  **Initialization**: `visual_init_render_scene` [ocean/osrs/osrs_puffer_render.c:33]() sets up the Raylib window, camera, and loads initial assets.
2.  **State Update**: On each game tick, `render_post_tick` [ocean/osrs/osrs_puffer_render.c:49]() updates the visual state of entities, including their positions, animations, and any new visual events like projectiles or damage splats.
3.  **Drawing**: The `pvp_render` function [ocean/osrs/osrs_puffer_render.c:52,65]() (and similar functions for other encounters) draws all elements to the screen using Raylib primitives and loaded models/textures.

### Entity Representation for Rendering

Entities (players and NPCs) are represented by `RenderEntity` structures. These structures contain information necessary for rendering, such as:
*   `entity_type`: Whether it's a player or NPC.
*   `npc_def_id`, `npc_slot`, `npc_instance_id`: Identifiers for NPCs.
*   `x`, `y`, `dest_x`, `dest_y`: Current and destination coordinates for movement.
*   `render_movement_kind`: Type of movement for animation.
*   `current_hitpoints`, `base_hitpoints`: Health information for health bars.
*   `npc_anim_id`: Current animation ID.
*   `equipped`: Array of equipped item IDs for player models.

The `osrs_render_entity_from_npc_spec` [ocean/osrs/osrs_encounter_visual_events.h:98-140]() and `osrs_render_entity_from_player_entity` [ocean/osrs/osrs_encounter_visual_events.h:191-204]() functions convert encounter-specific entity data into the generic `RenderEntity` format for rendering.

```mermaid
graph TD
    A[Encounter State] --> B{osrs_puffer_render_draw()};
    B --> C{render_post_tick()};
    C --> D[Update RenderEntity states];
    C --> E[Emit FlightProjectile events];
    D --> F[Render Terrain];
    D --> G[Render Objects];
    D --> H[Render Player Models];
    D --> I[Render NPC Models];
    E --> J[Render Projectiles];
    F & G & H & I & J --> K[Render GUI];
    K --> L[Display Frame (Raylib)];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style B fill:#f9f,stroke:#333,stroke-width:2px;
    style C fill:#f9f,stroke:#333,stroke-width:2px;
    style D fill:#ace,stroke:#333,stroke-width:2px;
    style E fill:#ace,stroke:#333,stroke-width:2px;
    style F fill:#ace,stroke:#333,stroke-width:2px;
    style G fill:#ace,stroke:#333,stroke-width:2px;
    style H fill:#ace,stroke:#333,stroke-width:2px;
    style I fill:#ace,stroke:#333,stroke-width:2px;
    style J fill:#ace,stroke:#333,stroke-width:2px;
    style K fill:#ace,stroke:#333,stroke-width:2px;
    style L fill:#ace,stroke:#333,stroke-width:2px;
```
**Diagram: OSRS Rendering Data Flow**
Sources: [ocean/osrs/osrs_render.h](), [ocean/osrs/osrs_puffer_render.c:18-72](), [ocean/osrs/osrs_encounter_visual_events.h:98-140]()

## GUI and Human Input

The OSRS environment includes a detailed GUI that mimics the in-game interface, allowing for human interaction and visual debugging. The GUI elements are defined in `osrs_gui.h`.

### GUI Structure

The GUI is composed of several panels and interactive elements:
*   **Minimap**: Displays a top-down view of the environment [ocean/osrs/osrs_gui.h:41-45]().
*   **Orbs**: Health, prayer, and run energy orbs [ocean/osrs/osrs_gui.h:57-67]().
*   **Side Menu**: Contains various tabs for combat, stats, inventory, equipment, prayer, and spellbook [ocean/osrs/osrs_gui.h:81-90]().
*   **Inventory Grid**: Displays items in the player's inventory [ocean/osrs/osrs_gui.h:207]().

### Inventory Clicks and Drag

The GUI supports interactive inventory management:
*   **Clicks**: Players can click on inventory slots to perform actions like equipping items, eating food, or drinking potions. The `osrs_item_click_action` function [ocean/osrs/tests/test_osrs_inventory_clicks.c:21]() determines the action associated with an item. `osrs_inventory_cell_click_interpret` [ocean/osrs/tests/test_osrs_inventory_clicks.c:155]() interprets clicks on inventory cells.
*   **Drag and Drop**: The system also supports dragging items between inventory slots or onto equipped slots. This functionality is managed by `osrs_inventory_drag.h`.

### Human Input

Human input is captured and translated into game actions. The `HumanInput` struct [ocean/osrs/tests/test_inferno_attack_styles.c:118-126]() stores pending actions such as movement, prayer activation, and targeting. This input is then processed by the environment to update the game state.

```mermaid
graph TD
    A[Human Input (Mouse/Keyboard)] --> B{osrs_human_input.h};
    B --> C[Process Clicks/Drags];
    C --> D{osrs_inventory_clicks.h};
    C --> E{osrs_inventory_drag.h};
    D --> F[Determine Item Action (Equip, Eat, Drink)];
    E --> G[Update Inventory/Equipment State];
    F & G --> H[Generate Game Actions];
    H --> I[Encounter State Update];
    I --> J[Render GUI (osrs_gui.h)];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style B fill:#f9f,stroke:#333,stroke-width:2px;
    style C fill:#f9f,stroke:#333,stroke-width:2px;
    style D fill:#f9f,stroke:#333,stroke-width:2px;
    style E fill:#f9f,stroke:#333,stroke-width:2px;
    style F fill:#ace,stroke:#333,stroke-width:2px;
    style G fill:#ace,stroke:#333,stroke-width:2px;
    style H fill:#ace,stroke:#333,stroke-width:2px;
    style I fill:#ace,stroke:#333,stroke-width:2px;
    style J fill:#ace,stroke:#333,stroke-width:2px;
```
**Diagram: GUI and Human Input Flow**
Sources: [ocean/osrs/osrs_gui.h](), [ocean/osrs/osrs_human_input.h](), [ocean/osrs/osrs_inventory_clicks.h](), [ocean/osrs/osrs_inventory_drag.h](), [ocean/osrs/tests/test_osrs_inventory_clicks.c:21,155](), [ocean/osrs/tests/test_inferno_attack_styles.c:118-126]()

## Asset Manifest Pipeline and `setup-data.sh`

The OSRS environment relies on a comprehensive asset management system to load various game resources like models, animations, textures, and UI sprites. This system is defined by `asset_manifest.json` [ocean/osrs/asset_manifest.json]() and orchestrated by the `setup-data.sh` script.

### Asset Manifest

The `asset_manifest.json` file [ocean/osrs/asset_manifest.json]() describes all required assets for the OSRS environments. It specifies:
*   `format` and `asset_version`: Metadata about the manifest.
*   `archive`: Details about the compressed archive containing the assets, including its name, URL, SHA256 hash for integrity verification, and `strip_components` for extraction.
*   `required_groups`: A list of asset groups, each with a `name` (e.g., "core", "inferno", "gui", "items") and a list of `files` belonging to that group. This allows for selective loading of assets based on the specific encounter or features required.

For example, the "gui" group lists numerous PNG files for GUI sprites [ocean/osrs/asset_manifest.json:101-205](), and the "items" group includes item sprites and `item_stack_variants.tsv`.

### `setup-data.sh`

The `setup-data.sh` script is responsible for downloading and preparing the assets. It reads the `asset_manifest.json` to:
1.  Download the specified asset archive (e.g., `osrs-assets-v22.tar.gz`).
2.  Verify the integrity of the downloaded archive using its SHA256 hash.
3.  Extract the contents of the archive to the appropriate `ocean/osrs/data` directory, respecting the `strip_components` directive.

This ensures that all necessary game resources are available in the correct locations before the environment is run. For web builds, the `osrs_asset_manifest.py` script generates `--preload-file` arguments for Emscripten, ensuring that only the necessary assets for the selected groups are included in the web assembly bundle. This is tested by `test_osrs_asset_manifest_preload.py` [tests/test_osrs_asset_manifest_preload.py:23-80]().

```mermaid
graph TD
    A[asset_manifest.json] --> B{setup-data.sh};
    B --> C[Download Asset Archive (URL, SHA256)];
    C --> D[Verify SHA256 Hash];
    D --> E[Extract Archive to ocean/osrs/data];
    E --> F[OSRS Environment (Runtime)];
    A --> G{osrs_asset_manifest.py (for Web Builds)};
    G --> H[Generate Emscripten --preload-file args];
    H --> I[Web Assembly Build];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style B fill:#f9f,stroke:#333,stroke-width:2px;
    style C fill:#ace,stroke:#333,stroke-width:2px;
    style D fill:#ace,stroke:#333,stroke-width:2px;
    style E fill:#ace,stroke:#333,stroke-width:2px;
    style F fill:#ace,stroke:#333,stroke-width:2px;
    style G fill:#f9f,stroke:#333,stroke-width:2px;
    style H fill:#ace,stroke:#333,stroke-width:2px;
    style I fill:#ace,stroke:#333,stroke-width:2px;
```
**Diagram: Asset Manifest Pipeline**
Sources: [ocean/osrs/asset_manifest.json](), [ocean/osrs/scripts/setup-data.sh](), [ocean/osrs/scripts/osrs_asset_manifest.py](), [tests/test_osrs_asset_manifest_preload.py:23-80]()

---

# Page: Large Game Ports: Craftax and NetHack

# Large Game Ports: Craftax and NetHack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/craftax.ini](config/craftax.ini)
- [config/nethack.ini](config/nethack.ini)
- [config/nmmo3.ini](config/nmmo3.ini)
- [ocean/battle/battle.h](ocean/battle/battle.h)
- [ocean/chess/chess.h](ocean/chess/chess.h)
- [ocean/craftax/craftax.h](ocean/craftax/craftax.h)
- [ocean/craftax/craftax_net.h](ocean/craftax/craftax_net.h)
- [ocean/craftax/craftax_parity.h](ocean/craftax/craftax_parity.h)
- [ocean/craftax/pack_textures.py](ocean/craftax/pack_textures.py)
- [ocean/craftax_classic/craftax_classic.h](ocean/craftax_classic/craftax_classic.h)
- [ocean/nethack/README.md](ocean/nethack/README.md)
- [ocean/nethack/depth.ini](ocean/nethack/depth.ini)
- [ocean/nethack/fs.h](ocean/nethack/fs.h)
- [ocean/nethack/macros.h](ocean/nethack/macros.h)
- [ocean/nethack/nethack.c](ocean/nethack/nethack.c)
- [ocean/nethack/nethack.cu](ocean/nethack/nethack.cu)
- [ocean/nethack/nethack.h](ocean/nethack/nethack.h)
- [ocean/nethack/netlib.h](ocean/nethack/netlib.h)
- [ocean/nethack/web.sh](ocean/nethack/web.sh)
- [ocean/nethack/web_shell.html](ocean/nethack/web_shell.html)
- [resources/chess/pieces.png](resources/chess/pieces.png)
- [resources/craftax/textures.png](resources/craftax/textures.png)
- [resources/nethack/msgcode128.bin](resources/nethack/msgcode128.bin)
- [tests/bench_craftax_sps.c](tests/bench_craftax_sps.c)
- [tests/craftax_parity.py](tests/craftax_parity.py)
- [tests/test_nethack_cuda.cu](tests/test_nethack_cuda.cu)
- [tests/test_nethack_encoder.py](tests/test_nethack_encoder.py)

</details>



This page details the implementation of two large game ports within the PufferLib Ocean environment suite: Craftax and NetHack. These environments showcase PufferLib's capabilities for handling complex game logic, large observation spaces, and intricate action spaces, including features like world generation, mob AI, factored action spaces, and action masking.

## Craftax

Craftax is a faithful C port of the original JAX-based Craftax environment. It features procedurally generated worlds, diverse mobs, and a rich set of player interactions. Unlike the original JAX version which relies on `treefry` for stateless randomness, this C port uses `rand_r` with a single seed per environment, simplifying the randomness management while maintaining game mechanics parity.

The Craftax environment is defined in [ocean/craftax/craftax.h]().

### Environment State and Observations

The core of the Craftax environment is the `State` struct [ocean/craftax/craftax.h:60-123](), which encapsulates all dynamic aspects of the game world and the player. This includes:

*   `map`: A 3D array representing the game world's blocks across multiple levels.
*   `item_map`: A 3D array for items on the map.
*   `light_map`: A 3D array for light levels.
*   `mob_bits`, `spawn_land`, `spawn_grave`, `spawn_water`: Bitmasks for efficient tracking of mob presence and spawnable tiles.
*   `player_position`, `player_level`, `player_direction`: Player's spatial and directional state.
*   `player_health`, `player_food`, `player_drink`, `player_energy`, `player_mana`: Player's intrinsic stats.
*   `inventory`: A detailed `Inventory` struct [ocean/craftax/craftax.h:33-50]() tracking all player-held items.
*   `melee_mobs`, `passive_mobs`, `ranged_mobs`, `mob_projectiles`, `player_projectiles`: Arrays of `Mobs` structs [ocean/craftax/craftax.h:52-58]() to manage different types of entities and their projectiles.
*   `achievements`: An array to track player achievements.
*   `state_rng`: The random number generator state for the environment.

The observation space (`obs_t`) is defined as `float` [ocean/craftax/craftax.h:15](), indicating that observations are typically floating-point values, likely normalized or encoded representations of the raw state.

### Randomness and World Generation

Craftax uses `rand_r` for its random number generation [ocean/craftax/craftax.h:164-166](). This allows for per-environment seeding and independent random sequences, which is simpler than the `treefry` approach used in the original JAX version. A notable function is `rng_f32_at` [ocean/craftax/craftax.h:177-182](), which generates a float based on a seed mixed with a cell index, ensuring independent draws for features like Perlin noise, ore, or tree fields, avoiding LCG lattice artifacts.

### Actions and Action Masking

The action space for Craftax is defined by `ACT_SIZES {ATN_DIM}` and `NUM_ATNS 1` [ocean/craftax/craftax.h:21-22](). The `Env` struct includes a `use_action_mask` flag [ocean/craftax/craftax.h:160](), indicating support for action masking, where invalid actions can be dynamically disallowed.

### Rendering and Assets

Craftax supports rendering, with assets packed into `resources/craftax/textures.png`. The `pack_textures.py` script [ocean/craftax/pack_textures.py]() is responsible for compiling the individual PNG assets into a single atlas. This atlas is organized into a 16-column row-major RGBA format, with specific regions allocated for blocks, player sprites, items, mobs, arrows, armor, weapons, potions, HUD elements, and enchantments [ocean/craftax/pack_textures.py:6-24]().

### Configuration

The `config/craftax.ini` file [config/craftax.ini]() provides detailed configuration options for the Craftax environment, including:

*   `total_agents`: Number of parallel agents.
*   `reset_pool_size`: Size of the environment reset pool.
*   `action_mask`: Enables or disables action masking.
*   Hyperparameters for training, such as `learning_rate`, `gamma`, `gae_lambda`, `clip_coef`, `vf_coef`, `ent_coef`, and `minibatch_size`.

### Craftax Parity Testing

The `craftax_parity.h` file and `tests/craftax_parity.py` indicate that there is a version of Craftax specifically designed for parity testing against the original JAX implementation. This is crucial for ensuring that the C port accurately replicates the behavior of the reference environment.

### Diagram: Craftax Environment Data Flow

```mermaid
graph TD
    subgraph "PufferLib Trainer"
        A[Trainer] --> B(puf_init)
        B --> C(puf_reset)
        C --> D(puf_step)
        D --> E(puf_render)
    end

    subgraph "Craftax Environment (ocean/craftax/craftax.h)"
        F[Env Struct]
        G[State Struct]
        H[Inventory Struct]
        I[Mobs Struct]
        J[Random Number Generation]
        K[Action Masking Logic]
        L[World Generation Logic]
    end

    subgraph "Craftax Assets"
        M[Individual PNG Assets]
        N[pack_textures.py]
        O[resources/craftax/textures.png]
    end

    subgraph "Configuration"
        P[config/craftax.ini]
    end

    A -- "Configures" --> P
    P -- "Initializes" --> F
    F -- "Contains" --> G
    G -- "Contains" --> H
    G -- "Contains" --> I
    C -- "Updates" --> G
    D -- "Updates" --> G
    D -- "Uses" --> K
    G -- "Uses" --> J
    C -- "Uses" --> L
    M -- "Packed by" --> N
    N -- "Generates" --> O
    E -- "Uses" --> O
```
Sources:
[ocean/craftax/craftax.h:33-50]()
[ocean/craftax/craftax.h:52-58]()
[ocean/craftax/craftax.h:60-123]()
[ocean/craftax/craftax.h:15]()
[ocean/craftax/craftax.h:164-166]()
[ocean/craftax/craftax.h:177-182]()
[ocean/craftax/craftax.h:21-22]()
[ocean/craftax/craftax.h:160]()
[ocean/craftax/pack_textures.py:6-24]()
[config/craftax.ini]()

## NetHack

The NetHack environment in PufferLib is a robust integration of the `fast-nle` library, providing a highly configurable and performant version of the classic roguelike game. It features a factored action space, action masking, and sophisticated CPU/CUDA encoders for observations.

### Fast-NLE Integration

The NetHack environment leverages `fast-nle`, a C-based library for NetHack, to provide a fast and efficient simulation. Each PufferLib environment instance manages its own `nle_ctx_t` (NetHack context) and a private `vardir` (variable directory) on `tmpfs` [ocean/nethack/nethack.h:2-3](). This ensures isolation and prevents interference between parallel environment instances. The `fs.h` file [ocean/nethack/fs.h]() handles the filesystem plumbing for creating and managing these private `vardir`s.

Key `nle` functions are exposed and used, such as `nle_start`, `nle_step`, `nle_obs_refresh`, and `nle_end` [ocean/nethack/nethack.h:28-45]().

### Environment State and Observations

The `Env` struct for NetHack [ocean/nethack/nethack.h:63-142]() contains:

*   `ctx`: The `nle_ctx_t` pointer to the NetHack game context.
*   `obs`: An `nle_obs` struct holding the raw observations from the game.
*   `glyphs`: A pointer to the glyph grid, which can be either a local buffer (`glyphs_local`) or directly bound to the agent's observation slot for efficiency [ocean/nethack/nethack.h:160-168]().
*   `blstats`, `message`, `misc`, `internal`: Various game statistics and messages.
*   `inv_glyphs`, `inv_true`, `inv_letters`, `inv_oclasses`, `inv_state`: Detailed inventory information.
*   `spell_ids`, `spell_levs`, `spell_fails`, `spell_knows`: Spell-related data.
*   `action_mask`: A buffer for action masking.
*   Reward coefficients (`gold_coef`, `score_coef`, `exp_coef`, etc.) and flags (`mask_search20`, `mask_run`, `multi_role`) for reward shaping and environment customization.

The observation space (`obs_t`) is defined as `unsigned char` [ocean/nethack/nethack.h:19](), indicating byte-level observations. The `OBS_SIZE` is `NETHACK_OBS_SIZE` [ocean/nethack/nethack.h:53](), which is a large, structured observation space detailed in `netlib.h` [ocean/nethack/netlib.h:61-137](). This includes glyphs, blstats, extra integer features, inventory details, and message text.

### Factored Action Space and Action Masking

NetHack utilizes a factored action space, meaning actions are composed of multiple discrete choices. The `ACT_SIZES` macro [ocean/nethack/nethack.h:54-60]() defines 20 action heads:

1.  Main action verb (`NETHACK_NUM_ACTIONS`).
2.  12 inventory slots for various actions (e.g., applying, eating, dropping).
3.  6 direction choices for movement or targeting.
4.  1 spell slot.

Action masking is a critical feature, allowing the environment to dynamically disable invalid actions. The `action_mask` buffer in the `Env` struct [ocean/nethack/nethack.h:65]() is used for this purpose. The `nethack.c` file [ocean/nethack/nethack.c:43-45]() shows how the action mask is allocated and used in the CPU demo.

### CPU and CUDA Encoders

NetHack provides both CPU and CUDA encoders for processing observations.

*   **CPU Encoder**: The `nethack.c` file includes a CPU port of the CUDA encoder [ocean/nethack/nethack.c:123-156](), along with the PufferNet MinGRU/decoder. This is used for CPU-based inference and demonstrations.
*   **CUDA Encoder**: The `nethack.cu` file [ocean/nethack/nethack.cu]() implements the CUDA encoder, which is optimized for GPU execution. It processes the glyph grid, blstats, and other observation components. It uses a shared glyph embedding and two views of the map: an egocentric 9x9 crop and a global 5x5-patch view. It also includes various feature engineering steps for blstats, inventory, and spell information. The CUDA encoder is designed for bit-deterministic backward passes using fixed-point integer atomics and `cublas` for GEMMs.

### Configuration and Reward Shaping

The `config/nethack.ini` file [config/nethack.ini]() provides extensive configuration for the NetHack environment, including:

*   `gold_coef`, `score_coef`, `exp_coef`, `descent_coef`, `floor_coef`, `xp_coef`, `scout_coef`, `death_penalty`: Coefficients for reward shaping, allowing fine-grained control over the reward function.
*   `mask_search20`, `mask_run`: Flags to mask specific actions (e.g., `SEARCH20`, `RUN`).
*   `multi_role`: Enables random role/race/gender/alignment per reset for challenge protocols.
*   Training hyperparameters like `learning_rate`, `gamma`, `gae_lambda`, `clip_coef`, `vf_coef`, `ent_coef`, and `minibatch_size`.

The `depth.ini` file [ocean/nethack/depth.ini]() provides a specific "depth recipe" configuration, which is a tuned set of hyperparameters and environment flags (e.g., `mask_search20 = 1`, `mask_run = 1`, `multi_role = 1`) that achieved a winning performance in a specific challenge.

### Diagram: NetHack Observation Processing Pipeline

```mermaid
graph TD
    subgraph "NetHack Environment (ocean/nethack/nethack.h)"
        A[Raw nle_obs] --> B{Observation Binding}
        B -- "Glyphs bound to agent obs slot" --> C[Glyph Grid (NH_GRID)]
        B -- "Other data" --> D[BLStats]
        B --> E[Extra Ints]
        B --> F[Inventory Data]
        B --> G[Message Text]
    end

    subgraph "NetHack Encoder (ocean/nethack/nethack.cu / nethack.c)"
        C --> C1[Glyph Embedding]
        C1 --> C2[Egocentric 9x9 Crop View]
        C1 --> C3[Global 5x5 Patch View]
        D --> D1[BLStats Feature Engineering]
        E --> E1[Extra Ints Feature Engineering]
        F --> F1[Inventory Feature Engineering]
        G --> G1[Message Trigram Embedding]
        C2 --> H[Local Branch MLP]
        C3 --> I[Global Branch MLP (Max Pooling)]
        D1 --> J[BLStats MLP]
        E1 --> J
        F1 --> K[Inventory Attention Pool]
        G1 --> L[Message Branch MLP]
        H & I & J & K & L --> M[Concatenated Features]
        M --> N[MinGRU RNN]
        N --> O[Policy Heads]
        N --> P[Value Head]
    end

    subgraph "Action Space"
        Q[Factored Action Space]
        R[Action Masking]
    end

    O -- "Logits" --> Q
    Q -- "Masked by" --> R
    R -- "Sampled Action" --> A

    style C1 fill:#f9f,stroke:#333,stroke-width:2px
    style C2 fill:#f9f,stroke:#333,stroke-width:2px
    style C3 fill:#f9f,stroke:#333,stroke-width:2px
    style D1 fill:#f9f,stroke:#333,stroke-width:2px
    style E1 fill:#f9f,stroke:#333,stroke-width:2px
    style F1 fill:#f9f,stroke:#333,stroke-width:2px
    style G1 fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#f9f,stroke:#333,stroke-width:2px
    style L fill:#f9f,stroke:#333,stroke-width:2px
    style M fill:#f9f,stroke:#333,stroke-width:2px
    style N fill:#f9f,stroke:#333,stroke-width:2px
    style O fill:#f9f,stroke:#333,stroke-width:2px
    style P fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
[ocean/nethack/nethack.h:2-3]()
[ocean/nethack/nethack.h:28-45]()
[ocean/nethack/nethack.h:63-142]()
[ocean/nethack/nethack.h:160-168]()
[ocean/nethack/nethack.h:19]()
[ocean/nethack/nethack.h:53]()
[ocean/nethack/netlib.h:61-137]()
[ocean/nethack/nethack.h:54-60]()
[ocean/nethack/nethack.h:65]()
[ocean/nethack/nethack.c:43-45]()
[ocean/nethack/nethack.c:123-156]()
[ocean/nethack/nethack.cu]()
[config/nethack.ini]()
[ocean/nethack/depth.ini]()

---

# Page: Physics, Robotics and Control Environments

# Physics, Robotics and Control Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/docking.ini](config/docking.ini)
- [config/double_pendulum.ini](config/double_pendulum.ini)
- [config/drone.ini](config/drone.ini)
- [config/wef.ini](config/wef.ini)
- [ocean/docking/docking.h](ocean/docking/docking.h)
- [ocean/double_pendulum/double_pendulum.h](ocean/double_pendulum/double_pendulum.h)
- [ocean/drone/drone.h](ocean/drone/drone.h)
- [ocean/drone/dronelib.h](ocean/drone/dronelib.h)
- [ocean/drone/physics.h](ocean/drone/physics.h)
- [ocean/drone/render.h](ocean/drone/render.h)
- [ocean/drone/task_hover.h](ocean/drone/task_hover.h)
- [ocean/drone/task_race.h](ocean/drone/task_race.h)
- [ocean/drone/tasklib.h](ocean/drone/tasklib.h)
- [ocean/terraform/terraform.h](ocean/terraform/terraform.h)
- [ocean/wef/bench_field_breakdown.c](ocean/wef/bench_field_breakdown.c)
- [ocean/wef/bench_vec2_style.c](ocean/wef/bench_vec2_style.c)
- [ocean/wef/numerics_check.c](ocean/wef/numerics_check.c)
- [ocean/wef/profile.c](ocean/wef/profile.c)
- [ocean/wef/run_profile.sh](ocean/wef/run_profile.sh)
- [ocean/wef/wef.h](ocean/wef/wef.h)

</details>



This page details the continuous-control environments available in PufferLib, focusing on physics-based simulations and robotics tasks. These environments are designed to challenge agents with complex dynamics, multi-task objectives, and continuous action spaces. We cover the multi-task drone simulator, the `robot_arm` CUDA physics environment, `docking`, `double_pendulum`, `cartpole`, `wef` (Weakly Electric Fish), and `terraform`.

## Drone Simulator

The drone simulator [ocean/drone/drone.h]() is a multi-task environment based on the `tensaur/drone` project. It features SIMD physics and supports various tasks such as hovering, racing through rings, and formation flying (sphere, cube, flag).

### Implementation Details

The core physics simulation is handled by `dronelib.h` [ocean/drone/dronelib.h](), which defines physical constants for a Crazyflie-like drone, including mass, inertia, thrust coefficients, and drag. The simulation runs at a high frequency (500 Hz, `DT = 0.002f`) [ocean/drone/dronelib.h:48-48](), with actions applied at 100 Hz (`ACTION_DT`) [ocean/drone/dronelib.h:50-50]().

The `DroneEnv` struct [ocean/drone/drone.h:67-105]() manages the state of multiple drones (`MAX_DRONES = 256`) [ocean/drone/drone.h:24-24]() and the current task. It includes shared reward shaping parameters (`alpha_vel`, `alpha_omega`, `alpha_action`) and domain randomization (`dr`) [ocean/drone/drone.h:85-91]().

#### Physics Integration

The physics engine is initialized in `init` [ocean/drone/drone.h:118-126]() via `physics_init`. The `drone_tick` function [ocean/drone/drone.h:172-217]() advances the simulation by one `ACTION_DT` step, applying actions and updating drone states. It calls `physics_step` [ocean/drone/drone.h:176-176]() to perform the actual physics calculations.

#### Multi-Task Design

The drone environment supports multiple tasks, defined by the `TaskType` enum [ocean/drone/drone.h:31-37](). These tasks include:
*   **Hovering (`TASK_HOVER`)**: Agents learn to maintain a stable position. The `hover_init`, `hover_close`, `hover_reset`, `hover_reward`, `hover_done`, and `hover_log` functions [ocean/drone/task_hover.h:27-179]() manage this task. Agents are rewarded for low distance, velocity, and angular velocity [ocean/drone/task_hover.h:62-67]().
*   **Racing (`TASK_RACE`)**: Agents navigate through a sequence of rings. The `race_init`, `race_close`, `race_env_reset`, `race_reset`, and `race_reward` functions [ocean/drone/task_race.h:29-186]() handle this task. Rewards are given for passing rings and penalties for collisions or going out of bounds [ocean/drone/task_race.h:176-184]().
*   **Formation Flying (`TASK_SPHERE`, `TASK_CUBE`, `TASK_FLAG`)**: Drones are assigned target positions in a spherical, cubic, or flag-like arrangement. These tasks reuse the `hover_reset_to` logic [ocean/drone/task_hover.h:70-92]() to set initial positions and targets.

Task sampling fractions (`hover_frac`, `race_frac`, etc.) are configured in `config/drone.ini` [config/drone.ini:18-22]() to control the distribution of tasks during training.

#### Observations and Actions

Observations (`OBS_SIZE = 23`) [ocean/drone/dronelib.h:45-45]() are computed by `compute_drone_observations` [ocean/drone/drone.h:151-152]() and include drone position, velocity, orientation, and target information. Actions (`NUM_ATNS = 4`) [ocean/drone/drone.h:23-23]() are continuous values representing motor RPMs.

#### Domain Randomization

Domain randomization (`dr`) [config/drone.ini:25-25]() is applied to drone parameters like mass, inertia, and thrust coefficients during `init_drone` [ocean/drone/dronelib.h:206-218]() to improve policy robustness.

#### Logging

The `Log` struct [ocean/drone/drone.h:56-63]() tracks performance metrics such as episode return, length, and task-specific scores. The `add_log` function [ocean/drone/drone.h:129-135]() updates these metrics at the end of each episode.

#### Rendering

The `render.h` [ocean/drone/render.h]() file provides Raylib-based rendering for visualization. It includes camera controls, drone model loading, and propeller animations.

### Drone Environment Data Flow

```mermaid
graph TD
    subgraph "PufferLib Trainer"
        A[puf_reset] --> B{Task Selection}
        B --> C[Task-specific Reset (e.g., hover_reset, race_reset)]
        C --> D[init_drone (with DR)]
        D --> E[physics_set_drone]
        E --> F[compute_observations]
    end

    subgraph "DroneEnv Loop (puf_step)"
        F --> G[drone_tick]
        G --> H[physics_step (applies actions)]
        H --> I[Update Drone State]
        I --> J[Task-specific Reward (e.g., hover_reward, race_reward)]
        J --> K{Done Condition?}
        K -- Yes --> L[add_log]
        L --> C
        K -- No --> F
    end

    subgraph "Physics Engine (dronelib)"
        H --> P[Integrate Forces/Torques]
        P --> Q[Update Position/Orientation]
    end

    subgraph "Configuration"
        R[config/drone.ini] --> B
        R --> D
        R --> J
    end

    subgraph "Rendering (Optional)"
        S[puf_render] --> T[Client Update Camera]
        T --> U[Draw Drones/Targets]
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style P fill:#ace,stroke:#333,stroke-width:2px
    style Q fill:#ace,stroke:#333,stroke-width:2px
    style R fill:#ace,stroke:#333,stroke-width:2px
    style S fill:#ace,stroke:#333,stroke-width:2px
    style T fill:#ace,stroke:#333,stroke-width:2px
    style U fill:#ace,stroke:#333,stroke-width:2px
```
**Title**: Drone Environment Data Flow
Sources: [ocean/drone/drone.h](), [ocean/drone/dronelib.h](), [ocean/drone/task_hover.h](), [ocean/drone/task_race.h](), [config/drone.ini]()

### Drone Environment Code Entities

```mermaid
classDiagram
    direction LR
    class DroneEnv {
        +Client* client
        +Agent agents[MAX_DRONES]
        +int num_agents
        +Drone* drones
        +void* physics
        +Log log
        +TaskType task
        +void* task_config
        +void* task_state
        +float alpha_vel
        +float dr
        +int integrator
        +puf_reset()
        +puf_step()
        +puf_close()
    }

    class Drone {
        +State state
        +Params params
        +Vec3 prev_pos
        +float prev_action[4]
        +Target* target
        +float episode_return
        +int episode_length
    }

    class Physics {
        // SIMD physics implementation
        +physics_init()
        +physics_step()
        +physics_set_drone()
        +physics_get_state()
        +physics_close()
    }

    class TaskType {
        <<enum>>
        TASK_HOVER
        TASK_RACE
        TASK_SPHERE
        TASK_CUBE
        TASK_FLAG
    }

    class HoverConfig {
        +float target_dist
        +float alpha_hover
        +float alpha_dist
        +float sphere_radius
        +int horizon
    }

    class RaceConfig {
        +int max_rings
        +float ring_reward
        +float alpha_dist
        +int horizon
    }

    class Log {
        +float perf
        +float score
        +float episode_return
        +float episode_length
        +TaskLog task[NUM_TASKS]
        +float n
    }

    class Client {
        +Camera3D camera
        +Model drone_model
        +handle_camera_controls()
        +handle_drone_selection()
    }

    DroneEnv "1" -- "1..MAX_DRONES" Drone : contains
    DroneEnv "1" -- "1" Physics : uses
    DroneEnv "1" -- "1" Log : logs to
    DroneEnv "1" -- "1" TaskType : current task
    DroneEnv "1" -- "0..1" HoverConfig : task config
    DroneEnv "1" -- "0..1" RaceConfig : task config
    DroneEnv "1" -- "0..1" Client : rendering client

    HoverConfig --|> DroneEnv
    RaceConfig --|> DroneEnv
```
**Title**: Drone Environment Code Entities
Sources: [ocean/drone/drone.h](), [ocean/drone/dronelib.h](), [ocean/drone/task_hover.h](), [ocean/drone/task_race.h](), [ocean/drone/render.h]()

## Weakly Electric Fish (WEF)

The `wef` environment [ocean/wef/wef.h]() is a port of the Kempner Institute's biophysics simulation of weakly electric fish. It models the electric fields generated by fish and their interaction with the environment and other agents.

### Implementation Details

The environment simulates fish movement, electric organ discharge (EOD), and electroreception. Key constants are defined in `wef.h` [ocean/wef/wef.h:19-89](), including `SIMULATION_HZ`, `BODY_RADIUS_CM`, `EOD_CHARGE_C`, and various sensor parameters.

#### Fish Agent

Each `FishAgent` struct [ocean/wef/wef.h:118-137]() contains its position, orientation, velocities, EOD properties, and intrinsic/induced electric moments.

#### Electric Field Simulation

The environment calculates electric fields using monopoles (`Mono`) and dipoles (`Dipole`) [ocean/wef/wef.h:201-202](). It considers the fish's own EOD, other fish, and food items. The `conductor_scale` function [ocean/wef/wef.h:191-194]() models the induced dipole moment of conducting objects.

#### Electroreceptors

Fish agents are equipped with three types of electroreceptors: `Mormyromast`, `Ampullary`, and `Knollen` [ocean/wef/wef.h:44-46](). These sensors are defined by their position and normal vector on the fish body (`Sensor` struct) [ocean/wef/wef.h:111-114](). The `encode_log_sensor` function [ocean/wef/wef.h:153-161]() processes raw sensor readings into a log-scaled observation.

#### Observations and Actions

Observations (`OBS_SIZE = 110`) [ocean/wef/wef.h:49-49]() include encoded sensor readings, relative positions of other fish and food, and internal state. Actions (`NUM_ATNS = 4`) [ocean/wef/wef.h:17-17]() control linear and angular velocities, biting, and EOD emission.

#### Reward Structure

The reward system includes `EAT_REWARD`, `PROXIMITY_SHAPING_REWARD`, `BITTEN_REWARD`, `BITE_REWARD`, `COLLISION_REWARD`, and `EFFORT_OVER_REWARD` [ocean/wef/wef.h:57-63]().

#### Configuration

The `config/wef.ini` [config/wef.ini]() file allows configuration of `num_agents`, arena dimensions (`min_arena_width`, `max_arena_width`), `food_distribution`, and `reflection_wall_range` for image charges.

Sources: [ocean/wef/wef.h](), [config/wef.ini]()

## Docking

The `docking` environment [ocean/docking/docking.h]() simulates a 2D spacecraft docking task. The agent controls a ship to dock with a target station, requiring precise control over position, heading, and speed.

### Implementation Details

The `Docking` environment struct [ocean/docking/docking.h:37-69]() holds the state of the ship and the dock, including their positions, headings, and speeds. It also defines physical parameters like `max_speed`, `turn_rate`, `accel`, and `drag`.

#### Actions

Actions (`ACT_SIZES = {5}`) [ocean/docking/docking.h:8-8]() are discrete: `DOCK_NOOP`, `DOCK_TURN_LEFT`, `DOCK_TURN_RIGHT`, `DOCK_THRUST`, and `DOCK_BRAKE` [ocean/docking/docking.h:14-18]().

#### Observations

Observations (`DOCKING_OBS_SIZE = 8`) [ocean/docking/docking.h:13-13]() include relative position to the dock, ship and dock headings (encoded as sine and cosine), ship speed, and distance to the dock [ocean/docking/docking.h:107-123]().

#### Reward and Termination

The agent receives a reward for progress towards the dock and penalties for actions and time. Episodes terminate on successful docking, crashing (hitting boundaries), or timeout [ocean/docking/docking.h:20-22](). The `finish_episode` function [ocean/docking/docking.h:162-169]() handles episode termination and logging.

#### Human Controls

The environment supports human control via keyboard inputs (`docking_human_controls`) [ocean/docking/docking.h:173-187](), allowing for interactive testing and debugging.

Sources: [ocean/docking/docking.h](), [config/docking.ini]()

## Double Pendulum

The `double_pendulum` environment [ocean/double_pendulum/double_pendulum.h]() is a classic control problem where the agent must swing up and balance a double pendulum on a cart.

### Implementation Details

The `DoublePendulum` environment struct [ocean/double_pendulum/double_pendulum.h:35-67]() stores the state of the cart and two pendulum links, including their positions, velocities, and angles. It also defines physical properties like `cart_mass`, `link1_mass`, `link2_mass`, `gravity`, and `force_mag`.

#### Physics Simulation

The environment uses a numerical solver (`solve_3x3`) [ocean/double_pendulum/double_pendulum.h:184-220]() to integrate the equations of motion for the double pendulum system.

#### Observations and Actions

Observations (`DP_OBS_SIZE = 10`) [ocean/double_pendulum/double_pendulum.h:11-11]() include the cart's position and velocity, the angles and angular velocities of both pendulum links (encoded as sine and cosine), tip height, and normalized energy [ocean/double_pendulum/double_pendulum.h:129-143](). Actions (`DP_ACTIONS = 3`) [ocean/double_pendulum/double_pendulum.h:12-12]() are discrete forces applied to the cart (left, right, or no force).

#### Reward and Termination

The reward function encourages the pendulum to be upright and balanced. Episodes terminate if the cart moves too far from the center (`x_threshold`) or after a maximum number of steps (`max_steps`) [config/double_pendulum.ini:18-19](). The `add_log` function [ocean/double_pendulum/double_pendulum.h:146-161]() tracks metrics like peak tip height and upright time.

Sources: [ocean/double_pendulum/double_pendulum.h](), [config/double_pendulum.ini]()

## Terraform

The `terraform` environment [ocean/terraform/terraform.h]() simulates a terrain manipulation task where agents (dozers) reshape a 2D heightmap.

### Implementation Details

The `Terraform` environment struct [ocean/terraform/terraform.h:83-115]() manages the terrain (`map`, `target_map`), multiple dozers (`dozers`), and various simulation parameters. Each `Dozer` struct [ocean/terraform/terraform.h:66-80]() has its position, velocity, heading, bucket state (height, tilt, load), and target quadrant.

#### Terrain Generation

The environment uses Perlin noise (`perlin_noise`) [ocean/terraform/terraform.h:121-159]() to generate initial and target heightmaps, creating complex terrain for the dozers to reshape.

#### Dozer Actions

Actions (`ACT_SIZES = {5, 5, 3}`) [ocean/terraform/terraform.h:49-49]() are multi-discrete, controlling dozer movement (forward, backward, turn), bucket height/tilt, and scoop/dump operations.

#### Reward and Progress

The primary objective is to match the `map` to the `target_map`. Progress is measured by the `delta_progress` [ocean/terraform/terraform.h:194-194()], which quantifies how much the current terrain differs from the target terrain. Rewards are given for reducing this delta. The environment also tracks quadrant-specific progress (`quadrant_progress`) [ocean/terraform/terraform.h:77-77()] for multi-agent coordination.

Sources: [ocean/terraform/terraform.h]()

---

# Page: Board, Puzzle and Strategy Games

# Board, Puzzle and Strategy Games

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/boxoban.ini](config/boxoban.ini)
- [config/drmario.ini](config/drmario.ini)
- [config/g2048.ini](config/g2048.ini)
- [config/go.ini](config/go.ini)
- [config/hex.ini](config/hex.ini)
- [config/laser_puzzle.ini](config/laser_puzzle.ini)
- [config/lightsout.ini](config/lightsout.ini)
- [config/maze.ini](config/maze.ini)
- [config/pacman.ini](config/pacman.ini)
- [config/rware.ini](config/rware.ini)
- [config/terraform.ini](config/terraform.ini)
- [config/tetris.ini](config/tetris.ini)
- [config/tower_climb.ini](config/tower_climb.ini)
- [config/trash_pickup.ini](config/trash_pickup.ini)
- [config/tripletriad.ini](config/tripletriad.ini)
- [ocean/boxoban/boxoban.h](ocean/boxoban/boxoban.h)
- [ocean/drmario/drmario.h](ocean/drmario/drmario.h)
- [ocean/enduro/enduro.h](ocean/enduro/enduro.h)
- [ocean/hex/hex.h](ocean/hex/hex.h)
- [ocean/laser_puzzle/laser_puzzle.h](ocean/laser_puzzle/laser_puzzle.h)
- [ocean/laser_puzzle/level_generation/generate_level.py](ocean/laser_puzzle/level_generation/generate_level.py)
- [ocean/laser_puzzle/level_generation/generate_levels_bin.py](ocean/laser_puzzle/level_generation/generate_levels_bin.py)
- [ocean/laser_puzzle/level_generation/optimal_solver.py](ocean/laser_puzzle/level_generation/optimal_solver.py)
- [ocean/laser_puzzle/level_generation/puzzle_types.h](ocean/laser_puzzle/level_generation/puzzle_types.h)
- [ocean/lightsout/lightsout.h](ocean/lightsout/lightsout.h)
- [ocean/maze/maze.h](ocean/maze/maze.h)
- [ocean/pacman/pacman.h](ocean/pacman/pacman.h)
- [ocean/rware/rware.h](ocean/rware/rware.h)
- [ocean/tetris/tetris.h](ocean/tetris/tetris.h)
- [ocean/trash_pickup/trash_pickup.h](ocean/trash_pickup/trash_pickup.h)
- [ocean/tripletriad/tripletriad.h](ocean/tripletriad/tripletriad.h)
- [resources/boxoban/Crate_Black.jpg](resources/boxoban/Crate_Black.jpg)
- [resources/boxoban/EndPoint_Black.jpg](resources/boxoban/EndPoint_Black.jpg)
- [resources/boxoban/EndPoint_Blue.jpg](resources/boxoban/EndPoint_Blue.jpg)
- [resources/boxoban/GroundGravel_Concrete.jpg](resources/boxoban/GroundGravel_Concrete.jpg)
- [resources/boxoban/Wall_Black.jpg](resources/boxoban/Wall_Black.jpg)
- [resources/laser_puzzle/laser_puzzle_levels.bin](resources/laser_puzzle/laser_puzzle_levels.bin)

</details>



This section details the implementation of various two-player, puzzle, and strategy games within the PufferLib Ocean environment suite. These environments serve as benchmarks for reinforcement learning agents, offering diverse challenges ranging from classic board games to intricate puzzles. The environments discussed include Chess, Go, Hex, Connect4, Backgammon, TripleTriad, G2048, Tetris, Dr. Mario, Boxoban, Laser Puzzle, Lights Out, and Maze. Each environment is implemented in C/C++ and adheres to the `puf_*` environment contract, allowing for seamless integration with the PufferLib training framework.

## Dr. Mario

Dr. Mario is a falling-block puzzle game where the agent controls a capsule to clear viruses on a grid. The environment is defined in `ocean/drmario/drmario.h` and configured via `config/drmario.ini`.

### Data Structures and Constants

The `DrMario` environment uses several key data structures and constants:
*   `obs_t`: Observation type, defined as `float` [ocean/drmario/drmario.h:6]().
*   `ACT_SIZES`: Defines the action space, which is `{7}` for Dr. Mario, representing actions like `ACTION_NO_OP`, `ACTION_LEFT`, `ACTION_RIGHT`, `ACTION_DOWN`, `ACTION_ROTATE_LEFT`, `ACTION_ROTATE_RIGHT`, and `ACTION_DROP` [ocean/drmario/drmario.h:9,43-49]().
*   `N_SCALAR_OBS`, `N_OBS_PLANES`, `OBS_SIZE`: Constants defining the observation space dimensions. The default board is 16x8, with 3 planes and 12 scalar observations [ocean/drmario/drmario.h:11-13]().
*   `Log` struct: Stores performance metrics such as `perf`, `score`, `episode_return`, `episode_length`, `viruses_cleared`, and `n` [ocean/drmario/drmario.h:51-58]().
*   `Client` struct: Contains `total_rows` and `total_columns` for the game board [ocean/drmario/drmario.h:61-64]().
*   `Env` struct (aliased as `DrMario`): The main environment state, including the game `grid`, capsule properties (`cap_color_a`, `cap_orient`, `cap_row_1`, etc.), `tick` count, `score`, `viruses_remaining`, and `rng` for randomness [ocean/drmario/drmario.h:66-121]().

### Core Logic

*   **Initialization (`init`)**: Allocates memory for the game `grid` [ocean/drmario/drmario.h:142-145]().
*   **Observation Computation (`compute_observations`)**: Transforms the internal game state into a `float` observation array. This includes three planes (occupied cells, viruses, colors) and 12 scalar values representing capsule position, colors, remaining viruses, and game progress [ocean/drmario/drmario.h:163-208]().
*   **Virus Placement (`place_viruses`)**: Randomly places viruses on the board at the start of an episode, ensuring they are not placed on occupied cells [ocean/drmario/drmario.h:210-235]().
*   **Capsule Spawning (`spawn_capsule`)**: Generates a new capsule with random colors and orientation at the top of the board [ocean/drmario/drmario.h:237-238]().
*   **Logging (`add_log`)**: Updates the `Log` struct with episode statistics [ocean/drmario/drmario.h:154-161]().
*   **Cleanup (`puf_close`)**: Frees allocated memory for the grid and closes the Raylib window if open [ocean/drmario/drmario.h:147-152]().

### Configuration

The `config/drmario.ini` file specifies environment parameters:
*   `n_rows`, `n_cols`: Board dimensions (default 16x8) [config/drmario.ini:10-11]().
*   `n_init_viruses`: Number of viruses to initially place (default 14) [config/drmario.ini:12]().
*   `total_agents`, `num_buffers`, `num_threads`: Vectorization parameters [config/drmario.ini:5-7]().
*   `hidden_size`, `num_layers`: Policy network architecture [config/drmario.ini:15-16]().
*   Training hyperparameters like `total_timesteps`, `learning_rate`, `gamma`, `ent_coef`, etc. [config/drmario.ini:19-31]().

### Dr. Mario Environment Flow

```mermaid
graph TD
    A[puf_init] --> B{Allocate grid};
    B --> C[puf_reset];
    C --> D{Initialize game state};
    D --> E{Place viruses};
    E --> F{Spawn initial capsule};
    F --> G[compute_observations];
    G --> H[puf_step];
    H --> I{Process agent action};
    I --> J{Update game state};
    J --> K{Check for line clears/virus kills};
    K --> L{Apply rewards};
    L --> M{Check for game over};
    M -- Game Over --> N[add_log];
    M -- Not Game Over --> G;
    N --> C;
    H --> G;
    G --> O[Render (if enabled)];
    O --> H;
    N --> P[puf_close];
    P --> Q{Free grid memory};
```
Title: Dr. Mario Environment Flow
Sources: [ocean/drmario/drmario.h:142-145](), [ocean/drmario/drmario.h:154-161](), [ocean/drmario/drmario.h:163-208](), [ocean/drmario/drmario.h:210-235](), [ocean/drmario/drmario.h:237-238]()

## Hex

The Hex environment implements the classic board game where two players try to connect opposite sides of a hexagonal grid. It is defined in `ocean/hex/hex.h` and configured in `config/hex.ini`.

### Data Structures and Constants

*   `obs_t`: Observation type, defined as `float` [ocean/hex/hex.h:7]().
*   `ACT_SIZES`: Action space is `{TOTAL_CELLS}`, allowing an agent to choose any cell on the board [ocean/hex/hex.h:10]().
*   `OBS_SIZE`: `2 * TOTAL_CELLS`, representing the board state for both players [ocean/hex/hex.h:11]().
*   `BOARD_SIZE`, `TOTAL_CELLS`: Defines the grid dimensions (default 11x11, 121 cells) [ocean/hex/hex.h:15-16]().
*   `PLAYER_COLOR`, `ENV_COLOR`: Designates player 1 and player 2 (environment/opponent) [ocean/hex/hex.h:17-18]().
*   `TOP_NODE`, `BOTTOM_NODE`, `LEFT_NODE`, `RIGHT_NODE`, `TOTAL_NODES`: Virtual nodes used for the Union-Find algorithm to detect connections to board edges [ocean/hex/hex.h:21-25]().
*   `dr`, `dc`: Arrays for iterating over hexagonal neighbors [ocean/hex/hex.h:27-28]().
*   `Log` struct: Stores `perf`, `score`, `episode_return`, `episode_length`, and `n` [ocean/hex/hex.h:30-35]().
*   `Env` struct (aliased as `Hex`): Contains the `board` state, `current_player`, `tick`, `random_opponent` flag, and arrays for the Union-Find data structure (`parent`, `size`) [ocean/hex/hex.h:37-56]().

### Core Logic

*   **Union-Find (Disjoint Set) Algorithm**:
    *   `uf_init`: Initializes `parent` and `size` arrays for Union-Find [ocean/hex/hex.h:70-74]().
    *   `uf_find`: Finds the root of a set, with path compression [ocean/hex/hex.h:77-90]().
    *   `uf_union`: Merges two sets, using union by size heuristic [ocean/hex/hex.h:92-105]().
    This algorithm is crucial for efficiently checking if a player has connected their respective board edges.
*   **Reset (`puf_reset`)**: Clears the board, resets the current player, tick count, and re-initializes the Union-Find structure [ocean/hex/hex.h:108-123]().
*   **Invalid Move Check (`invalid_move`)**: Determines if a chosen action is valid (within bounds and on an empty cell) [ocean/hex/hex.h:125-133]().
*   **Compute Legal Move (`compute_legal_move`)**: For a random opponent, finds a valid empty cell [ocean/hex/hex.h:135-143]().
*   **Compute Environment Move (`compute_env_move`)**: Implements a simple heuristic for the environment's move, prioritizing cells adjacent to the player's last move, then falling back to a random legal move [ocean/hex/hex.h:145-180]().
*   **Place Stone and Check Win (`place_stone_and_check_win`)**: Places a stone, updates observations, connects the new stone to adjacent stones of the same color using `uf_union`, and checks if the current player has won by connecting their virtual edge nodes [ocean/hex/hex.h:183-224]().
*   **Human Controls (`hex_human_controls`)**: Allows human interaction for debugging or playing by clicking cells while holding Left Shift [ocean/hex/hex.h:227-242]().

### Configuration

The `config/hex.ini` file defines:
*   `random_opponent`: Whether the opponent makes random moves (default 0, meaning a heuristic opponent) [config/hex.ini:10]().
*   `total_agents`, `num_buffers`, `num_threads`: Vectorization parameters [config/hex.ini:5-7]().
*   `hidden_size`, `num_layers`: Policy network architecture [config/hex.ini:13-14]().
*   Training hyperparameters and sweep configurations for `total_timesteps` [config/hex.ini:17-37]().

### Hex Environment Flow

```mermaid
graph TD
    A[puf_init] --> B[puf_reset];
    B --> C{Initialize board to empty};
    C --> D{Initialize Union-Find structure};
    D --> E[Agent 0 (Player) takes action];
    E --> F{Check if action is valid};
    F -- Invalid --> G{Reward -1, Terminal};
    F -- Valid --> H{Place stone for Player};
    H --> I{Update observations};
    I --> J{Connect stone to neighbors and virtual nodes via Union-Find};
    J --> K{Check for Player win};
    K -- Player Wins --> L{Reward +1, Terminal};
    K -- No Win --> M{Environment (Opponent) takes action};
    M --> N{Compute opponent move (random or heuristic)};
    N --> O{Place stone for Opponent};
    O --> P{Update observations};
    P --> Q{Connect stone to neighbors and virtual nodes via Union-Find};
    Q --> R{Check for Opponent win};
    R -- Opponent Wins --> S{Reward -1, Terminal};
    R -- No Win --> E;
    G --> T[add_log];
    L --> T;
    S --> T;
    T --> B;
```
Title: Hex Environment Flow
Sources: [ocean/hex/hex.h:70-74](), [ocean/hex/hex.h:77-90](), [ocean/hex/hex.h:92-105](), [ocean/hex/hex.h:108-123](), [ocean/hex/hex.h:125-133](), [ocean/hex/hex.h:135-143](), [ocean/hex/hex.h:145-180](), [ocean/hex/hex.h:183-224]()

## Go

The Go environment simulates the ancient strategy board game. Its configuration is found in `config/go.ini`.

### Configuration

The `config/go.ini` file provides detailed configuration for the Go environment:
*   `grid_size`: Board size (default 9) [config/go.ini:12]().
*   `komi`: Compensation points for the second player [config/go.ini:16]().
*   Reward shaping parameters: `reward_move_pass`, `reward_move_valid`, `reward_move_invalid`, `reward_opponent_capture`, `reward_player_capture` [config/go.ini:17-21](). These allow fine-tuning the reward signal for different game events.
*   `selfplay`: Flag to enable self-play (default 0) [config/go.ini:22]().
*   `total_agents`, `num_buffers`, `num_threads`: Vectorization parameters [config/go.ini:5-7]().
*   `hidden_size`, `num_layers`: Policy network architecture [config/go.ini:25-26]().
*   Training hyperparameters and sweep configurations for `total_timesteps` and various reward parameters [config/go.ini:29-76]().

Sources: [config/go.ini:12](), [config/go.ini:16](), [config/go.ini:17-21](), [config/go.ini:22](), [config/go.ini:5-7](), [config/go.ini:25-26](), [config/go.ini:29-76]()

## Maze

The Maze environment challenges an agent to navigate a grid-based maze to reach a goal. It is defined in `ocean/maze/maze.h` and configured in `config/maze.ini`.

### Data Structures and Constants

*   `obs_t`: Observation type, defined as `unsigned char` [ocean/maze/maze.h:8]().
*   `ACT_SIZES`: Action space is `{5}`, including `ATN_PASS`, `ATN_EAST`, `ATN_NORTH`, `ATN_WEST`, `ATN_SOUTH` [ocean/maze/maze.h:11,18-22]().
*   `VISION`, `WINDOW`: Defines the agent's local observation window (default 5, resulting in a 11x11 window) [ocean/maze/maze.h:28-29]().
*   `MAX_SIZE`: Maximum maze dimension (default 47) [ocean/maze/maze.h:30]().
*   `OBS_SIZE`: Size of the observation array (default 121 for an 11x11 window) [ocean/maze/maze.h:31]().
*   `Log` struct: Stores `perf`, `score`, `episode_return`, `episode_length`, and `n` [ocean/maze/maze.h:34-41]().
*   `Renderer` struct: Used for rendering the maze, including `cell_size`, `width`, `height`, and a `puffer` texture [ocean/maze/maze.h:43-49]().
*   `State` struct: Represents the current maze state, including `width`, `height`, agent's `x`, `y`, `spawn_x`, `spawn_y`, `direction`, and the `maze` grid itself [ocean/maze/maze.h:51-60]().
*   `Env` struct (aliased as `Grid`): The main environment state, containing `renderer`, an array of `levels`, the current `state`, `num_levels`, `tick`, and `rng` [ocean/maze/maze.h:62-75]().

### Core Logic

*   **In Bounds Check (`in_bounds`)**: Checks if a given coordinate is within the maze boundaries [ocean/maze/maze.h:77-79]().
*   **Maze Offset (`maze_offset`)**: Calculates the 1D array index from 2D coordinates [ocean/maze/maze.h:81-82]().
*   **Observation Computation (`compute_observations`)**: Extracts a local window around the agent's position from the maze grid and populates the observation array [ocean/maze/maze.h:93-131]().
*   **Reset (`puf_reset`)**: Selects a random maze from `env->levels`, resets the agent's position to the spawn point, and computes initial observations [ocean/maze/maze.h:133-138]().
*   **Move To (`move_to`)**: Attempts to move the agent to a new `(y, x)` position. Checks for walls and goal cells. If the goal is reached, sets reward to 1.0 and marks the episode as terminal [ocean/maze/maze.h:140-162]().
*   **Step (`puf_step`)**: Processes the agent's action, updates the agent's position, and computes new observations. If the episode length exceeds a maximum, it is terminated [ocean/maze/maze.h:185-229]().
*   **Human Controls (`maze_human_controls`)**: Allows human control using WASD or arrow keys while holding Left Shift [ocean/maze/maze.h:165-183]().
*   **Renderer Initialization (`init_renderer`)**: Sets up the Raylib window and loads assets for rendering [ocean/maze/maze.h:231-244]().
*   **Cleanup (`puf_close`)**: Frees renderer resources and maze levels [ocean/maze/maze.h:250-257]().

### Configuration

The `config/maze.ini` file defines:
*   `num_maps`: Number of maze levels to generate (default 8192) [config/maze.ini:10]().
*   `map_size`: Size of the maze (default -1, meaning variable size) [config/maze.ini:11]().
*   `total_agents`, `num_buffers`, `num_threads`: Vectorization parameters [config/maze.ini:5-7]().
*   `hidden_size`, `num_layers`: Policy network architecture [config/maze.ini:14-15]().
*   Training hyperparameters and sweep configurations for `total_timesteps` [config/maze.ini:18-40]().

Sources: [ocean/maze/maze.h:8](), [ocean/maze/maze.h:11,18-22](), [ocean/maze/maze.h:28-29](), [ocean/maze/maze.h:30](), [ocean/maze/maze.h:31](), [ocean/maze/maze.h:34-41](), [ocean/maze/maze.h:43-49](), [ocean/maze/maze.h:51-60](), [ocean/maze/maze.h:62-75](), [ocean/maze/maze.h:77-79](), [ocean/maze/maze.h:81-82](), [ocean/maze/maze.h:93-131](), [ocean/maze/maze.h:133-138](), [ocean/maze/maze.h:140-162](), [ocean/maze/maze.h:185-229](), [ocean/maze/maze.h:165-183](), [ocean/maze/maze.h:231-244](), [ocean/maze/maze.h:250-257](), [config/maze.ini:10](), [config/maze.ini:11](), [config/maze.ini:5-7](), [config/maze.ini:14-15](), [config/maze.ini:18-40]()

## G2048

The G2048 environment is an implementation of the popular 2048 puzzle game. Its configuration is in `config/g2048.ini`.

### Configuration

The `config/g2048.ini` file specifies:
*   `async`: Enables asynchronous actor/learner operation (default 1) [config/g2048.ini:4]().
*   `scaffolding_ratio`: A parameter likely related to curriculum learning or reward shaping for the game [config/g2048.ini:12]().
*   `total_agents`, `num_buffers`, `num_threads`: Vectorization parameters [config/g2048.ini:7-9]().
*   `hidden_size`, `num_layers`: Policy network architecture [config/g2048.ini:15-16]().
*   Training hyperparameters and sweep configurations for `scaffolding_ratio` [config/g2048.ini:20-45]().

Sources: [config/g2048.ini:4](), [config/g2048.ini:12](), [config/g2048.ini:7-9](), [config/g2048.ini:15-16](), [config/g2048.ini:20-45]()

## Boxoban

Boxoban is a Sokoban-like puzzle game where an agent pushes boxes to target locations. Its configuration is in `config/boxoban.ini`.

### Configuration

The `config/boxoban.ini` file defines:
*   `num_agents`: Number of agents (default 1) [config/boxoban.ini:10]().
*   `difficulty`: Level difficulty (default 2) [config/boxoban.ini:11]().
*   `int_r_coeff`, `target_loss_pen_coeff`: Reward shaping coefficients [config/boxoban.ini:12-13]().
*   `max_steps`: Maximum steps per episode [config/boxoban.ini:14]().
*   `total_agents`, `num_buffers`, `num_threads`: Vectorization parameters [config/boxoban.ini:5-7]().
*   `hidden_size`, `num_layers`: Policy network architecture [config/boxoban.ini:17-18]().
*   Training hyperparameters [config/boxoban.ini:21-34]().

Sources: [config/boxoban.ini:10](), [config/boxoban.ini:11](), [config/boxoban.ini:12-13](), [config/boxoban.ini:14](), [config/boxoban.ini:5-7](), [config/boxoban.ini:17-18](), [config/boxoban.ini:21-34]()

## Other Board, Puzzle, and Strategy Games

PufferLib includes several other environments in this category, each with its own configuration file and C header defining its logic.

*   **Chess, Connect4, Backgammon, TripleTriad**: These are classic board games. `config/tripletriad.ini` is an example of their configuration.
*   **Tetris**: The classic falling-block game. `config/tetris.ini` provides its configuration.
*   **Laser Puzzle**: A puzzle game involving lasers and mirrors. `config/laser_puzzle.ini` configures it, and level generation scripts are available in `ocean/laser_puzzle/level_generation/`.
*   **Lights Out**: A logic puzzle game. `config/lightsout.ini` defines its parameters.

These environments generally follow the same `puf_*` API structure as Dr. Mario, Hex, and Maze, with their specific game logic implemented within their respective C header files.

### Environment Configuration Overview

| Environment | Configuration File | Key Parameters (Examples) |
| :---------- | :----------------- | :------------------------ |
| Chess       | `config/chess.ini` | Board size, reward structure |
| Go          | `config/go.ini`    | `grid_size`, `komi`, reward shaping [config/go.ini:12,16-21]() |
| Hex         | `config/hex.ini`   | `BOARD_SIZE`, `random_opponent` [ocean/hex/hex.h:15](), [config/hex.ini:10]() |
| Connect4    | `config/connect4.ini` | Board dimensions, win conditions |
| Backgammon  | `config/backgammon.ini` | Dice rolls, move rules |
| TripleTriad | `config/tripletriad.ini` | Card rules, win conditions |
| G2048       | `config/g2048.ini` | `scaffolding_ratio` [config/g2048.ini:12]() |
| Tetris      | `config/tetris.ini` | Board dimensions, piece types |
| Dr. Mario   | `config/drmario.ini` | `n_rows`, `n_cols`, `n_init_viruses` [config/drmario.ini:10-12]() |
| Boxoban     | `config/boxoban.ini` | `difficulty`, `max_steps` [config/boxoban.ini:11,14]() |
| Laser Puzzle| `config/laser_puzzle.ini` | Level generation parameters |
| Lights Out  | `config/lightsout.ini` | Grid size, puzzle complexity |
| Maze        | `config/maze.ini`  | `num_maps`, `map_size` [config/maze.ini:10-11]() |

Sources: [config/go.ini:12,16-21](), [ocean/hex/hex.h:15](), [config/hex.ini:10](), [config/g2048.ini:12](), [config/drmario.ini:10-12](), [config/boxoban.ini:11,14](), [config/maze.ini:10-11]()

### Code Entity Relationship

```mermaid
erDiagram
    PufferLib_Framework ||--o{ PufferEnv_API : "uses"
    PufferEnv_API ||--o{ Env_Struct : "defines contract for"
    Env_Struct {
        Log log
        Agent agents[1]
        int tag
        int boundary_reached
        int num_agents
        int tick
        unsigned_int rng
    }

    Env_Struct }|--|| DrMario_Env : "is implemented by"
    DrMario_Env {
        int n_rows
        int n_cols
        int grid[]
        int cap_color_a
        int cap_row_1
        int viruses_remaining
    }
    DrMario_Env ||--o{ drm_cells : "uses"
    DrMario_Env ||--o{ drm_solid : "uses"
    DrMario_Env ||--o{ drm_in_board : "uses"
    DrMario_Env ||--o{ init : "initializes"
    DrMario_Env ||--o{ puf_close : "cleans up"
    DrMario_Env ||--o{ add_log : "logs metrics"
    DrMario_Env ||--o{ compute_observations : "generates obs"
    DrMario_Env ||--o{ place_viruses : "sets up level"
    DrMario_Env ||--o{ spawn_capsule : "spawns capsule"

    Env_Struct }|--|| Hex_Env : "is implemented by"
    Hex_Env {
        int8_t board[]
        int current_player
        int parent[]
        int size[]
    }
    Hex_Env ||--o{ uf_init : "initializes UF"
    Hex_Env ||--o{ uf_find : "finds root"
    Hex_Env ||--o{ uf_union : "unites sets"
    Hex_Env ||--o{ puf_reset : "resets board"
    Hex_Env ||--o{ invalid_move : "checks move"
    Hex_Env ||--o{ compute_legal_move : "finds legal move"
    Hex_Env ||--o{ compute_env_move : "opponent move"
    Hex_Env ||--o{ place_stone_and_check_win : "places stone & checks win"

    Env_Struct }|--|| Maze_Env : "is implemented by"
    Maze_Env {
        State state
        State levels[]
        int num_levels
        Renderer renderer
    }
    Maze_Env ||--o{ in_bounds : "checks bounds"
    Maze_Env ||--o{ maze_offset : "calculates index"
    Maze_Env ||--o{ compute_observations : "generates obs"
    Maze_Env ||--o{ puf_reset : "resets maze"
    Maze_Env ||--o{ move_to : "moves agent"
    Maze_Env ||--o{ puf_step : "steps env"
    Maze_Env ||--o{ init_renderer : "initializes renderer"
    Maze_Env ||--o{ puf_close : "cleans up"

    Config_Files ||--o{ DrMario_Config : "configures"
    DrMario_Config {
        env_name = drmario
        n_rows
        n_cols
        n_init_viruses
    }

    Config_Files ||--o{ Hex_Config : "configures"
    Hex_Config {
        env_name = hex
        random_opponent
    }

    Config_Files ||--o{ Go_Config : "configures"
    Go_Config {
        env_name = go
        grid_size
        komi
        reward_move_pass
    }

    Config_Files ||--o{ Maze_Config : "configures"
    Maze_Config {
        env_name = maze
        num_maps
        map_size
    }

    Config_Files ||--o{ G2048_Config : "configures"
    G2048_Config {
        env_name = g2048
        async
        scaffolding_ratio
    }

    Config_Files ||--o{ Boxoban_Config : "configures"
    Boxoban_Config {
        env_name = boxoban
        difficulty
        max_steps
    }
```
Title: Board, Puzzle, and Strategy Games Code Entity Relationship
Sources: [ocean/drmario/drmario.h:66-121](), [ocean/drmario/drmario.h:123-125](), [ocean/drmario/drmario.h:128-136](), [ocean/drmario/drmario.h:138-140](), [ocean/drmario/drmario.h:142-145](), [ocean/drmario/drmario.h:147-152](), [ocean/drmario/drmario.h:154-161](), [ocean/drmario/drmario.h:163-208](), [ocean/drmario/drmario.h:210-235](), [ocean/drmario/drmario.h:237-238](), [ocean/hex/hex.h:37-56](), [ocean/hex/hex.h:70-74](), [ocean/hex/hex.h:77-90](), [ocean/hex/hex.h:92-105](), [ocean/hex/hex.h:108-123](), [ocean/hex/hex.h:125-133](), [ocean/hex/hex.h:135-143](), [ocean/hex/hex.h:145-180](), [ocean/hex/hex.h:183-224](), [ocean/maze/maze.h:62-75](), [ocean/maze/maze.h:77-79](), [ocean/maze/maze.h:81-82](), [ocean/maze/maze.h:93-131](), [ocean/maze/maze.h:133-138](), [ocean/maze/maze.h:140-162](), [ocean/maze/maze.h:185-229](), [ocean/maze/maze.h:231-244](), [ocean/maze/maze.h:250-257](), [config/drmario.ini:10-12](), [config/hex.ini:10](), [config/go.ini:12,16-21](), [config/maze.ini:10-11](), [config/g2048.ini:4,12](), [config/boxoban.ini:11,14]()

---

# Page: Arcade and Classic Games

# Arcade and Classic Games

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/admiral.ini](config/admiral.ini)
- [config/breakout.ini](config/breakout.ini)
- [config/cartpole.ini](config/cartpole.ini)
- [config/connect4.ini](config/connect4.ini)
- [config/dino.ini](config/dino.ini)
- [config/enduro.ini](config/enduro.ini)
- [config/freeway.ini](config/freeway.ini)
- [config/slimevolley.ini](config/slimevolley.ini)
- [config/snake.ini](config/snake.ini)
- [config/whackamole.ini](config/whackamole.ini)
- [ocean/admiral/admiral.cu](ocean/admiral/admiral.cu)
- [ocean/admiral/admiral.h](ocean/admiral/admiral.h)
- [ocean/ants/ants.h](ocean/ants/ants.h)
- [ocean/asteroids/asteroids.cu](ocean/asteroids/asteroids.cu)
- [ocean/asteroids/asteroids.h](ocean/asteroids/asteroids.h)
- [ocean/backgammon/backgammon.h](ocean/backgammon/backgammon.h)
- [ocean/bat/bat.h](ocean/bat/bat.h)
- [ocean/blastar/blastar.h](ocean/blastar/blastar.h)
- [ocean/boids/boids.h](ocean/boids/boids.h)
- [ocean/boss_fight/boss_fight.h](ocean/boss_fight/boss_fight.h)
- [ocean/breakout/breakout.cu](ocean/breakout/breakout.cu)
- [ocean/breakout/breakout.h](ocean/breakout/breakout.h)
- [ocean/cartpole/cartpole.h](ocean/cartpole/cartpole.h)
- [ocean/connect4/connect4.h](ocean/connect4/connect4.h)
- [ocean/dino/dino.h](ocean/dino/dino.h)
- [ocean/g2048/g2048.h](ocean/g2048/g2048.h)
- [ocean/robot_arm/robot_arm.cu](ocean/robot_arm/robot_arm.cu)
- [ocean/shared_pool/shared_pool.h](ocean/shared_pool/shared_pool.h)
- [ocean/slimevolley/slimevolley.h](ocean/slimevolley/slimevolley.h)
- [ocean/snake/snake.h](ocean/snake/snake.h)
- [ocean/whackamole/pufferfish.png](ocean/whackamole/pufferfish.png)
- [ocean/whackamole/whackamole.h](ocean/whackamole/whackamole.h)
- [ocean/whisker_racer/whisker_racer.h](ocean/whisker_racer/whisker_racer.h)
- [resources/constellation/experiments.ini](resources/constellation/experiments.ini)
- [resources/dino/bird.png](resources/dino/bird.png)
- [resources/dino/cactus.png](resources/dino/cactus.png)
- [resources/dino/dino.png](resources/dino/dino.png)
- [resources/dino/dino_down.png](resources/dino/dino_down.png)
- [src/constellation.c](src/constellation.c)

</details>



This page details the implementation of small, fast arcade and classic game environments within the PufferLib Ocean suite. These environments are primarily used as benchmarks due to their rapid simulation speeds and diverse challenges. They are implemented in C or CUDA, adhering to the `puf_*` environment contract for high-performance reinforcement learning.

## Overview of Arcade and Classic Games

The environments covered here include a variety of single-player and two-player games, each designed for speed and efficiency.

| Environment | Primary Features | Backend | Key Files |
| :--- | :--- | :--- | :--- |
| **Breakout** | Classic arcade game, paddle and ball physics, brick destruction | C/CUDA | [ocean/breakout/breakout.h:1-16](), [ocean/breakout/breakout.cu:1-18]() |
| **Pong** | Two-player paddle and ball game, simple physics | C | `ocean/pong/pong.h` |
| **Snake** | Classic snake game, food collection, self-collision | C | [ocean/snake/snake.h]() |
| **Freeway** | Atari 2600-inspired, chicken crossing a multi-lane highway | C | `ocean/freeway/freeway.h` |
| **Enduro** | Atari 2600-inspired, racing game with passing cars | C | `ocean/enduro/enduro.h` |
| **Dino** | Chrome's T-Rex game, obstacle avoidance | C | [ocean/dino/dino.h]() |
| **Pacman** | Classic maze game, pellet collection, ghost avoidance | C | `ocean/pacman/pacman.h` |
| **Asteroids** | Classic arcade shooter, asteroid destruction, spaceship control | C/CUDA | [ocean/asteroids/asteroids.h](), [ocean/asteroids/asteroids.cu]() |
| **Blastar** | Simple space shooter, target destruction | C | [ocean/blastar/blastar.h]() |
| **Whackamole** | Reaction-based game, hitting moles as they appear | C | [ocean/whackamole/whackamole.h]() |
| **SlimeVolley** | Two-player volleyball, physics-based, self-play enabled | C | [ocean/slimevolley/slimevolley.h:1-13]() |
| **Squared** | Simple 2D platformer, movement and jumping | C | `ocean/squared/squared.h` |
| **Minimal** | Basic environment for testing and demonstration | C | `ocean/minimal/minimal.h` |

Sources: [ocean/breakout/breakout.h:1-16](), [ocean/breakout/breakout.cu:1-18](), [ocean/snake/snake.h](), [ocean/dino/dino.h](), [ocean/asteroids/asteroids.h](), [ocean/asteroids/asteroids.cu](), [ocean/blastar/blastar.h](), [ocean/whackamole/whackamole.h](), [ocean/slimevolley/slimevolley.h:1-13]()

---

## Breakout Implementation

The Breakout environment simulates the classic arcade game where a paddle is used to bounce a ball to destroy bricks. It is available in both CPU and CUDA backends.

### Core Game Logic

The game state includes the paddle's position, ball's position and velocity, and the status of each brick.
The `puf_init` function initializes the environment parameters from `kwargs` such as `frameskip`, `width`, `height`, `paddle_width`, `ball_speed`, and `brick_layout` [ocean/breakout/breakout.h:100-118]().
The `init` function allocates memory for brick positions and states, and calculates `half_max_score` and `max_score` based on the brick layout [ocean/breakout/breakout.h:153-163]().

### Collision Detection

Collision detection is a critical part of the game logic. The environment uses `calc_vline_collision` and `calc_hline_collision` functions to detect collisions between the ball and walls, paddle, or bricks [ocean/breakout/breakout.h:196-220](). These functions calculate the time (`t`) and overlap (`overlap`) of potential collisions to determine the new ball trajectory.

### Observation Space

The observation space for Breakout includes:
*   Paddle position (`paddle_x`, `paddle_y`)
*   Ball position (`ball_x`, `ball_y`)
*   Ball velocity (`ball_vx`, `ball_vy`)
*   Game statistics (`balls_fired`, `score`, `num_balls`)
*   Paddle width (`paddle_width`)
*   A binary mask indicating the status of each brick (`brick_states`) [ocean/breakout/breakout.h:181-193]().

For the CUDA backend, observations are stored as `__nv_bfloat16` (`obs_t`) and written using `gpu_breakout_store_obs` [ocean/breakout/breakout.cu:165-167](). A coalesced observation write (`gpu_breakout_compute_observations_coop`) is used for efficiency in the CUDA step [ocean/breakout/breakout.cu:191-204]().

### Reward Structure

The reward is primarily based on the score obtained by destroying bricks. `add_log` updates `episode_length`, `episode_return`, `score`, and `perf` metrics [ocean/breakout/breakout.h:171-177]().

"Breakout Environment Data Flow"
```mermaid
graph TD
    A[puf_init(Env*, Dict* kwargs)] --> B{Initialize Game State};
    B --> C[Allocate Brick Memory];
    B --> D[Calculate Max Score];
    C --> E[paddle_x, paddle_y, ball_x, ball_y, ball_vx, ball_vy];
    E --> F[brick_states];
    F --> G[compute_observations(Env*)];
    G --> H[obs_t* obs];
    H --> I[puf_step(Env*, float* actions)];
    I --> J{Update Ball/Paddle Physics};
    J --> K{Collision Detection};
    K --> L[Update Brick States];
    L --> M[Update Score];
    M --> N[add_log(Env*)];
    N --> O[Log* log];
    O --> P[puf_log(Log*, Dict* out)];
```
Sources: [ocean/breakout/breakout.h:100-118](), [ocean/breakout/breakout.h:153-163](), [ocean/breakout/breakout.h:196-220](), [ocean/breakout/breakout.h:181-193](), [ocean/breakout/breakout.cu:165-167](), [ocean/breakout/breakout.cu:191-204](), [ocean/breakout/breakout.h:171-177]()

---

## SlimeVolley Implementation

SlimeVolley is a two-player physics-based volleyball game. It is designed to support self-play and competitive multi-agent scenarios.

### Game Mechanics

The game involves two "slimes" (agents) bouncing a ball over a net. Key physics parameters include `PLAYER_SPEED_X`, `PLAYER_SPEED_Y`, `MAX_BALL_SPEED`, `TIMESTEP`, `FRICTION`, and `GRAVITY` [ocean/slimevolley/slimevolley.h:26-33]().
The `ball_move` function updates the ball's position and velocity, while `ball_check_edges` handles collisions with the arena boundaries and determines if a point is scored [ocean/slimevolley/slimevolley.h:78-129](). `ball_bounce` handles collisions between the ball and players, applying elastic collision physics [ocean/slimevolley/slimevolley.h:142-166]().

### Agent Representation

Each player (`Player` struct) has a position, velocity, radius, and a direction (`dir`) indicating their side of the court. They also track their `lives` [ocean/slimevolley/slimevolley.h:178-190]().
The environment supports scripted bot policies, with `BOT_ABRANTI` being an example [ocean/slimevolley/slimevolley.h:19]().

### Observation Space

The observation space (`OBS_SIZE = 12`) includes features related to the ball and player states. The `compute_observations` function populates the `observations` array for each agent [ocean/slimevolley/slimevolley.h:12-13]().

### Self-Play Configuration

SlimeVolley is frequently used with self-play. The `slimevolley.ini` configuration demonstrates this:
*   `total_agents = 2048` [config/slimevolley.ini:6]()
*   `num_policies = 2` [config/slimevolley.ini:9]()
*   `hist_policy_percent = 0.171324745` [config/slimevolley.ini:10]()
*   `selfplay.enabled = 1` [config/slimevolley.ini:17]()
*   `eval_bots = 0` (indicating evaluation against the self-play pool rather than fixed bots) [config/slimevolley.ini:25]()

"SlimeVolley Self-Play Configuration"
```mermaid
graph TD
    A[config/slimevolley.ini] --> B{Self-Play Enabled};
    B -- "selfplay.enabled = 1" --> C[Policy Pool];
    C -- "hist_policy_percent" --> D[Historical Policies];
    C -- "primary policy" --> E[Current Policy];
    E -- "vec.num_policies = 2" --> F[Agent 0];
    D --> G[Agent 1];
    F --> H[SlimeVolley Env];
    G --> H;
    H --> I[Training Loop];
    I --> C;
```
Sources: [ocean/slimevolley/slimevolley.h:26-33](), [ocean/slimevolley/slimevolley.h:78-129](), [ocean/slimevolley/slimevolley.h:142-166](), [ocean/slimevolley/slimevolley.h:178-190](), [ocean/slimevolley/slimevolley.h:19](), [ocean/slimevolley/slimevolley.h:12-13](), [config/slimevolley.ini:6](), [config/slimevolley.ini:9](), [config/slimevolley.ini:10](), [config/slimevolley.ini:17](), [config/slimevolley.ini:25]()

---

## Admiral Implementation

Admiral is a naval combat simulation environment, featuring multi-agent interactions and a curriculum learning system. While not strictly an "arcade" game, its fast simulation and competitive nature make it suitable for benchmarking.

### Curriculum Learning

Admiral employs a detailed curriculum to progressively increase task difficulty. The `CURRICULUM` array defines various levels, each with specific parameters like `separation`, `bearing`, `enemy_heading`, `wind_speed`, `damage`, and `ticks` [ocean/admiral/admiral.h:102-140]().
The `gpu_curriculum_level_for_env` function determines the appropriate curriculum level for a given environment instance based on its `env_id` and the current global `current_level` [ocean/admiral/admiral.cu:101-107](). This allows for dynamic adjustment of difficulty during training.

### Ship Dynamics and Actions

Ships have attributes like health, position, velocity, and heading. Actions include rudder control, sail angle adjustment, and firing cannons [ocean/admiral/admiral.h:96-100]().
The `gpu_spawn` function initializes ship positions, headings, and environmental factors like wind based on the current curriculum level [ocean/admiral/admiral.cu:166-197]().

### Multi-Agent and Self-Play

Admiral is a multi-agent environment with `N_TEAMS = 2` and `SHIPS_PER_TEAM = 5`, resulting in `NUM_SHIPS = 10` [ocean/admiral/admiral.h:41, 55, 56]().
The configuration `admiral.ini` enables self-play with a policy pool and historical policies [config/admiral.ini:16-22]().

"Admiral Curriculum and Environment Setup"
```mermaid
graph TD
    A[Global Curriculum Level] --> B{gpu_curriculum_level_for_env};
    B --> C[CurriculumConfig for Env];
    C --> D[gpu_spawn(Env*)];
    D --> E[Initialize Ship Positions];
    D --> F[Set Wind Conditions];
    D --> G[Set Damage Multiplier];
    E --> H[Ship 1...N];
    F --> H;
    G --> H;
    H --> I[Env State];
    I --> J[puf_step];
```
Sources: [ocean/admiral/admiral.h:102-140](), [ocean/admiral/admiral.cu:101-107](), [ocean/admiral/admiral.h:96-100](), [ocean/admiral/admiral.cu:166-197](), [ocean/admiral/admiral.h:41, 55, 56](), [config/admiral.ini:16-22]()

---

## Other Arcade and Classic Environments

Many other environments follow similar patterns of C/CUDA implementation for performance.

### Dino

The Dino environment, a port of the Chrome T-Rex game, involves a single agent avoiding obstacles (cacti and birds) in a side-scrolling fashion. Its simplicity makes it a good benchmark for basic control tasks.
The `dino.ini` configuration specifies parameters like `frameskip`, `player_speed`, `obstacle_speed`, and `spawn_interval` [config/dino.ini]().

Sources: [config/dino.ini]()

### Freeway

Freeway simulates the Atari 2600 game where a chicken must cross a multi-lane highway. The `freeway.ini` configures `frameskip`, `player_width`, `car_width`, `lane_size`, and `difficulty` [config/freeway.ini:10-22](). It also supports `env_randomization` and `use_dense_rewards` [config/freeway.ini:21-22]().

Sources: [config/freeway.ini:10-22]()

### Whackamole

Whackamole is a reaction-based game. The `whackamole.ini` configures `num_moles`, `mole_speed`, and `spawn_rate` [config/whackamole.ini](). The environment uses `pufferfish.png` as an asset [ocean/whackamole/pufferfish.png]().

Sources: [config/whackamole.ini](), [ocean/whackamole/pufferfish.png]()

### Asteroids

The Asteroids environment is a classic space shooter. It has both CPU and CUDA implementations [ocean/asteroids/asteroids.h](), [ocean/asteroids/asteroids.cu](). The CUDA version uses `__nv_bfloat16` for observations and leverages GPU parallelism for physics updates.

Sources: [ocean/asteroids/asteroids.h](), [ocean/asteroids/asteroids.cu]()

---

# Page: Multi-Agent and Simulation Environments

# Multi-Agent and Simulation Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/admiral.ini](config/admiral.ini)
- [config/asteroids.ini](config/asteroids.ini)
- [config/battle.ini](config/battle.ini)
- [config/blastar.ini](config/blastar.ini)
- [config/boids.ini](config/boids.ini)
- [config/breakout.ini](config/breakout.ini)
- [config/impulse_wars.ini](config/impulse_wars.ini)
- [config/matsci.ini](config/matsci.ini)
- [config/memory.ini](config/memory.ini)
- [config/moba.ini](config/moba.ini)
- [config/tower_defence.ini](config/tower_defence.ini)
- [config/whisker_racer.ini](config/whisker_racer.ini)
- [ocean/admiral/admiral.cu](ocean/admiral/admiral.cu)
- [ocean/admiral/admiral.h](ocean/admiral/admiral.h)
- [ocean/breakout/breakout.cu](ocean/breakout/breakout.cu)
- [ocean/breakout/breakout.h](ocean/breakout/breakout.h)
- [ocean/drive/dataset.py](ocean/drive/dataset.py)
- [ocean/drive/drive.h](ocean/drive/drive.h)
- [ocean/g2048/g2048.h](ocean/g2048/g2048.h)
- [ocean/go/go.h](ocean/go/go.h)
- [ocean/impulse_wars/impulse_wars.h](ocean/impulse_wars/impulse_wars.h)
- [ocean/impulse_wars/render.h](ocean/impulse_wars/render.h)
- [ocean/impulse_wars/types.h](ocean/impulse_wars/types.h)
- [ocean/matsci/matsci.h](ocean/matsci/matsci.h)
- [ocean/minimal/minimal.cu](ocean/minimal/minimal.cu)
- [ocean/nmmo3/nmmo3.cu](ocean/nmmo3/nmmo3.cu)
- [ocean/nmmo3/nmmo3.h](ocean/nmmo3/nmmo3.h)
- [ocean/nmmo3/nmmo3_net.h](ocean/nmmo3/nmmo3_net.h)
- [ocean/osrs/osrs_entity_encoder.cu](ocean/osrs/osrs_entity_encoder.cu)
- [ocean/robocode/agent_common.h](ocean/robocode/agent_common.h)
- [ocean/robocode/agent_drussgt.h](ocean/robocode/agent_drussgt.h)
- [ocean/robocode/agent_hawk_on_fire.h](ocean/robocode/agent_hawk_on_fire.h)
- [ocean/robocode/agent_raiko.h](ocean/robocode/agent_raiko.h)
- [ocean/robocode/bot_tournament.c](ocean/robocode/bot_tournament.c)
- [ocean/robocode/bots.h](ocean/robocode/bots.h)
- [ocean/robocode/robocode.h](ocean/robocode/robocode.h)
- [ocean/robot_arm/robot_arm.cu](ocean/robot_arm/robot_arm.cu)
- [ocean/tactical/tactical.h](ocean/tactical/tactical.h)
- [ocean/target/target.h](ocean/target/target.h)
- [resources/drive/map_010.bin](resources/drive/map_010.bin)

</details>



This page details PufferLib's support for large-scale multi-agent worlds and competitive simulations. These environments often feature complex interactions, emergent behaviors, and require specialized training paradigms like self-play and curriculum learning. The environments discussed here include naval combat simulations (`admiral`), competitive robot battles (`robocode`), multiplayer online battle arenas (`moba`), massively multiplayer online role-playing games (`nmmo3`), autonomous driving simulations (`drive`), and various other multi-agent scenarios like `impulse_wars`, `rware`, `trash_pickup`, `boids`, `overcooked`, and `tower_defence`.

## Admiral Naval Combat

The `admiral` environment simulates naval combat between two teams of ships. It is designed to facilitate curriculum learning, where agents progressively learn more complex combat strategies.

### Implementation Details

The `admiral` environment is implemented in `ocean/admiral/admiral.h` and `ocean/admiral/admiral.cu`. It supports both CPU and CUDA backends, with the CUDA implementation (`admiral.cu`) being optimized for vectorized execution on GPUs.

The environment defines several constants for game mechanics, such as `DT` (seconds per tick), `CANNON_MAX_DAMAGE`, `CANNON_RANGE`, `K_SAIL`, `MASS`, `MAX_HEALTH`, `MAX_RUDDER`, `SAIL_RATE`, `MAX_TURN_RATE`, `MAX_SAIL_ANGLE`, `MS` (max speed), `STATIONARY_SPEED_THRESHOLD`, `N_TEAMS`, `SHIPS_PER_TEAM`, and `NUM_SHIPS` [ocean/admiral/admiral.h:26-57]().

Observations (`OBS_SIZE`) are composed of global features, ship-specific features, relative position features, and sail features [ocean/admiral/admiral.h:61-65](). Actions (`ACT_SIZES`) are defined per ship and include rudder control, sail angle adjustment, and firing commands [ocean/admiral/admiral.h:66-74]().

The environment features a curriculum defined by `CURRICULUM` array of `CurriculumConfig` structs [ocean/admiral/admiral.h:94-140](). Each level specifies parameters like `separation`, `bearing`, `enemy_heading`, `adv_speed`, `wind_heading`, `wind_speed`, `damage`, `enemy_health`, and `ticks`. This allows for progressive training, starting with simpler scenarios and gradually increasing complexity.

The `Env` struct in `admiral.cu` holds the state for a single environment instance, including `log`, `agents`, `ships`, `rng`, `tick`, `max_ticks`, `curr_level`, and various other parameters related to the current curriculum level and game state [ocean/admiral/admiral.cu:51-78]().

### Curriculum Learning in Admiral

The `admiral` environment incorporates a sophisticated curriculum learning system. The `GpuCurriculumConfig` struct [ocean/admiral/admiral.cu:12-28]() and the `CURRICULUM` array [ocean/admiral/admiral.h:102-140]() define the parameters for each curriculum level.

The `gpu_curriculum_level_for_env` function [ocean/admiral/admiral.cu:101-107]() determines the curriculum level for a given environment based on its `env_id` and the current global `current_level`. This allows for different environments in a batch to be at different curriculum stages.

The `gpu_spawn` function [ocean/admiral/admiral.cu:166-197]() initializes the environment state based on the current curriculum level's configuration, setting parameters like `damage_mult`, `max_ticks`, ship positions, headings, and wind conditions.

The `config/admiral.ini` file [config/admiral.ini:24-32]() specifies environment-specific hyperparameters, including `num_agents`, `curriculum_level`, `width`, `height`, and various reward/penalty coefficients.

#### Admiral Curriculum Flow

```mermaid
graph TD
    A[Trainer Starts] --> B{Initialize Env Batch};
    B --> C{Assign Curriculum Level to Each Env};
    C --> D[Env.curr_level set based on global level and env_id];
    D --> E[gpu_spawn: Initialize Env State];
    E --> F{Set damage_mult, max_ticks, ship positions, wind based on CurriculumConfig};
    F --> G[Agent interacts with Env];
    G --> H{Episode Ends};
    H --> I{Update global curriculum level based on performance};
    I --> B;
```
Sources:
- `ocean/admiral/admiral.h`
- `ocean/admiral/admiral.cu`
- `config/admiral.ini`

## Robocode

The `robocode` environment simulates competitive robot battles, inspired by the classic Robocode game. It features a bot ladder for evaluating and training against scripted opponents.

### Implementation Details

The `robocode` environment is defined in `ocean/robocode/robocode.h`. It includes `NUM_ACTIONS`, `NUM_BULLETS`, `EGO_FEATURES`, and `OTHER_FEATURES` [ocean/robocode/robocode.h:12-15](). The action space is multi-discrete, with actions for acceleration, turning, gun turning, radar turning, and firepower [ocean/robocode/robocode.h:17-34]().

The `Env` struct in `robocode.h` contains the game state, including `num_agents`, `num_bots`, `tick`, `max_ticks`, `width`, `height`, `robots`, `bullets`, and logging information [ocean/robocode/robocode.h:108-120](). It also includes fields for self-play and curriculum learning, such as `bot_cl_noise`, `hist_cl_noise`, `tag`, and `boundary_reached` [ocean/robocode/robocode.h:145-159]().

The `PUF_HAS_BOT_POLICY` macro [ocean/robocode/robocode.h:9]() indicates that this environment supports bot policies, which are defined in `ocean/robocode/bots.h`.

### Bot Ladder and Self-Play

The `robocode` environment supports a bot ladder and self-play mechanisms. The `BotMem` struct [ocean/robocode/bots.h:110-177]() stores per-bot memory, including state for various bot policies like `BOT_STATIONARY`, `BOT_MINIMAL`, `BOT_SURFER`, `BOT_WAVE_SURFER`, `BOT_HAWK_ON_FIRE`, `BOT_RAIKO`, and `BOT_DRUSSGT` [ocean/robocode/bots.h:25-33](). These policies are implemented in separate header files like `agent_hawk_on_fire.h`, `agent_raiko.h`, and `agent_drussgt.h`.

The `bot_policy_for` function [ocean/robocode/bots.h:183-186]() determines which bot policy to use for a given bot index, allowing for different policies for the primary agent and opponents in bot-vs-bot scenarios.

The `config/robocode.ini` (not provided, but implied by `robocode.h` and `bots.h`) would configure self-play parameters, including the `bot_policy` and `bot_policy_1` fields in the `Env` struct [ocean/robocode/robocode.h:137-141]().

#### Robocode Bot Interaction

```mermaid
graph TD
    A[Robocode Env] --> B{puf_step};
    B --> C{For each Robot};
    C --> D{If Robot is Learning Agent};
    D --> E[Get Action from Policy];
    D --> F{If Robot is Scripted Bot};
    F --> G[Determine Bot Policy (bot_policy_for)];
    G --> H[Execute Bot Policy Logic (e.g., Wave Surfer, Raiko)];
    H --> I[Generate Bot Action];
    E --> J[Apply Action to Robot];
    I --> J;
    J --> K[Update Robot State];
    K --> L{Check for Collisions/Damage};
    L --> M[Update Rewards/Logs];
    M --> B;
```
Sources:
- `ocean/robocode/robocode.h`
- `ocean/robocode/bots.h`
- `ocean/robocode/agent_hawk_on_fire.h`
- `ocean/robocode/agent_raiko.h`
- `ocean/robocode/agent_drussgt.h`

## Neural MMO 3 (NMMO3)

`nmmo3` is a massively multiplayer online role-playing game environment designed for large-scale multi-agent research. It features complex interactions, resource management, combat, and a persistent world.

### Implementation Details

The `nmmo3` environment is defined in `ocean/nmmo3/nmmo3.h` and has a CUDA-optimized encoder in `ocean/nmmo3/nmmo3.cu`. Observations (`OBS_SIZE`) are represented as unsigned characters and are quite large (1707 features) [ocean/nmmo3/nmmo3.h:22-26](). The action space is discrete with 26 possible actions (`ACT_SIZES`) [ocean/nmmo3/nmmo3.h:25-26]().

The environment includes detailed definitions for actions (`ATN_DOWN` to `ATN_LEFT_SHIFT`) [ocean/nmmo3/nmmo3.h:59-83](), entity types (`ENTITY_NULL`, `ENTITY_PLAYER`, `ENTITY_ENEMY`) [ocean/nmmo3/nmmo3.h:86-88](), elements (`ELEM_NEUTRAL` to `ELEM_AIR`) [ocean/nmmo3/nmmo3.h:91-95](), and various tile types [ocean/nmmo3/nmmo3.h:99-114]().

The `Log` struct [ocean/nmmo3/nmmo3.h:233-255]() tracks various performance metrics, including `perf`, `score`, `episode_return`, `episode_length`, and specific returns related to combat level, profession level, item attack/defense levels, market activity, and death.

The CUDA encoder in `ocean/nmmo3/nmmo3.cu` uses sparse convolutions, embeddings, and concatenation to process the large observation space efficiently. Key kernels include `n3_c1_im2col_obs` for the first convolutional layer [ocean/nmmo3/nmmo3.cu:40-69](), `n3_embedding_kernel` for processing embedded features [ocean/nmmo3/nmmo3.cu:142-169](), and `n3_concat_kernel` to combine different feature streams [ocean/nmmo3/nmmo3.cu:171-194]().

The `config/nmmo3.ini` (not provided, but implied) would configure the environment's parameters, such as map size, number of agents, and reward structure.

#### NMMO3 Observation Processing (CUDA)

```mermaid
graph TD
    A[Raw NMMO3 Observation (obs_t*)] --> B{Map Features (N3_MAP_SIZE)};
    A --> C{Player Features (N3_PLAYER)};
    A --> D{Reward Features (N3_REWARD)};

    B --> B1[n3_c1_im2col_obs: Sparse Conv1 Input];
    B1 --> B2[Conv1 Layer];
    B2 --> B3[Conv2 Layer];
    B3 --> B4[N3_CONV_FLAT];

    C --> C1[n3_embedding_kernel: Embed Player Features];
    C1 --> C2[N3_PLAYER_EMBED];

    B4 --> E[n3_concat_kernel];
    C2 --> E;
    D --> E;
    E --> F[Combined Feature Vector (N3_CONCAT)];
    F --> G[Policy Network Input];
```
Sources:
- `ocean/nmmo3/nmmo3.h`
- `ocean/nmmo3/nmmo3.cu`

## Drive (Waymo)

The `drive` environment simulates autonomous driving scenarios based on the Waymo Open Motion Dataset. It involves multiple agents (vehicles, pedestrians, cyclists) and complex road networks.

### Implementation Details

The `drive` environment is defined in `ocean/drive/drive.h`. It uses `float` for observations (`obs_t`) [ocean/drive/drive.h:10](). Key constants include `TRAJECTORY_LENGTH` (91 for Waymo scenarios), `SIM_DT`, `MAX_AGENTS`, and various feature counts for ego, partner, and road observations [ocean/drive/drive.h:36-65](). The action space is multi-discrete, with bins for acceleration and steering [ocean/drive/drive.h:66-67, 92-102]().

The `Entity` struct [ocean/drive/drive.h:147-181]() represents various objects in the simulation (vehicles, pedestrians, cyclists, road elements) and stores their trajectories, dimensions, goal positions, and collision states.

The `Env` struct [ocean/drive/drive.h:213-252]() manages the overall simulation state, including `agents`, `log`, `num_agents`, `entities`, `num_entities`, `timestep`, `dynamics_model`, and grid-based spatial indexing structures (`grid_cells`, `neighbor_offsets`, `neighbor_cache_entities`).

The `ocean/drive/dataset.py` script [ocean/drive/dataset.py:1-15]() is responsible for converting Waymo Open Motion Dataset JSON maps into a binary format (`.bin`) that can be efficiently loaded by the C environment. This script includes functions like `simplify_polyline` [ocean/drive/dataset.py:41-80]() to reduce the complexity of road geometries and `save_map_binary` [ocean/drive/dataset.py:83-189]() to write the processed map data.

The `config/drive.ini` (not provided, but implied) would configure the environment, including the number of agents, map selection, and reward parameters.

#### Waymo Dataset Processing

```mermaid
graph TD
    A[Waymo Open Motion Dataset (JSON)] --> B{dataset.py: Load JSON};
    B --> C{Extract Objects and Roads};
    C --> D{For each Road: simplify_polyline};
    D --> E{For each Object/Road: Prepare Binary Data};
    E --> F[save_map_binary: Write to .bin file];
    F --> G[PufferLib Drive Env: Load .bin map];
```
Sources:
- `ocean/drive/drive.h`
- `ocean/drive/dataset.py`

## Other Multi-Agent and Simulation Environments

PufferLib includes several other multi-agent and simulation environments, each with unique characteristics:

*   **MOBA**: A Multiplayer Online Battle Arena environment. The `config/moba.ini` file [config/moba.ini:1-38]() defines parameters like `total_agents` (2560), `num_buffers`, `num_threads`, `vision_range`, `agent_speed`, and various reward coefficients (`reward_death`, `reward_xp`, `reward_distance`, `reward_tower`). It also supports `script_opponents` [config/moba.ini:14]().
*   **Impulse Wars**: A real-time strategy game. The environment is defined in `ocean/impulse_wars/impulse_wars.h` and uses `ocean/impulse_wars/types.h` for common data structures and `ocean/impulse_wars/render.h` for rendering. The `config/impulse_wars.ini` (not provided) would configure its specific parameters.
*   **RWARE**: A warehouse management simulation.
*   **Trash Pickup**: A cooperative multi-agent task.
*   **Boids**: A simulation of flocking behavior. The `config/boids.ini` (not provided) would configure its parameters.
*   **Overcooked**: A cooperative cooking game.
*   **Tower Defence**: A strategy game where agents defend against waves of enemies. The `config/tower_defence.ini` (not provided) would configure its parameters.
*   **Tactical**: A tactical combat simulation. Defined in `ocean/tactical/tactical.h`.
*   **Matsci**: A materials science simulation. Defined in `ocean/matsci/matsci.h`.
*   **Go**: A board game, supporting two-player interactions. Defined in `ocean/go/go.h`.
*   **G2048**: The 2048 puzzle game. Defined in `ocean/g2048/g2048.h`.
*   **Robot Arm**: A robotics control environment with CUDA physics. Defined in `ocean/robot_arm/robot_arm.cu`.
*   **Breakout**: A classic arcade game, with both CPU (`ocean/breakout/breakout.h`) and CUDA (`ocean/breakout/breakout.cu`) implementations. The CUDA version uses `__nv_bfloat16` for observations (`obs_t`) [ocean/breakout/breakout.cu:17](). The `config/breakout.ini` [config/breakout.ini:1-10]() configures basic parameters like `env_name`, `total_agents`, `num_buffers`, and `num_threads`.
*   **Minimal**: A simple environment for testing. Defined in `ocean/minimal/minimal.cu`.

These environments demonstrate PufferLib's flexibility in handling diverse multi-agent scenarios, from competitive games to cooperative tasks and complex simulations, often leveraging GPU acceleration for performance.

Sources:
- `config/moba.ini`
- `ocean/impulse_wars/impulse_wars.h`
- `ocean/impulse_wars/types.h`
- `ocean/impulse_wars/render.h`
- `ocean/tactical/tactical.h`
- `ocean/matsci/matsci.h`
- `ocean/go/go.h`
- `ocean/g2048/g2048.h`
- `ocean/robot_arm/robot_arm.cu`
- `ocean/breakout/breakout.h`
- `ocean/breakout/breakout.cu`
- `config/breakout.ini`
- `ocean/minimal/minimal.cu`

---

# Page: Build System and Tooling

# Build System and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.sh](build.sh)
- [src/algo.cu](src/algo.cu)
- [src/ini.h](src/ini.h)
- [src/ocean.cu](src/ocean.cu)
- [src/protein.cu](src/protein.cu)
- [src/pufferenv.h](src/pufferenv.h)
- [src/pufferl.cu](src/pufferl.cu)

</details>



## Purpose and Scope

This page provides a high-level overview of PufferLib's build system and associated tooling. It covers the `build.sh` script, how vendored dependencies and assets are managed, the testing and benchmarking infrastructure, and the Constellation sweep visualizer. Detailed explanations for each of these components are provided in their respective child pages.

---

## Build System Overview: `build.sh`

The `build.sh` script is the central component of PufferLib's build system. It is responsible for compiling the core trainer, individual environments, and various utility binaries. It supports different build modes (e.g., `--cu`, `--float`, `--debug`, `--cpu`, `--web`, `--profile`) and handles platform-specific flags and library linking. The script dynamically selects the appropriate environment header (`ENV_HEADER`) based on the target environment and build mode. It also manages the download and integration of external libraries like Raylib.

For a detailed explanation of the `build.sh` compilation pipeline, including `ENV_HEADER` selection, build modes, and platform-specific flags, see [build.sh Compilation Pipeline](#6.1).

**Build System Flow:**
```mermaid
graph TD
    A[User executes build.sh ENV [OUT] [FLAGS]] --> B{Parse Arguments};
    B --> C{Determine ENV_HEADER};
    C --> D{Handle Special Targets};
    D -- "constellation, cache_data, trailer" --> E[Compile Utility Binary];
    D -- "default env" --> F{Determine Platform};
    F --> G[Download Raylib];
    G --> H{Set Compiler Flags};
    H --> I{Compile Source Files};
    I --> J[Link Executable];
    J --> K[Output Binary];

    subgraph Special Targets
        constellation_target[constellation]
        cache_data_target[cache_data]
        trailer_target[trailer]
    end

    D --> constellation_target;
    D --> cache_data_target;
    D --> trailer_target;

    constellation_target --> E;
    cache_data_target --> E;
    trailer_target --> E;

    subgraph Build Flags
        cu_flag[--cu]
        float_flag[--float]
        debug_flag[--debug]
        cpu_flag[--cpu]
        web_flag[--web]
        profile_flag[--profile]
    end

    B --> cu_flag;
    B --> float_flag;
    B --> debug_flag;
    B --> cpu_flag;
    B --> web_flag;
    B --> profile_flag;
```
Sources: [build.sh:1-126](), [src/pufferl.cu:65]()

---

## Vendored Dependencies and Resources

PufferLib includes several third-party libraries and assets directly within the repository to simplify the build process and ensure consistent behavior across different environments. The `vendor/` directory contains C libraries such as `rlights.h`, `collections-c`, and `KHR` headers, as well as `minshell.html` for web builds. The `resources/` directory houses various assets like textures, shaders, and level binaries, which are used by the rendering system and environment implementations. This approach minimizes external dependencies and provides a self-contained development environment.

For a comprehensive list and explanation of vendored dependencies and assets, see [Vendored Dependencies and Resources](#6.2).

Sources: [build.sh:129](), [vendor/minshell.html:1-91]()

---

## Testing and Benchmarking

The `tests/` directory contains a suite of tests and benchmarks to ensure the correctness and performance of the PufferLib codebase. This includes Python API tests, end-to-end training tests, and specific CUDA kernel correctness tests for components like Protein (hyperparameter optimization), PPO loss, advantage calculation, and neural network encoders. The testing infrastructure also includes parity harnesses to verify consistency with reference implementations and microbenchmarks for performance analysis. The `profile.sh` script is used for detailed CUDA kernel profiling.

For an in-depth look at the testing and benchmarking suite, including specific test types and profiling tools, see [Testing and Benchmarking](#6.3).

Sources: [src/protein.cu:1-206](), [src/pufferl.cu:155-189](), [src/algo.cu:1-170]()

---

## Constellation Sweep Visualizer

`src/constellation.c` implements a dual-mode tool for visualizing hyperparameter sweeps. In its `cache_data` mode, it aggregates log data from training runs into an `experiments.ini` file, preparing it for visualization. In its primary mode, it provides a Raylib-based 2D/3D scatter dashboard. This dashboard allows users to interactively explore sweep results, often enhanced with particle and blur shaders for better data representation. This tool is crucial for understanding the performance landscape of different hyperparameter configurations.

For a detailed guide on using the Constellation sweep visualizer, including its `cache_data` functionality and Raylib dashboard features, see [Constellation Sweep Visualizer](#6.4).

**Constellation Workflow:**
```mermaid
graph TD
    A[Training Runs] --> B[Log Data];
    B --> C{cache_data tool};
    C -- "Aggregates logs" --> D[experiments.ini];
    D --> E{Constellation Visualizer};
    E -- "Raylib 2D/3D Scatter Plot" --> F[Interactive Dashboard];
    F -- "Particle/Blur Shaders" --> G[Enhanced Visualization];
```
Sources: [build.sh:148-159](), [src/constellation.c:1-1000]() (conceptual, actual file not provided but implied by build.sh)

---

# Page: build.sh Compilation Pipeline

# build.sh Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.sh](build.sh)
- [ocean/osrs/web.sh](ocean/osrs/web.sh)
- [ocean/osrs_colosseum/web.sh](ocean/osrs_colosseum/web.sh)
- [ocean/osrs_inferno/web.sh](ocean/osrs_inferno/web.sh)
- [ocean/osrs_pvp/web.sh](ocean/osrs_pvp/web.sh)
- [ocean/osrs_zulrah/web.sh](ocean/osrs_zulrah/web.sh)
- [src/algo.cu](src/algo.cu)
- [src/ini.h](src/ini.h)
- [src/ocean.cu](src/ocean.cu)
- [src/protein.cu](src/protein.cu)
- [src/pufferenv.h](src/pufferenv.h)
- [src/pufferl.cu](src/pufferl.cu)
- [tests/test_osrs_cpu_build.py](tests/test_osrs_cpu_build.py)

</details>



## Purpose and Scope

This document details the `build.sh` script, which is the primary entry point for compiling PufferLib's C/CUDA codebase. It explains how `build.sh` integrates a specific environment into the trainer, manages compilation flags for different modes (e.g., `--cu`, `--float`, `--debug`, `--cpu`, `--web`, `--profile`), handles platform-specific configurations, and supports special build targets like `constellation` and `trailer`.

## Build System Overview

The PufferLib build system handles three main tasks:

1.  **Dependency Management**: Automatically downloads Raylib and Box2D binaries based on the host platform (Linux, macOS, or Web) [build.sh:81-95]().
2.  **Environment Compilation**: Compiles C-backed "Ocean" environments into either standalone executables (for debugging/rendering) or shared objects for Python integration [build.sh:148-182]().
3.  **CUDA Kernel Orchestration**: Compiles high-performance training kernels (PPO loss, Muon optimizer) using `nvcc` [build.sh:208-212]().

### Build Pipeline Entity Map

This diagram maps the build script logic to the resulting code entities and binaries.

```mermaid
graph TB
    subgraph "Build Entry [build.sh]"
        CMD_ARGS["Command Line Args<br/>--float, --debug, --cpu<br/>[build.sh:37-51]"]
        ENV_SEL["Environment Selector<br/>(e.g. breakout, all)<br/>[build.sh:29-35]"]
    end
    
    subgraph "Dependency Fetching"
        PLATFORM["Platform Detection<br/>uname -s<br/>[build.sh:82-95]"]
        DL_FUNC["download()<br/>[build.sh:110-117]"]
        RAYLIB["Raylib 5.5<br/>[build.sh:120-126]"]
        BOX2D["Box2D<br/>(impulse_wars only)<br/>[build.sh:168-177]"]
    end
    
    subgraph "Compilation Toolchains"
        CLANG["Clang (C/C++)<br/>[build.sh:208]"]
        NVCC["NVCC (CUDA)<br/>[build.sh:208]"]
        EMCC["Emscripten (Web)<br/>[build.sh:230]"]
    end
    
    subgraph "Output Binaries"
        STANDALONE["Standalone Executable<br/>(Local Debugging)<br/>[build.sh:208]"]
        WASM["WebAssembly/HTML<br/>[build.sh:230]"]
        PYTHON_C["pufferlib/_C.so<br/>(Python Extension)<br/>[build.sh:208]"]
    end

    CMD_ARGS --> ENV_SEL
    ENV_SEL --> PLATFORM
    PLATFORM --> DL_FUNC
    DL_FUNC --> RAYLIB
    DL_FUNC --> BOX2D
    
    RAYLIB --> CLANG
    RAYLIB --> EMCC
    
    CLANG --> STANDALONE
    EMCC --> WASM
    NVCC --> PYTHON_C
```

Sources: [build.sh:1-230]()

## Dependency Download System

PufferLib minimizes manual setup by fetching precompiled static libraries for its core dependencies.

### Raylib and Graphics
Raylib is used for environment rendering and the Constellation visualizer. The system detects the OS and architecture to fetch the correct archive [build.sh:82-95]().
*   **Linux**: `raylib-5.5_linux_amd64` [build.sh:83]()
*   **macOS**: `raylib-5.5_macos` [build.sh:88]()
*   **Web**: `raylib-5.5_webassembly` [build.sh:121]()

### Physics and Logic
*   **Box2D**: Required specifically for the `impulse_wars` environment. The script handles platform-specific downloads for Linux, macOS, and Web [build.sh:168-177]().
*   **fast-nle**: Required for the `nethack` environment. The script clones the `fast-nle` repository if it doesn't exist [build.sh:185-190]().

Sources: [build.sh:82-190]()

## Compilation Modes

The `build.sh` script supports various compilation modes, controlled by command-line flags, which determine the target binary, optimization level, and included features.

### Environment Header Selection (`ENV_HEADER`)

The core of the compilation pipeline is the `ENV_HEADER` definition, which specifies which environment's C/CUDA code to compile into the main trainer or standalone binary.
*   For CPU environments, `ENV_HEADER` is typically `ocean/<env>/<env>.h`.
*   For CUDA environments, `ENV_HEADER` is `ocean/<env>/<env>.cu`. The `--cu` flag explicitly sets this, or it's implied for CUDA-only environments like `robot_arm` [build.sh:41, 53-61]().

The `pufferl.cu` file includes this header directly: `#include ENV_HEADER` [src/pufferl.cu:65](). This design compiles a single environment directly into the trainer executable, avoiding dynamic linking overhead.

### Compilation Flags and Modes

The `build.sh` script uses several flags to control the compilation process:

| Mode | Flag | Description |
| :--- | :--- | :--- |
| **CUDA Environment** | `--cu` | Compiles the environment as a CUDA (`.cu`) file, enabling GPU-accelerated environment steps. This is automatically set for CUDA-only environments like `robot_arm` [build.sh:41, 53-54](). |
| **Float Precision** | `--float` | Compiles the trainer using `float32` precision instead of the default `bfloat16`. This defines `PRECISION_FLOAT` [build.sh:42](), which changes the `precision_t` typedef in `src/pufferl.cu` [src/pufferl.cu:40-56](). |
| **Debug Mode** | `--debug` | Compiles with debug symbols (`-O0 -g`) and enables sanitizers (AddressSanitizer, UndefinedBehaviorSanitizer, etc.) for CPU builds [build.sh:43, 86](). |
| **CPU Play/Eval Binary** | `--cpu` | Compiles a standalone CPU-only binary for playing or evaluating policies. This uses `src/puffercpu.c` as the main source and links against the environment's C implementation [build.sh:44, 214-218](). For OSRS environments, this mode selects a visual entrypoint [tests/test_osrs_cpu_build.py:56-57](). |
| **Web Build** | `--web` | Compiles the environment to WebAssembly using Emscripten (`emcc`). This generates an HTML file with the embedded WASM module, suitable for web deployment [build.sh:45, 220-230](). It also handles asset preloading for OSRS environments [ocean/osrs/web.sh:7-40](). |
| **Profile Mode** | `--profile` | Compiles a specialized binary for CUDA kernel profiling, typically with `nvprof` or `nsight compute` [build.sh:46](). |

### Platform-Specific Flags

The script dynamically sets compiler and linker flags based on the detected operating system (`uname -s`):
*   **Linux**: Uses `raylib-5.5_linux_amd64`, `-fopenmp` for OpenMP, and sanitizers for debug builds [build.sh:83-86]().
*   **macOS**: Uses `raylib-5.5_macos`, links against `libomp` (via Homebrew), and includes macOS-specific frameworks like `Cocoa`, `IOKit`, `CoreVideo`, and `OpenGL` [build.sh:88-95]().

### CUDA and OpenMP Options

*   **CUDA**: When compiling CUDA code (`.cu` files), `nvcc` is used. The `build.sh` script includes necessary CUDA libraries and headers, and handles the `PRECISION_FLOAT` definition for `float32` vs `bfloat16` precision [build.sh:208-212](), [src/pufferl.cu:40-56]().
*   **OpenMP**: OpenMP flags (`-fopenmp`, `-lomp`) are added for parallel execution on multi-core CPUs [build.sh:84, 90-91]().

### Special Targets

`build.sh` also supports special, non-environment-specific targets:

*   **`constellation`**: Builds the `seethestars` executable, which is the Constellation sweep visualizer [build.sh:148-152]().
*   **`cache_data`**: Builds the `cache_data` executable, used for aggregating sweep logs into `experiments.ini` [build.sh:153-158](). This is a specialized build of `src/constellation.c` with the `PUFFER_CACHE_DATA` macro defined.
*   **`trailer`**: Builds the `trailer` executable, used for generating PufferLib 5.0 trailer assets and diagrams [build.sh:159-167]().
*   **`all`**: An internal target that attempts to build all environments in the `ocean/` directory, reporting successes and failures [build.sh:63-79]().

### Compilation Flow

The compilation process generally follows these steps:
1.  **Argument Parsing**: Command-line arguments are parsed to determine the environment, output name, and compilation mode [build.sh:29-51]().
2.  **Platform Detection**: The operating system is detected to set platform-specific flags and Raylib download targets [build.sh:82-95]().
3.  **Dependency Download**: Raylib and other necessary dependencies are downloaded and extracted [build.sh:110-126]().
4.  **Source File Selection**: Based on the environment and mode, the primary source file (`SRC_FILE`) and any extra sources (`EXTRA_SRC`) are determined [build.sh:138-182]().
5.  **Compiler Invocation**:
    *   For native builds (default, `--cu`, `--float`, `--debug`, `--profile`), `nvcc` is used if CUDA is enabled, otherwise `clang` (or `gcc`) [build.sh:208-212]().
    *   For `--cpu` builds, `clang` (or `gcc`) is used, compiling `src/puffercpu.c` and the environment's C implementation [build.sh:214-218]().
    *   For `--web` builds, `emcc` is used with specific Emscripten flags and asset preloading [build.sh:220-230](), [ocean/osrs/web.sh:44-59]().

Sources: [build.sh:1-230](), [src/pufferl.cu:65](), [src/pufferl.cu:40-56](), [tests/test_osrs_cpu_build.py:56-57](), [ocean/osrs/web.sh:7-40]()

## CUDA and Training Extension

The core training performance comes from `pufferlib/_C.so`, which contains fused CUDA kernels.

### Toolchain Detection
The script attempts to locate CUDA and cuDNN through environment variables (`CUDA_HOME`, `CUDA_PATH`) or by querying the `nvidia.cudnn` Python package directly [build.sh:208-212](). It also checks for NCCL via the `nvidia-nccl-cu12` wheel fallback [build.sh:208-212]().

### Compilation Flow
The build system uses `nvcc` to compile the final shared library. It passes includes for `pybind11` and `torch` to ensure compatibility with the Python ecosystem [build.sh:208-212]().

```mermaid
graph LR
    subgraph "Include Paths"
        PYBIND["pybind11.get_include()"]
        TORCH["torch.utils.cpp_extension.include_paths()"]
        CUDNN["nvidia.cudnn.include"]
    end

    subgraph "Compilation"
        NVCC_CMD["nvcc -shared -Xcompiler -fPIC"]
    end

    subgraph "Output"
        SO["pufferlib/_C.so"]
    end

    PYBIND --> NVCC_CMD
    TORCH --> NVCC_CMD
    CUDNN --> NVCC_CMD
    NVCC_CMD --> SO
```

Sources: [build.sh:208-212]()

## Platform Adaptation and Workarounds

### Compiler Flags
The system adapts to different compilers and platforms:
*   **Linux**: Uses `-fsanitize=address,undefined,bounds,pointer-overflow` for debugging [build.sh:86]().
*   **macOS**: Links against system frameworks like `Cocoa`, `IOKit`, `CoreVideo`, and `OpenGL` [build.sh:93-95]().
*   **Web**: Configures Emscripten with `ASYNCIFY`, `WEBGL2`, and `INITIAL_MEMORY=512MB` [build.sh:226-228](). It uses a custom shell file `vendor/minshell.html` [build.sh:229]().

### Vendor Management
PufferLib includes several header-only or small C libraries in the `vendor/` directory to simplify the build:
*   **ini.h**: Simple INI file parser for configuration [src/ini.h:1-558]().
*   **rlights.h**: Raylib lighting functions.
*   **raygui.h**: Immediate-mode GUI for tools.

Sources: [build.sh:82-95](), [build.sh:220-230](), [src/ini.h:1-558]()

---

# Page: Vendored Dependencies and Resources

# 6.2. Vendored Dependencies and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/drone/crazyflie.glb](resources/drone/crazyflie.glb)
- [resources/drone/drone.blend](resources/drone/drone.blend)
- [resources/trailer/architecture](resources/trailer/architecture)
- [resources/trailer/architecture.c](resources/trailer/architecture.c)
- [resources/trailer/architecture.h](resources/trailer/architecture.h)
- [resources/trailer/clips/breakout.mp4](resources/trailer/clips/breakout.mp4)
- [resources/trailer/clips/breakout1s.mp4](resources/trailer/clips/breakout1s.mp4)
- [resources/trailer/clips/colobest_clip.mp4](resources/trailer/clips/colobest_clip.mp4)
- [resources/trailer/clips/craftax.mp4](resources/trailer/clips/craftax.mp4)
- [resources/trailer/glow_330.vs](resources/trailer/glow_330.vs)
- [resources/trailer/plot_scale.c](resources/trailer/plot_scale.c)
- [resources/trailer/puffer5.c](resources/trailer/puffer5.c)
- [resources/trailer/shots/loop.png](resources/trailer/shots/loop.png)
- [resources/trailer/star_330.fs](resources/trailer/star_330.fs)
- [resources/trailer/star_330.vs](resources/trailer/star_330.vs)
- [resources/trailer/trailer](resources/trailer/trailer)
- [vendor/minshell.html](vendor/minshell.html)
- [vendor/rlights.h](vendor/rlights.h)

</details>



This page details the external dependencies and assets included directly within the PufferLib repository, located primarily in the `vendor/` and `resources/` directories. These vendored components are crucial for various functionalities, including rendering, data structures, web builds, and visual demonstrations.

## Vendored Dependencies (`vendor/`)

The `vendor/` directory contains third-party libraries and tools integrated directly into the PufferLib codebase. This approach ensures that PufferLib remains self-contained and simplifies its build process by avoiding external package management for these specific components.

### `rlights.h`

`rlights.h` is a header-only library for managing lights in Raylib, a game programming library used by PufferLib for rendering environments and visualizations. It defines structures and functions for creating and updating different types of lights (directional and point lights) within a shader program.

- **Purpose**: Provides a simple API for integrating lighting into Raylib-based rendering.
- **Key Structures**:
    - `Light` [vendor/rlights.h:46-61](): Represents a single light source, including its type, enabled state, position, target, color, and shader uniform locations.
    - `LightType` [vendor/rlights.h:64-67](): An enum defining `LIGHT_DIRECTIONAL` and `LIGHT_POINT`.
- **Key Functions**:
    - `CreateLight(int type, Vector3 position, Vector3 target, Color color, Shader shader)` [vendor/rlights.h:76,121-146](): Initializes a new `Light` object and retrieves its uniform locations within the provided shader. It also increments a global `lightsCount` [vendor/rlights.h:109]() to track the number of active lights, up to `MAX_LIGHTS` [vendor/rlights.h:39]().
    - `UpdateLightValues(Shader shader, Light light)` [vendor/rlights.h:77,150-168](): Sends the properties of a `Light` object to the GPU by updating the corresponding shader uniforms.

Sources:
- [vendor/rlights.h:1-170]()

### `collections-c`

This directory likely contains a C library for common data structures, such as hash maps, linked lists, or dynamic arrays. While not explicitly detailed in the provided snippets, such libraries are often vendored to provide robust and efficient data management without relying on system-level installations or complex build configurations.

### `KHR`

The `KHR` directory typically holds Khronos Group specifications and headers, particularly related to OpenGL or Vulkan extensions. These are often included to ensure compatibility with various graphics hardware and drivers, or to utilize specific graphics features.

### `minshell.html`

`minshell.html` is a minimal HTML template used for Emscripten web builds of PufferLib environments. It provides the basic HTML structure, CSS styling, and JavaScript necessary to load and run a compiled WebAssembly module.

- **Purpose**: Serves as the entry point for PufferLib environments compiled to WebAssembly, enabling them to run in a web browser.
- **Key Features**:
    - **Canvas Integration**: Contains a `<canvas>` element with `id="canvas"` [vendor/minshell.html:67,91]() where the Emscripten-compiled game renders.
    - **Output Logging**: Includes a `<p id="output">` element [vendor/minshell.html:68,79]() for displaying console output from the WebAssembly module.
    - **File Saving Functionality**: The `saveFileFromMEMFSToDisk` JavaScript function [vendor/minshell.html:42-63]() allows the C/C++ code to save files from Emscripten's in-memory file system to the user's local disk, leveraging `FileSaver.js`.
    - **Tab Key Handling**: Prevents the default browser behavior for the Tab key, ensuring it can be used within the game [vendor/minshell.html:70-76]().
    - **Emscripten Module Configuration**: The `Module` JavaScript object [vendor/minshell.html:77-94]() configures Emscripten's runtime behavior, including `print` and `canvas` callbacks.
    - **Script Injection**: The `{{{ SCRIPT }}}` placeholder [vendor/minshell.html:96]() is where the actual Emscripten-generated JavaScript and WebAssembly code will be injected during the build process.

Sources:
- [vendor/minshell.html:1-98]()

## Resources Asset Tree (`resources/`)

The `resources/` directory stores various assets and tools essential for PufferLib's operation, including textures, shaders, level binaries, and generators for visual content like trailers and diagrams.

### Textures and Shaders

PufferLib utilizes textures and shaders for rendering its environments and visualizations, particularly those built with Raylib.

- **Textures**: Image files used for visual elements within environments (e.g., `resources/trailer/shots/loop.png` [resources/trailer/shots/loop.png:1-11]()).
- **Shaders**: GLSL programs that run on the GPU to control how objects are rendered. Examples include:
    - `resources/trailer/star_330.vs`: Vertex shader for star rendering.
    - `resources/trailer/star_330.fs`: Fragment shader for star rendering.
    - `resources/trailer/glow_330.vs`: Vertex shader for glow effects.

Sources:
- [resources/trailer/shots/loop.png:1-11]()
- [resources/trailer/star_330.fs]()
- [resources/trailer/star_330.vs]()
- [resources/trailer/glow_330.vs]()

### Level Binaries

These are pre-compiled or serialized data files that define the structure and content of specific environment levels. For example, in the OSRS suite, these might include encounter layouts, NPC spawn points, or item placements.

### Trailer and Diagram Generators

PufferLib includes C programs that generate visual content, such as architectural diagrams and promotional trailers. These tools leverage Raylib for rendering and often incorporate custom shaders and assets.

#### Architecture Diagram Generator (`resources/trailer/architecture.c`)

This C program generates an animated architectural diagram of PufferLib 5.0. It uses Raylib for rendering and includes custom drawing functions for various visual elements like panels, text, and particle effects.

- **Purpose**: To visually explain the PufferLib 5.0 architecture.
- **Build and Run**:
    - Build: `./build.sh trailer` (creates `./resources/trailer/architecture` executable) [resources/trailer/architecture.c:2-3]()
    - Run: `./resources/trailer/architecture` [resources/trailer/architecture.c:3]()
    - Stills: `./resources/trailer/architecture --shot` [resources/trailer/architecture.c:4]()
    - Record: `./resources/trailer/architecture --record resources/trailer/architecture.mp4` [resources/trailer/architecture.c:5]()
- **Key Components**:
    - **Raylib Integration**: Uses Raylib for window management, drawing primitives, and shader handling [resources/trailer/architecture.c:18-19]().
    - **Custom Drawing Functions**: Includes functions like `glow_circ` [resources/trailer/architecture.c:139-141](), `rounded` [resources/trailer/architecture.c:180](), `stroke` [resources/trailer/architecture.c:183](), and `dashed_rect` [resources/trailer/architecture.c:187]() for stylized rendering.
    - **Star Rendering**: Utilizes a custom shader (`star`) and `StarVertex` [resources/trailer/architecture.c:128-131]() structure for rendering animated star fields [resources/trailer/architecture.c:139-170]().
    - **Animation Logic**: Manages animation states and timing using `STAGE_BASE`, `STAGE_NOISE`, `MB_PERIOD`, `XFER_SEC`, `LR_MB_SEC`, `LR_AR_SEC`, `LR_UPD_SEC`, and `LOOP_SEC` constants [resources/trailer/architecture.c:51-58]().
    - **Fonts**: Uses multiple font sizes (`FONT_ATLAS_UI`, `FONT_ATLAS_MONO`, `FONT_TITLE`, `FONT_HEAD`, `FONT_MID`, `FONT_SMALL`) for different text elements [resources/trailer/architecture.c:77-82]().
- **Data Flow**: The `arch_create` [resources/trailer/architecture.h:10]() function initializes the architecture visualization, taking fonts, a logo texture, and a star shader as input. `arch_update` [resources/trailer/architecture.h:12]() progresses the animation over time, and `arch_draw` [resources/trailer/architecture.h:13]() renders the current state.

Title: "Architecture Diagram Generator Data Flow"
```mermaid
graph TD
    A[Main Program] --> B{Initialize Raylib};
    B --> C[Load Fonts, Logo, Shaders];
    C --> D[arch_create(Fonts, Logo, StarShader)];
    D --> E[Arch Object];
    loop "Game Loop"
        E --> F[arch_update(dt)];
        F --> G[Update Animation State];
        G --> H[arch_draw(alpha)];
        H --> I[Render Panels, Text, Stars];
    end
    I --> J{Display Frame};
    J --> K[User Input (Pause, Shot, Record)];
    K --> L[Export PNG / Record Video];
    L --> M[arch_destroy];
    M --> N[Unload Resources];
    N --> O[Close Raylib];

    style A fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [resources/trailer/architecture.c:1-189]()
- [resources/trailer/architecture.h:1-18]()

#### Trailer Generator (`resources/trailer/puffer5.c`)

This program generates the PufferLib 5.0 release trailer, combining various visual scenes, game clips, and animated plots. It also uses Raylib for rendering and includes functionality for recording video output.

- **Purpose**: To create a promotional video for PufferLib 5.0, showcasing new features and performance improvements.
- **Build and Run**:
    - Build: `./build.sh trailer` [resources/trailer/puffer5.c:2]()
    - Run: `./resources/trailer/trailer` [resources/trailer/puffer5.c:3]()
    - Record: `./resources/trailer/trailer --record resources/trailer/shots/puffer5.mp4` [resources/trailer/puffer5.c:4]()
- **Key Components**:
    - **Scene Management**: Defines different scenes (`SC_ARCH`, `SC_FASTER`, `SC_RESULTS`, `SC_END`) [resources/trailer/puffer5.c:52]() and transitions between them using `Beat` structures [resources/trailer/puffer5.c:59-60]() and `alpha_in_out` [resources/trailer/puffer5.c:198-203]() for fading.
    - **Video Recording**: Implements `VideoRecorder` [resources/trailer/puffer5.c:73]() with `open_video` [resources/trailer/puffer5.c:140-161](), `write_frame` [resources/trailer/puffer5.c:163-167](), and `close_video` [resources/trailer/puffer5.c:170-173]() functions to pipe frames to `ffmpeg` for video encoding.
    - **Game Clips**: Manages playback of pre-recorded game clips (`GameClip` [resources/trailer/puffer5.c:75-88]()) like `breakout.mp4` [resources/trailer/clips/breakout.mp4:1-36]() and `craftax.mp4` [resources/trailer/clips/craftax.mp4:1-23]().
    - **Performance Plots**: Integrates `plot_scale.c` [resources/trailer/plot_scale.c:1-360]() to display animated performance graphs (SPS and VRAM usage) [resources/trailer/puffer5.c:228-229]().
    - **Architecture Diagram Integration**: Incorporates the `Arch` object generated by `architecture.c` [resources/trailer/puffer5.c:97]() for the architectural scene.
- **Data Flow**: The `Trailer` struct [resources/trailer/puffer5.c:109]() holds all necessary assets and state. `layout_beats` [resources/trailer/puffer5.c:188-196]() defines the timing and sequence of scenes. The main loop updates the `t` (time) variable and calls scene-specific drawing functions like `draw_faster` [resources/trailer/puffer5.c:215-230]() based on the current beat.

Title: "Trailer Generator Data Flow"
```mermaid
graph TD
    A[Main Program] --> B{Initialize Raylib};
    B --> C[Load Fonts, Logo, Shaders, Game Clips];
    C --> D[Initialize Trailer State (Trailer struct)];
    D --> E[layout_beats];
    loop "Main Loop"
        E --> F[Update Trailer Time (t)];
        F --> G{Determine Current Beat/Scene};
        G --> H{Call Scene-Specific Draw Function};
        H --> I[Render Architecture Diagram];
        H --> J[Render Game Clips];
        H --> K[Render Performance Plots];
        H --> L[Render Text Overlays];
        L --> M{Check for Recording Flag};
        M -- IF -- N[write_frame to ffmpeg];
    end
    N --> O[User Input (Next, Restart, Shot, Quit)];
    O --> P[close_video];
    P --> Q[Unload Resources];
    Q --> R[Close Raylib];

    style A fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style N fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [resources/trailer/puffer5.c:1-230]()
- [resources/trailer/clips/breakout.mp4:1-36]()
- [resources/trailer/clips/craftax.mp4:1-23]()
- [resources/trailer/plot_scale.c:1-360]()

### Environment-Specific Assets

Many environments within PufferLib have their own dedicated asset subdirectories under `resources/`. For example, the `drone` environment includes a 3D model of a Crazyflie drone.

- **`resources/drone/crazyflie.glb`**: A GLB (Binary glTF) file containing the 3D model data for the Crazyflie drone [resources/drone/crazyflie.glb:1-1](). This model is used for rendering the drone within the simulation.
- **`resources/drone/drone.blend`**: A Blender project file, likely the source for the `crazyflie.glb` model, allowing for modifications and re-exporting of the 3D asset.

Sources:
- [resources/drone/crazyflie.glb:1-1]()
- [resources/drone/drone.blend]()

---

# Page: Testing and Benchmarking

# Testing and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocean/moba/moba.h](ocean/moba/moba.h)
- [profile.sh](profile.sh)
- [tests/microbench.py](tests/microbench.py)
- [tests/profile_kernels.cu](tests/profile_kernels.cu)
- [tests/test_api.py](tests/test_api.py)
- [tests/test_league.py](tests/test_league.py)
- [tests/test_muon.py](tests/test_muon.py)
- [tests/test_nmmo3_cuda.cu](tests/test_nmmo3_cuda.cu)
- [tests/test_nmmo3_encoder.py](tests/test_nmmo3_encoder.py)
- [tests/test_protein.cu](tests/test_protein.cu)
- [tests/test_protein_sweep.cu](tests/test_protein_sweep.cu)
- [tests/test_pufferl_train.py](tests/test_pufferl_train.py)
- [tests/test_sweep.py](tests/test_sweep.py)
- [tests/test_sweep_hyper.py](tests/test_sweep_hyper.py)

</details>



The `tests/` directory in PufferLib houses a comprehensive suite of tests and benchmarking tools. This includes Python-based API and training tests, CUDA kernel correctness tests for critical components like Protein, PPO loss, advantage calculation, and encoders, as well as parity harnesses to ensure consistency between CPU and GPU implementations. Additionally, it contains microbenchmarks for performance analysis and the `profile.sh` script for detailed CUDA kernel profiling.

## Python API and Training Tests

The Python test suite focuses on validating the high-level API and training loop functionalities.

### API Usage Tests

The `tests/test_api.py` script [tests/test_api.py:1-136]() verifies the correct usage of PufferLib's Gymnasium and PettingZoo API wrappers, as well as the vectorization backend. It checks for `APIUsageError` and `InvalidAgentError` exceptions when API calls are misused.

#### Gymnasium API Test
The `test_gymnasium_api` function [tests/test_api.py:15-41]() tests the `pufferlib.emulation.GymnasiumPufferEnv` wrapper. It ensures that `step` and `close` calls before `reset` raise `APIUsageError` and that invalid actions also trigger `APIUsageError`.

#### PettingZoo API Test
Similarly, `test_pettingzoo_api_usage` [tests/test_api.py:43-84]() validates the `pufferlib.emulation.PettingZooPufferEnv`. It checks for `APIUsageError` on incorrect `step` or `close` calls and `InvalidAgentError` when querying non-existent agents or providing invalid actions.

#### Vectorization API Test
The `test_vectorization_api` function [tests/test_api.py:86-131]() covers the `pufferlib.vector` module, testing `Serial`, `Multiprocessing`, and `Ray` backends for both Gymnasium and PettingZoo environments. It verifies both synchronous and asynchronous API calls and ensures that `APIUsageError` is raised for invalid `num_envs`, `num_workers`, or `batch_size` configurations.

Sources:
* [tests/test_api.py:1-136]()

### Training Loop Tests

The `tests/test_pufferl_train.py` script (not fully shown) contains tests for the PufferLib training loop, ensuring its stability and correctness. These tests typically involve setting up a minimal training environment and verifying that the training process runs without errors and produces expected outputs.

Sources:
* `tests/test_pufferl_train.py`

### Hyperparameter Sweep Tests

PufferLib includes a sophisticated hyperparameter optimization system, Protein. The `tests/test_sweep.py` and `tests/test_sweep_hyper.py` scripts validate its functionality.

#### Synthetic Sweep Tests
The `tests/test_sweep.py` script [tests/test_sweep.py:1-182]() tests the `pufferlib.sweep` module with synthetic tasks. It supports `Random`, `ParetoGenetic`, and `Protein` methods for hyperparameter search.
The script defines several synthetic tasks like `synthetic_linear_task` [tests/test_sweep.py:28-30](), `synthetic_log_task` [tests/test_sweep.py:32-37](), and `synthetic_percentile_task` [tests/test_sweep.py:39-44]() to simulate different score-cost relationships. The `test_sweep` function [tests/test_sweep.py:50-110]() iteratively suggests hyperparameters and observes synthetic scores and costs, then calculates the Pareto front.

#### Protein Hyperparameter Optimization Tests
The `tests/test_sweep_hyper.py` script [tests/test_sweep_hyper.py:1-398]() focuses on testing the `Protein` sweep method, particularly its Gaussian Process (GP) models. It evaluates the GP models' performance using metrics like Mean Absolute Error (MAE), Root Mean Squared Error (RMSE), and Negative Log-Likelihood (NLL) [tests/test_sweep_hyper.py:45-55](). The `run_experiment` function [tests/test_sweep_hyper.py:93-155]() trains and validates the GP models by iteratively observing data and then evaluating them against a validation set.

Sources:
* [tests/test_sweep.py:1-182]()
* [tests/test_sweep_hyper.py:1-398]()

### League Training Tests

The `tests/test_league.py` script [tests/test_league.py:1-210]() contains tests for the league training system, which manages self-play and policy evolution.

#### Protein Integration with League
`test_protein_refreshes_observations_by_run_id` [tests/test_league.py:31-45]() verifies that the `Protein` sweep correctly refreshes observations based on `run_id`s, which is crucial for tracking policy performance in a league.

#### Rating System Tests
`test_batch_ratings_anchor_zero_and_symmetric` [tests/test_league.py:47-63]() ensures the Elo rating system correctly anchors the rating of a reference policy to zero and that ratings are symmetric for policies playing against each other.

#### Configuration Validation
`test_league_config_allows_architecture_sweep_keys` [tests/test_league.py:65-97]() and `test_league_trials_use_historical_selfplay_only` [tests/test_league.py:100-139]() validate that league configurations correctly handle architecture sweep keys and enforce the use of historical self-play policies during trials.

#### Reward Conditioning and Policy Architecture
`test_league_match_reward_conditioning_uses_player_hypers` [tests/test_league.py:142-185]() and `test_league_match_policy_arch_uses_player_hypers` [tests/test_league.py:188-210]() confirm that match configurations correctly apply player-specific hyperparameters for reward conditioning and policy architecture.

Sources:
* [tests/test_league.py:1-210]()

## CUDA Kernel Correctness Tests

The `tests/` directory also includes C++/CUDA tests to verify the correctness of core GPU kernels. These tests often compare the output of CUDA kernels against a known-good reference implementation (e.g., PyTorch) or against a CPU implementation.

### Microbenchmarks for CUDA Kernels

The `tests/microbench.py` script [tests/microbench.py:1-364]() provides a Python interface to run microbenchmarks and correctness checks for individual CUDA kernels. It uses `torch.utils.cpp_extension` to load the compiled CUDA kernels.

The `test_kernel` function [tests/microbench.py:60-98]() is central to this. It takes a Python reference function and a C++ (CUDA) function, compares their forward pass outputs for numerical closeness using `check_close` [tests/microbench.py:20-31](), and optionally compares their backward pass gradients. It also benchmarks the forward and backward pass throughput using `time_sps` [tests/microbench.py:99-143]().

#### MinGRU Gate
The `test_mingru_gate` function [tests/microbench.py:151-157]() tests the `mingru_gate` kernel, which is a component of the MinGRU recurrent neural network. It compares the CUDA implementation `_C.mingru_gate` with a PyTorch reference `mingru_gate` [tests/microbench.py:145-149]().

#### Log Coefficients and Values
`test_log_coeffs_and_values` [tests/microbench.py:172-175]() verifies the `log_coeffs_and_values` kernel, which computes log coefficients and values for the MinGRU scan.

#### Fused Scan
The `test_fused_scan` function [tests/microbench.py:194-198]() tests the `fused_scan` kernel, which performs a prefix scan operation critical for MinGRU's recurrent computations.

Sources:
* [tests/microbench.py:1-364]()

### Protein CUDA Tests

The `tests/test_protein.cu` file [tests/test_protein.cu:1-429]() contains standalone CUDA tests for the `protein.cu` module, which implements the Gaussian Process Bayesian optimizer.

#### Pareto Front Calculation
The `test_pareto` function [tests/test_protein.cu:41-66]() verifies the `protein_pareto_front` function, which identifies the Pareto-optimal points from a set of scores and costs.

#### Pareto Pruning
`test_prune` [tests/test_protein.cu:68-91]() tests the `protein_prune_pareto` function, ensuring it correctly removes inefficient points from the Pareto front.

#### Search Centers
`test_search_centers` [tests/test_protein.cu:96-127]() validates the `protein_build_search_centers` function, which generates new candidate points for the Bayesian optimization based on existing Pareto points.

#### Cost Model
`test_cost_model` [tests/test_protein.cu:129-163]() checks the `ProteinCostModel` and its functions `protein_cost_model_init`, `protein_cost_model_fit`, and `protein_cost_model_threshold`, which are used to estimate the cost of evaluating hyperparameters.

#### Classifier
`test_classifier` [tests/test_protein.cu:167-185]() tests the `ProteinClassifier`, which is used to classify regions of the hyperparameter space.

Sources:
* [tests/test_protein.cu:1-429]()

### NMMO3 Encoder Parity Harness

The `tests/test_nmmo3_cuda.cu` [tests/test_nmmo3_cuda.cu:1-84]() and `tests/test_nmmo3_encoder.py` [tests/test_nmmo3_encoder.py:1-283]() files together form a parity harness for the NMMO3 environment's CUDA encoder.

#### CUDA Encoder Implementation
`tests/test_nmmo3_cuda.cu` provides a thin C/CUDA wrapper around the actual NMMO3 encoder implementation in `src/models.cu`. It exposes functions like `nmmo3_test_init` [tests/test_nmmo3_cuda.cu:14-38](), `nmmo3_test_set_weights` [tests/test_nmmo3_cuda.cu:41-46](), `nmmo3_test_forward` [tests/test_nmmo3_cuda.cu:49-54](), and `nmmo3_test_backward` [tests/test_nmmo3_cuda.cu:57-60]() to initialize, set weights, and perform forward/backward passes on the GPU.

#### Python Parity Check
`tests/test_nmmo3_encoder.py` builds the CUDA shared library [tests/test_nmmo3_encoder.py:20-28]() and then uses `ctypes` to call the CUDA functions. It defines a `NMMO3EncoderRef` PyTorch model [tests/test_nmmo3_encoder.py:39-61]() as a reference.

The `test_forward` function [tests/test_nmmo3_encoder.py:122-142]() compares the output of the CUDA encoder's forward pass against the PyTorch reference.
The `test_backward` function [tests/test_nmmo3_encoder.py:145-189]() performs a more intricate comparison for the backward pass. It uses the CUDA encoder's ReLU masks in the PyTorch reference path to ensure consistent activation zeroing, then compares all weight gradients (`conv1_wgrad`, `conv2_wgrad`, `proj_wgrad`, `embed_wgrad`) between the CUDA and PyTorch implementations using `check_match` [tests/test_nmmo3_encoder.py:104-116]().

Sources:
* [tests/test_nmmo3_cuda.cu:1-84]()
* [tests/test_nmmo3_encoder.py:1-283]()

## Microbenchmarks and Kernel Profiling

Beyond correctness, PufferLib provides tools for performance analysis of its CUDA kernels.

### `profile.sh` Kernel Profiling

The `profile.sh` script [profile.sh:1-141]() is a powerful tool for profiling native PufferLib training runs using NVIDIA Nsight Systems (`nsys`).

#### Usage
The script can be invoked with an environment name and optional configuration overrides: `./profile.sh [ENV] [extra section.key=value ...]`. For example, `./profile.sh breakout train.total_timesteps=4000000` [profile.sh:5-6]().

#### Nsight Systems Integration
It uses `nsys profile` [profile.sh:28-38]() to capture a trace of the CUDA kernels executed during a training run. Key options include:
* `--capture-range=cudaProfilerApi`: Captures only the region between `cudaProfilerStart` and `cudaProfilerStop` calls, which are typically placed around the main training loop.
* `--cuda-graph-trace=node`: Attributes time to kernels inside CUDA graphs, providing more accurate profiling for graph-enabled operations.
* `--sample=none`, `--trace=cuda,nvtx`: Configures the type of data collected, focusing on CUDA API calls and NVTX ranges.

#### Output Analysis
After profiling, `profile.sh` uses `nsys stats` to generate reports:
* **Top kernels**: Lists the CUDA kernels by total execution time [profile.sh:43-46]().
* **NVTX ranges**: Shows the duration of NVTX (NVIDIA Tools Extension) ranges, which are used to mark logical sections of code [profile.sh:49-50]().
* **Kernel groups**: Exports the Nsys report to an SQLite database [profile.sh:54-55]() and then queries it to group kernels by functionality (e.g., `matmul`, `ppo_loss`, `mingru`, `muon`, `env`, `copy_cast`, `sample`, `advantage`, `prio_replay`, `decoder_grad`, `state_util`, `nccl`) [profile.sh:58-110](). This provides a high-level overview of where GPU time is spent.
* **Ungrouped leftovers**: Lists kernels that didn't fit into predefined groups, helping identify unclassified or unexpected GPU activity [profile.sh:114-137]().

#### Kernel Grouping Logic
The script uses SQL `LIKE` clauses to categorize kernels based on their names. For example, any kernel name containing `gemm`, `cublasLt`, `ampere_bf16`, `hopper%gemm`, `xmma`, `Kernel2`, `splitK`, or `splitk` is grouped under `matmul` [profile.sh:68-72](). This heuristic-based grouping provides actionable insights into performance bottlenecks.

```mermaid
graph TD
    A[Start profile.sh] --> B{Check for ./puffer binary};
    B -- No --> C[Build ./puffer for ENV_NAME];
    B -- Yes --> D[Execute nsys profile];
    D -- Captures CUDA/NVTX trace --> E[Generate .nsys-rep file];
    E --> F[nsys stats --report cuda_gpu_kern_sum];
    F --> G[Display Top Kernels by Total Time];
    E --> H[nsys stats --report nvtx_sum];
    H --> I[Display NVTX Ranges];
    E --> J[nsys export --type=sqlite];
    J --> K[Generate .sqlite database];
    K --> L[sqlite3 query for Kernel Groups];
    L --> M[Display Kernel Groups (matmul, ppo_loss, mingru, etc.)];
    K --> N[sqlite3 query for Ungrouped Leftovers];
    N --> O[Display Ungrouped Kernels];
    O --> P[End];

    subgraph Nsys Profiling
        D
        E
        F
        H
        J
    end

    subgraph SQL Analysis
        K
        L
        N
    end
```
**Title: `profile.sh` Workflow**
Sources:
* [profile.sh:1-141]()

### `tests/profile_kernels.cu` Microbenchmarks

The `tests/profile_kernels.cu` file [tests/profile_kernels.cu:1-1398]() contains C++/CUDA code for microbenchmarking individual kernels. This is distinct from `profile.sh` which profiles an entire training run. This file allows for isolated performance measurement of specific CUDA functions.

#### Kernel Profiling Mechanism
The `profile_kernel` function [tests/profile_kernels.cu:83-104]() is a utility to measure the execution time of a given CUDA kernel. It performs a warm-up phase, then uses `cudaEvent_t` to precisely time multiple iterations of the kernel, and finally reports the average execution time. It also uses `cudaProfilerStart()` and `cudaProfilerStop()` to mark the region for Nsight Systems if `profile.sh` is used.

#### Specific Kernel Benchmarks
The file defines functions to profile various kernels:
* `profile_mingrugate` [tests/profile_kernels.cu:146-154](): Benchmarks the `mingru_gate` kernel.
* `profile_fusedscan` [tests/profile_kernels.cu:209-217](): Benchmarks the `PrefixScan` forward and backward passes.
* `profile_samplelogits` [tests/profile_kernels.cu:300-308](): Benchmarks the `sample_logits` kernel for action sampling.
* `profile_ppoloss` [tests/profile_kernels.cu:360-368](): Benchmarks the fused PPO loss forward and backward kernel.
* `profile_im2col` [tests/profile_kernels.cu:420-428](): Benchmarks `im2col` and `col2im` operations, relevant for convolutional layers.
* `profile_minimalenc` [tests/profile_kernels.cu:480-488](): Benchmarks core operations of the minimal entity encoder.
* `profile_envspeed` [tests/profile_kernels.cu:540-548](): Benchmarks the environment step throughput.

```mermaid
graph TD
    A[profile_kernels.cu] --> B{main function};
    B -- Parses arguments --> C{Select Profile Type};

    subgraph Kernel Microbenchmarks
        C -- "mingrugate" --> D[profile_mingrugate];
        C -- "fusedscan" --> E[profile_fusedscan];
        C -- "samplelogits" --> F[profile_samplelogits];
        C -- "ppoloss" --> G[profile_ppoloss];
        C -- "im2col" --> H[profile_im2col];
        C -- "minimalenc" --> I[profile_minimalenc];
        C -- "envspeed" --> J[profile_envspeed];
        C -- "all" --> K[Run all profiles];
    end

    D --> L[create_mingrugate];
    E --> M[create_fusedscan];
    F --> N[create_samplelogits];
    G --> O[create_ppoloss];
    H --> P[create_im2col];
    I --> Q[create_minimalenc];
    J --> R[create_envspeed];

    L,M,N,O,P,Q,R --> S[profile_kernel];
    S --> T[CUDA Warmup];
    S --> U[cudaProfilerStart];
    S --> V[cudaEventRecord Start];
    S --> W[Loop TIMING_ITERS times];
    W --> X[Execute Kernel (e.g., run_mingrugate)];
    W --> Y[cudaEventRecord Stop];
    Y --> Z[cudaEventSynchronize Stop];
    Z --> AA[cudaProfilerStop];
    AA --> BB[Calculate Elapsed Time];
    BB --> CC[print_timing];
```
**Title: `profile_kernels.cu` Microbenchmarking Flow**
Sources:
* [tests/profile_kernels.cu:1-1398]()

---

# Page: Constellation Sweep Visualizer

# Constellation Sweep Visualizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/slimevolley.ini](config/slimevolley.ini)
- [ocean/slimevolley/slimevolley.h](ocean/slimevolley/slimevolley.h)
- [resources/constellation/blur_100.fs](resources/constellation/blur_100.fs)
- [resources/constellation/blur_100.vs](resources/constellation/blur_100.vs)
- [resources/constellation/blur_330.fs](resources/constellation/blur_330.fs)
- [resources/constellation/blur_330.vs](resources/constellation/blur_330.vs)
- [resources/constellation/experiments.ini](resources/constellation/experiments.ini)
- [resources/constellation/point_particle_100.fs](resources/constellation/point_particle_100.fs)
- [resources/constellation/point_particle_100.vs](resources/constellation/point_particle_100.vs)
- [resources/constellation/point_particle_330.fs](resources/constellation/point_particle_330.fs)
- [resources/constellation/point_particle_330.vs](resources/constellation/point_particle_330.vs)
- [resources/shared/Roboto-Italic.ttf](resources/shared/Roboto-Italic.ttf)
- [resources/trailer/PufferNet.png](resources/trailer/PufferNet.png)
- [resources/trailer/glow_330.fs](resources/trailer/glow_330.fs)
- [src/constellation.c](src/constellation.c)

</details>



The Constellation Sweep Visualizer is an interactive 2D/3D tool designed to analyze and navigate high-dimensional hyperparameter sweep data. It utilizes t-SNE (t-Distributed Stochastic Neighbor Embedding) to project complex training configurations into a visual manifold, identifies Pareto-optimal training runs, and renders them using a high-performance C-based engine with custom GLSL shaders.

## System Architecture

The visualizer operates in two stages: a data aggregation and processing stage that generates an `experiments.ini` file, and a C/Raylib-based interactive renderer.

### Data Flow Overview

The following diagram illustrates the transformation of raw training logs into the interactive "constellation" view.

**Constellation Data Pipeline**
```mermaid
graph TD
    subgraph "Data Aggregation (C)"
        A[Log Directories] --> |"scans for logs"| B{constellation.c --cache_data}
        B --> |"parses logs, extracts metrics"| C[Table Data Structure]
        C --> |"writes to INI format"| D[resources/constellation/experiments.ini]
    end

    subgraph "Renderer (C / Raylib)"
        D --> |"ini_parse()"| E[constellation.c (main)]
        E --> |"draw_stars()"| F[GLSL Shaders]
        F --> |"Point Sprites"| G[Interactive Display]
    end
```

Sources: `[src/constellation.c:115-246]()`, `[src/constellation.c:191-224]()`, `[resources/constellation/experiments.ini:1-16]()`

---

## Data Aggregation (`constellation.c --cache_data`)

The `constellation.c` executable, when run with the `--cache_data` flag, acts as a data aggregation tool. It scans log directories, parses `ini` log files, and consolidates relevant metrics and hyperparameters into a single `experiments.ini` file. This replaces the previous Python-based preprocessing step.

### `Table` Data Structure
The core data structure for holding aggregated data is `Table` [src/constellation.c:10-16]().
```c
typedef struct {
    char name[64];
    int rows;
    int cols;
    char* labels[PUF_TABLE_MAX_COLS];
    float* values;
} Table;
```
*   `name`: Identifier for the table.
*   `rows`: Number of data entries (e.g., number of experiments).
*   `cols`: Number of metrics/hyperparameters.
*   `labels`: Array of strings for column headers.
*   `values`: A flattened `float` array storing the actual data, indexed as `values[row * cols + col]` [src/constellation.c:100]().

Helper functions manage `Table` operations:
*   `table_strdup`: Duplicates a string for label storage [src/constellation.c:18-26]().
*   `table_col`: Finds the index of a column by its label [src/constellation.c:29-36]().
*   `table_add_col`: Adds a new column to the table, reallocating and copying data [src/constellation.c:38-59]().
*   `table_require_col`: Ensures a column exists, exiting if not [src/constellation.c:61-68]().
*   `table_ensure_col`: Adds a column if it doesn't exist [src/constellation.c:70-76]().
*   `table_resize_rows`: Adjusts the number of rows, reallocating and copying data [src/constellation.c:78-97]().
*   `table_set`, `table_get`: Accesses values at a specific row and column [src/constellation.c:99-105]().
*   `table_free`: Deallocates memory associated with a table [src/constellation.c:107-113]().

### Log Parsing and Aggregation
The `load_ini_log` function [src/constellation.c:192-246]() is central to this process. It reads individual `ini` log files (e.g., `log.ini` within a sweep directory) and populates `Dict` (for scalar values) and `Table` (for metric lists) structures.
*   It iterates through lines, identifying sections (e.g., `[metrics]`, `[config]`) and key-value pairs [src/constellation.c:199-225]().
*   For `[metrics]` sections, it parses comma-separated float lists into `float*` arrays and adds them as columns to the `metrics` table [src/constellation.c:226-246]().
*   It handles special key transformations using `key_to_cache` to standardize names (e.g., `config.base.key` becomes `key`, `config.section.key` becomes `section/key`) [src/constellation.c:150-167]().
*   A predefined list of `EXTRA_KEYS` [src/constellation.c:120-137]() ensures important hyperparameters are extracted.

### Output to `experiments.ini`
After processing all log files, the aggregated data is written to `resources/constellation/experiments.ini`. This file contains sections for each environment, with keys representing metrics or hyperparameters, and values as comma-separated lists of floats, one entry per experiment.

Example `experiments.ini` content:
```ini
[boxoban]
SPS = 4423782,14183518,...
agent_steps = 3.99769592,29.8844166,...
uptime = 0.807554305,2.2587471,...
epoch = 61,228,126.14286,...
env/perf = 3.81519203e-05,9.53470662e-05,...
env/score = 3.81519203e-05,9.53470662e-05,...
env/episode_return = -0.912258208,-0.904509902,...
env/episode_length = 149.998322,149.992462,...
env/targets_hit = 0.350662023,0.381197572,...
env/n = 17767.666,10488,...
importance = 0.999998152,0.999999166,...
util/gpu_percent = 66,99,85.1428604,...
util/vram_used_gb = 1.63513184,1.78741455,...
```
Sources: `[src/constellation.c:10-113]()`, `[src/constellation.c:120-167]()`, `[src/constellation.c:192-246]()`, `[resources/constellation/experiments.ini:1-16]()`

---

## Interactive Renderer (`constellation.c`)

The renderer is a standalone C application built on **Raylib**. It provides a 3D environment where training runs are represented as "stars" in a constellation.

### Rendering Engine
The visualizer uses a custom shader-based approach to render thousands of points efficiently.
*   **Data Structures**: The `Dataset`, `Env`, and `Hyper` structs store the parsed `experiments.ini` data [src/constellation.c:120-136]().
*   **Coordinate Mapping**: Points are mapped to 3D coordinates based on selected axes (e.g., Cost vs. Score vs. Hyperparameter). The `scale_val` and `unscale_val` functions handle Linear, Log, and Logit scaling for axes [src/constellation.c:214-235]().
*   **Vertex Layout**: Data is passed to shaders via a `Glyph` or `Point` struct containing spatial and color information [src/constellation.c:93-108]().

### GLSL Shaders
The "star" effect is achieved through specialized vertex and fragment shaders located in `resources/constellation/`.

| Shader File | Purpose | Key Logic |
|:---|:---|:---|
| `point_particle_330.vs` | Vertex Processing | Calculates `gl_PointSize` using a `twinkle` function based on point index and time `[resources/constellation/point_particle_330.vs:16-40]()`. |
| `point_particle_330.fs` | Fragment Processing | Generates a star-like texture with a core, corona, and diffraction spikes using exponential falloff `[resources/constellation/point_particle_330.fs:12-28]()`. |
| `blur_330.vs` | Blur Vertex Shader | Standard vertex shader for post-processing blur effect `[resources/constellation/blur_330.vs:1-26]()`. |
| `blur_330.fs` | Blur Fragment Shader | Applies a blur effect to the rendered scene. |

The `twinkle` function in the vertex shader [resources/constellation/point_particle_330.vs:16-23]() adds dynamic size variation to the points, creating a twinkling effect. The fragment shader [resources/constellation/point_particle_330.fs:12-28]() defines the visual appearance of each point as a star, with a bright core, a softer mid-section, a corona, and subtle spikes.

### UI and Controls
The visualizer integrates `raygui.h` for control panels [src/constellation.c:10]().
*   **Axis Selection**: Users can dynamically change which hyperparameter or metric is mapped to the X, Y, and Z axes.
*   **Camera**: A custom orbital camera (`CustomUpdateCamera`) allows users to fly through the hyperparameter manifold using mouse wheel and keyboard shortcuts [src/constellation.c:39-48]().
*   **Tooltips**: The `Tooltip` struct tracks active hover states to display specific hyperparameter values and training metrics [src/constellation.c:110-118]().

Sources: `[src/constellation.c:1-188]()`, `[resources/constellation/point_particle_330.vs:1-42]()`, `[resources/constellation/point_particle_330.fs:1-29]()`, `[resources/constellation/blur_330.vs:1-26]()`, `[resources/constellation/blur_330.fs]()`

---

## Trailer/Visual Effects System (`trailer.c`)

A related subsystem, `trailer.c`, provides advanced cinematic effects for the constellation, including gravity-based spiral and nova simulations.

*   **Spiral Physics**: Stars are integrated toward a center using a gravitational constant `SPIRAL_GM` and differential rotation `SPIRAL_OMEGA_R` `[trailer/trailer.c:89-96, 144-152]()`.
*   **Nova Explosion**: An outward repulsion force (`NOVA_GM`) causes stars to fly straight outward from the epicenter `[trailer/trailer.c:141, 155-162]()`.
*   **Star Distribution**: Stars are distributed across dense, fade, and outer zones using area-weighted sampling to maintain visual density `[trailer/trailer.c:97-139]()`.

Sources: `[trailer/trailer.c:89-162]()`

---

## Build and Execution

The visualizer is typically compiled and run as a standalone tool.

### Execution Flow
1.  **Generate Logs**: Run a hyperparameter sweep using the PufferLib sweep system, which generates `log.ini` files in `logs/`.
2.  **Cache Data**: Run `./build.sh constellation --cache_data`. This command compiles `src/constellation.c` with `PUFFER_CACHE_DATA` defined and executes it. The tool:
    *   Scans `logs/` for `log.ini` files.
    *   Parses these `ini` files to extract metrics and hyperparameters.
    *   Aggregates this data into a `Table` structure.
    *   Outputs `resources/constellation/experiments.ini` with the consolidated data.
3.  **Visualize**: Run `./build.sh constellation`. This compiles and executes `src/constellation.c` without the `--cache_data` flag. The tool then:
    *   Parses `resources/constellation/experiments.ini`.
    *   Initializes the Raylib window and loads shaders.
    *   Renders the interactive 2D/3D scatter plot of experiments.

**System Entity Mapping**
```mermaid
classDiagram
    class ConstellationCacheData {
        <<executable>>
        +main(args: "--cache_data")
        +load_ini_log(path: char*, scalars: Dict*, metrics: Table*)
        +key_to_cache(out: char*, size: size_t, section: char*, key: char*)
        +Table
    }
    class ConstellationRenderer {
        <<executable>>
        +main()
        +CustomUpdateCamera()
        +draw_axes()
        +get_hyper()
        +scale_val()
    }
    class Table {
        -name: char[64]
        -rows: int
        -cols: int
        -labels: char*[PUF_TABLE_MAX_COLS]
        -values: float*
        +table_strdup(s: const char*): char*
        +table_col(table: Table*, label: const char*): int
        +table_add_col(table: Table*, label: const char*): int
        +table_ensure_col(table: Table*, label: const char*): int
        +table_resize_rows(table: Table*, rows: int)
        +table_set(table: Table*, row: int, col: int, value: float)
        +table_get(table: Table*, row: int, col: int): float
        +table_free(table: Table*)
    }
    class ShaderLogic {
        +twinkle(idx: float, t: float): float
        +gl_PointSize: float
        +exp_falloff: float
    }

    ConstellationCacheData --|> Table : uses
    ConstellationCacheData ..> "logs/*.ini" : reads
    ConstellationCacheData ..> "resources/constellation/experiments.ini" : writes
    ConstellationRenderer ..> "resources/constellation/experiments.ini" : reads
    ConstellationRenderer --|> ShaderLogic : uses
```

Sources: `[src/constellation.c:10-16]()`, `[src/constellation.c:18-113]()`, `[src/constellation.c:115-246]()`, `[src/constellation.c:191-224]()`, `[resources/constellation/point_particle_330.vs:16-23]()`

---

# Page: Glossary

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