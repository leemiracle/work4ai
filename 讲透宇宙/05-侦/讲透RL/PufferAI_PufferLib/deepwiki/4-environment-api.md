<!-- source: DeepWiki mcp.deepwiki.com · repo PufferAI/PufferLib · page 4 Environment API · fetched 2026-11-13 -->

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

