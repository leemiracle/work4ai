<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/mujoco_playground · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mujoco_playground/__init__.py](mujoco_playground/__init__.py)
- [mujoco_playground/docs/index.rst](mujoco_playground/docs/index.rst)
- [mujoco_playground/docs/sim2real.rst](mujoco_playground/docs/sim2real.rst)
- [mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md](mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md)

</details>



MuJoCo Playground is a suite of robot environments, reinforcement learning tasks, and hardware workflows built on the REAF simulation framework (`reaf-sim`), leveraging PyTorch and MuJoCo Warp for high-throughput, GPU-accelerated simulation and reinforcement learning [README.md:1-9](). The codebase supports end-to-end robotic applications ranging from large-batch training to real-hardware deployment, while preserving a frozen legacy JAX/MJX snapshot under `rss2025/` for historical continuity [README.md:11-53]().

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        NP["MuJoCo Playground Suite"]
        SIM["reaf-sim Simulation Framework"]
        TRAIN["RSL-RL Training Stack"]
        DEPLOY["Real-Hardware Deployment & Teleop"]
        LEGACY["Legacy JAX/MJX Snapshot"]
    end

    subgraph CodeSpace["Code Entity Space"]
        subgraph ReafPkg["Simulation Core"]
            RFS["third_party/reaf_sim"]
            SRC["mujoco_playground/_src/"]
        end
        subgraph RlPkg["RL Training"]
            RSL["mujoco_playground/rl/rsl_rl"]
        end
        subgraph TaskPkg["Tasks & Robots"]
            TSK["mujoco_playground/tasks"]
            ROB["mujoco_playground/robots"]
        end
        subgraph LegacyPkg["Legacy Snapshot"]
            RSS["rss2025/"]
        end
    end

    NP --> SIM
    NP --> TRAIN
    NP --> DEPLOY
    NP --> LEGACY

    SIM --> RFS
    SIM --> SRC
    TRAIN --> RSL
    DEPLOY --> TSK
    DEPLOY --> ROB
    LEGACY --> RSS

    classDef default fill:#ffffff,stroke:#000000,stroke-width:1px;
```
*Figure 1: Conceptual bridge connecting high-level architectural components of MuJoCo Playground to their underlying code structures.*

**Sources:** [README.md:1-53]()

## Core Architecture and Workflows

The current iteration of MuJoCo Playground transitions away from the legacy JAX/MJX stack to a high-performance PyTorch and MuJoCo Warp implementation powered by `reaf-sim` [README.md:1-9](). Key subsystems include:

- **Simulation & Environment Suite**: Built on `reaf-sim` and MuJoCo Warp, offering batched parallel execution for control, manipulation, and whole-body tracking tasks [README.md:1-13]().
- **Reinforcement Learning**: Employs [RSL-RL](https://github.com/leggedrobotics/rsl_rl) for large-batch GPU training with state and vision observations [README.md:13]().
- **Sim-to-Real and Hardware Integration**: Provides unified task execution layers that run identically in simulation (`--mode=sim`) and on physical hardware (`--mode=real`), supported by episodic MCAP logging and Rerun visualization [README.md:14-16](), [mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md:48-95]().
- **Agentic & Teleoperation Workflows**: Features VLM-driven agent loops and leader-follower teleoperation for platforms like the SO-101 arm and I2RT YAM [README.md:14-17]().

```mermaid
graph LR
    subgraph "Public API & Entry Points"
        INIT["mujoco_playground/__init__.py"]
        ASSET["mujoco_playground/asset.py"]
        PATHS["mujoco_playground/paths.py"]
    end

    subgraph "Subsystems"
        ROBOTS["mujoco_playground/robots/"]
        TASKS["mujoco_playground/tasks/"]
        RL["mujoco_playground/rl/"]
        REAL["mujoco_playground/real/"]
    end

    INIT --> ASSET
    INIT --> PATHS
    INIT --> ROBOTS
    INIT --> TASKS
    INIT --> RL
    INIT --> REAL
```
*Figure 2: Package organization showing public entry points and core functional directories.*

**Sources:** [mujoco_playground/__init__.py:17-21](), [README.md:1-17]()

---

## 1.1. Installation and Setup

For step-by-step instructions on installing MuJoCo Playground with `uv` or `pip`, Python 3.12–3.13 requirements, optional dependency extras (`rl`, `real`, `identify`, `feetech`, `i2rt`, `so101`, `yam`), CUDA/CPU dependency groups, Makefile targets, and verifying your installation, see [Installation and Setup](#1.1).

**Sources:** [README.md:55-127](), [mujoco_playground/docs/index.rst:7-24]()

---

## 1.2. Package Structure

For detailed documentation on the repository layout—including `mujoco_playground/_src`, `robots`, `tasks`, `rl`, `real`, `docs`, the vendored `third_party/reaf_sim` framework, profiling utilities, and the frozen legacy `rss2025/` snapshot—as well as the public API surface exposed in `mujoco_playground/__init__.py`, `asset.py`, `paths.py`, and `wrapper.py`, see [Package Structure](#1.2).

**Sources:** [mujoco_playground/__init__.py:15-21](), [README.md:1-54]()

---

