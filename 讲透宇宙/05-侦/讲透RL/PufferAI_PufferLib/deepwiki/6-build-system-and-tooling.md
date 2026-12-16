<!-- source: DeepWiki mcp.deepwiki.com · repo PufferAI/PufferLib · page 6 Build System and Tooling · fetched 2026-11-13 -->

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

