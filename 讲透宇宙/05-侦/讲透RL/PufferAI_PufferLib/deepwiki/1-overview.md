<!-- source: DeepWiki mcp.deepwiki.com · repo PufferAI/PufferLib · page 1 Overview · fetched 2026-11-13 -->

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

