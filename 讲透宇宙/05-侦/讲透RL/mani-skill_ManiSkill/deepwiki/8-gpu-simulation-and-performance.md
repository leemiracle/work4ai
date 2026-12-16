<!-- source: DeepWiki mcp.deepwiki.com · repo mani-skill/ManiSkill · page 8 GPU Simulation and Performance · fetched 2026-11-13 -->

# GPU Simulation and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/user_guide/concepts/gpu_simulation.md](docs/source/user_guide/concepts/gpu_simulation.md)
- [docs/source/user_guide/concepts/simulation_101.md](docs/source/user_guide/concepts/simulation_101.md)
- [docs/source/user_guide/wrappers/record.md](docs/source/user_guide/wrappers/record.md)
- [mani_skill/examples/benchmarking/README.md](mani_skill/examples/benchmarking/README.md)
- [mani_skill/examples/benchmarking/envs/isaaclab/__init__.py](mani_skill/examples/benchmarking/envs/isaaclab/__init__.py)
- [mani_skill/examples/benchmarking/envs/maniskill/__init__.py](mani_skill/examples/benchmarking/envs/maniskill/__init__.py)
- [mani_skill/examples/benchmarking/gpu_sim.py](mani_skill/examples/benchmarking/gpu_sim.py)
- [mani_skill/examples/benchmarking/plot_results.py](mani_skill/examples/benchmarking/plot_results.py)
- [mani_skill/examples/benchmarking/profiling.py](mani_skill/examples/benchmarking/profiling.py)
- [mani_skill/examples/benchmarking/scripts/maniskill.sh](mani_skill/examples/benchmarking/scripts/maniskill.sh)

</details>



ManiSkill leverages the **NVIDIA PhysX** physics engine via SAPIEN to perform massively parallelized simulation on the GPU [docs/source/user_guide/concepts/gpu_simulation.md:1-3](). This architecture allows for simulating thousands of environments simultaneously, providing high-throughput data generation for reinforcement learning and robotics research.

This page serves as a high-level parent overview of the GPU simulation architecture and benchmarking suite. For detailed implementation mechanics, see [GPU Simulation Internals](#8.1) and [Performance Benchmarking](#8.2).

---

## GPU Simulation Architecture

The core concept of ManiSkill's GPU simulation is the organization of parallel environments into **sub-scenes** within a single global PhysX scene [docs/source/user_guide/concepts/gpu_simulation.md:7-9](). Each sub-scene represents an independent workspace for a task, with poses automatically managed to be relative to the sub-scene's origin [docs/source/user_guide/concepts/gpu_simulation.md:7-12]().

### Execution Lifecycle
The GPU simulation lifecycle is divided into initialization and stepping phases:
1.  **Reconfiguration & Initialization**: Objects are loaded, and `physx_system.gpu_init()` is called to allocate GPU memory buffers [docs/source/user_guide/concepts/gpu_simulation.md:21-25]().
2.  **State Application**: Initial poses and joint states are written to GPU buffers using `gpu_apply_*` methods [docs/source/user_guide/concepts/gpu_simulation.md:26-26]().
3.  **Simulation Step**: Actions are processed into control signals and applied to the GPU. The simulation steps forward, and results are retrieved via `gpu_fetch_*` calls [docs/source/user_guide/concepts/gpu_simulation.md:35-42]().

### Data Flow Diagram: Natural Language to Code Entities

The following diagram maps high-level simulation concepts to the specific code entities and GPU buffers that implement them.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Parallel Environments"]
        B["Physics State"]
        C["Robot Control"]
        D["Observation Gathering"]
    end

    subgraph "CodeEntitySpace"
        A1["SubScenes_SimConfig_Spacing"]
        B1["physx_system.cuda_rigid_body_data"]
        C1["gpu_apply_articulation_target_position"]
        D1["gpu_fetch_articulation_qpos"]
    end

    A -->|"Implemented as"| A1
    B -->|"Stored in"| B1
    C -->|"Executed via"| C1
    D -->|"Retrieved via"| D1

    style A1 stroke-dasharray: 5 5
    style B1 stroke-dasharray: 5 5
    style C1 stroke-dasharray: 5 5
    style D1 stroke-dasharray: 5 5
```
**Sources:** [docs/source/user_guide/concepts/gpu_simulation.md:7-14](), [docs/source/user_guide/concepts/gpu_simulation.md:35-45](), [docs/source/user_guide/concepts/gpu_simulation.md:50-53]()

For a deep dive into memory tuning, partial resets, and the `BatchedRNG` system, see [GPU Simulation Internals](#8.1).

---

## Performance Benchmarking

ManiSkill includes a comprehensive suite of benchmarking tools to measure simulation and rendering throughput (FPS). The primary execution script is `gpu_sim.py`, which supports both state-based and visual observation modes [mani_skill/examples/benchmarking/gpu_sim.py:21-38]().

### Benchmarking Utilities
*   **`Profiler`**: A utility class tracking CPU/GPU memory usage via `pynvml` and calculating Frames Per Second (FPS) and Parallel Steps Per Second (PSPS) [mani_skill/examples/benchmarking/profiling.py:23-46]().
*   **Benchmark Environments**: Standardized environments such as `FrankaPickCubeBenchmark-v1` and `CartpoleBalanceBenchmark-v1` [mani_skill/examples/benchmarking/gpu_sim.py:18-18]().
*   **Visualization**: The `plot_results.py` script generates comparative performance graphs [mani_skill/examples/benchmarking/plot_results.py:24-27]().

### System Mapping: Benchmarking Components

```mermaid
graph LR
    subgraph "BenchmarkingWorkflow"
        Run["RunBenchmark"]
        Track["TrackMetrics"]
        Vis["VisualizeResults"]
    end

    subgraph "CodeImplementation"
        RunCode["gpu_sim.py"]
        TrackCode["profiling.py_Profiler"]
        VisCode["plot_results.py"]
    end

    Run --> RunCode
    Track --> TrackCode
    Vis --> VisCode

    RunCode -->|"Uses"| TrackCode
    TrackCode -->|"Saves to"| CSV["benchmark_results/*.csv"]
    CSV -->|"Input for"| VisCode
```
**Sources:** [mani_skill/examples/benchmarking/gpu_sim.py:43-44](), [mani_skill/examples/benchmarking/profiling.py:53-57](), [mani_skill/examples/benchmarking/plot_results.py:87-94]()

### Key Performance Metrics
| Metric | Description | Code Reference |
| :--- | :--- | :--- |
| **FPS** | Total frames per second across all environments | [mani_skill/examples/benchmarking/profiling.py:106-106]() |
| **PSPS** | Number of `env.step` calls per second | [mani_skill/examples/benchmarking/profiling.py:107-107]() |
| **GPU Mem** | Memory usage tracked via NVML | [mani_skill/examples/benchmarking/profiling.py:125-133]() |

For detailed benchmarking instructions, shell scripts, and published results, see [Performance Benchmarking](#8.2).

---

## Child Pages

*   **[GPU Simulation Internals](#8.1)**: Detailed look at `physx_cuda` backend, GPU buffer organization (`cuda_rigid_body_data`), and memory configuration tuning via `GPUMemoryConfig`.
*   **[Performance Benchmarking](#8.2)**: Guide to using `gpu_sim.py`, running the benchmark matrix, and interpreting results compared to Isaac Lab.

---

