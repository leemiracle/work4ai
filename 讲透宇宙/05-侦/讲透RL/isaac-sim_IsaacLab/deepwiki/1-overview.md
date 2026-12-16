<!-- source: DeepWiki mcp.deepwiki.com · repo isaac-sim/IsaacLab · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [VERSION](VERSION)
- [apps/isaaclab.python.headless.kit](apps/isaaclab.python.headless.kit)
- [apps/isaaclab.python.headless.rendering.kit](apps/isaaclab.python.headless.rendering.kit)
- [apps/isaaclab.python.kit](apps/isaaclab.python.kit)
- [apps/isaaclab.python.rendering.kit](apps/isaaclab.python.rendering.kit)
- [apps/isaaclab.python.xr.openxr.headless.kit](apps/isaaclab.python.xr.openxr.headless.kit)
- [apps/isaaclab.python.xr.openxr.kit](apps/isaaclab.python.xr.openxr.kit)
- [docs/index.rst](docs/index.rst)
- [docs/source/_static/demos/multi_asset.jpg](docs/source/_static/demos/multi_asset.jpg)
- [docs/source/concepts/reinforcement_learning.rst](docs/source/concepts/reinforcement_learning.rst)
- [docs/source/how-to/configure_rendering.rst](docs/source/how-to/configure_rendering.rst)
- [docs/source/how-to/haply_teleoperation.rst](docs/source/how-to/haply_teleoperation.rst)
- [docs/source/how-to/index.rst](docs/source/how-to/index.rst)
- [docs/source/how-to/multi_asset_spawning.rst](docs/source/how-to/multi_asset_spawning.rst)
- [docs/source/how-to/record_animation.rst](docs/source/how-to/record_animation.rst)
- [docs/source/refs/release_notes.rst](docs/source/refs/release_notes.rst)
- [source/isaaclab/docs/CHANGELOG.rst](source/isaaclab/docs/CHANGELOG.rst)
- [source/isaaclab/pyproject.toml](source/isaaclab/pyproject.toml)
- [source/isaaclab_newton/docs/CHANGELOG.rst](source/isaaclab_newton/docs/CHANGELOG.rst)
- [source/isaaclab_newton/pyproject.toml](source/isaaclab_newton/pyproject.toml)
- [source/isaaclab_ov/docs/CHANGELOG.rst](source/isaaclab_ov/docs/CHANGELOG.rst)
- [source/isaaclab_ov/pyproject.toml](source/isaaclab_ov/pyproject.toml)
- [source/isaaclab_physx/docs/CHANGELOG.rst](source/isaaclab_physx/docs/CHANGELOG.rst)
- [source/isaaclab_physx/pyproject.toml](source/isaaclab_physx/pyproject.toml)
- [source/isaaclab_tasks/docs/CHANGELOG.rst](source/isaaclab_tasks/docs/CHANGELOG.rst)
- [source/isaaclab_tasks/pyproject.toml](source/isaaclab_tasks/pyproject.toml)
- [source/isaaclab_visualizers/docs/CHANGELOG.rst](source/isaaclab_visualizers/docs/CHANGELOG.rst)
- [source/isaaclab_visualizers/pyproject.toml](source/isaaclab_visualizers/pyproject.toml)

</details>



Isaac Lab is a GPU-accelerated robotics simulation and learning framework built to unify and simplify robotics research workflows such as reinforcement learning, imitation learning, and motion planning [README.md:20-27](). Isaac Lab introduces a flexible multi-backend architecture supporting PhysX, OVPhysX, and the Newton physics engine [docs/index.rst:10-15](), pluggable renderers and visualizers [README.md:20-25](), and a unified `isaaclab` CLI [source/isaaclab/pyproject.toml:27-31]().

**Scope**: This page introduces Isaac Lab at the highest level as a parent overview. For detailed technical information and deep dives into specific subsystems, refer to the child pages:
- [System Architecture and Extensions](#1.1) — Detailed examination of the uv workspace, extension modules (`isaaclab`, `isaaclab_physx`, `isaaclab_ov`, `isaaclab_newton`, `isaaclab_tasks`, `isaaclab_rl`, `isaaclab_visualizers`, `isaaclab_teleop`, `isaaclab_mimic`, `isaaclab_assets`, `isaaclab_contrib`, `isaaclab_experimental`, `isaaclab_ppisp`), and dependency layering.
- [Key Features and Capabilities](#1.2) — Comprehensive overview of manager-based and direct environments, multi-backend physics, domain randomization, multi-framework RL, and task suites.
- [Multi-Backend Architecture](#1.3) — In-depth coverage of the factory-based separation of core APIs from backend implementations, physics/renderer resolution, Scene Data Provider (SDP), and backend-neutral asset/sensor APIs.

---

## High-Level System Overview

The framework is structured around a modular workspace where core simulation abstractions interact with interchangeable physics backends and pluggable renderers [README.md:20-25]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        CLI["Unified CLI"]
        CoreSim["Core Simulation & Context"]
        PhysicsBackends["Multi-Backend Physics"]
        PluggableRenderers["Pluggable Renderers & Visualizers"]
    end
    
    subgraph "Code Entity Space"
        CLIEnt["isaaclab.cli:cli<br/>source/isaaclab/pyproject.toml"]
        SimCtx["SimulationContext<br/>source/isaaclab/isaaclab/sim/simulation_context.py"]
        Backends["PhysxManager / OVPhysxManager / NewtonManager<br/>isaaclab_physx / isaaclab_newton"]
        Renderers["BaseRenderer / RenderContext<br/>isaaclab.renderers"]
    end
    
    CLI --> CLIEnt
    CoreSim --> SimCtx
    PhysicsBackends --> Backends
    PluggableRenderers --> Renderers
```
Sources: [source/isaaclab/pyproject.toml:27-31](), [docs/index.rst:10-15]()

---

## Core Simulation and CLI Workflow

Execution, training, and evaluation are driven through the unified `isaaclab` command-line interface [source/isaaclab/pyproject.toml:27-31](), which resolves runtime configurations and initializes the simulation lifecycle.

```mermaid
graph TB
    subgraph "Command Line Interface"
        LaunchCLI["isaaclab train / play / zero_agent / random_agent<br/>isaaclab.cli:cli"]
    end
    
    subgraph "Initialization and Launch"
        LaunchSim["launch_simulation()<br/>source/isaaclab/isaaclab/app/app_launcher.py"]
        KitLauncher["KitLauncher<br/>isaaclab_physx.app.KitLauncher"]
    end
    
    subgraph "Execution Context"
        SimCtx["SimulationContext<br/>source/isaaclab/isaaclab/sim/simulation_context.py"]
        BackendReg["Backend Registry<br/>get_or_create_backend()"]
    end
    
    LaunchCLI --> LaunchSim
    LaunchSim --> KitLauncher
    KitLauncher --> SimCtx
    SimCtx --> BackendReg
```
Sources: [source/isaaclab/pyproject.toml:27-31](), [README.md:20-27]()

---

## Child Pages & Further Reading

For detailed information on each sub-topic, consult the corresponding child pages:
- [System Architecture and Extensions](#1.1)
- [Key Features and Capabilities](#1.2)
- [Multi-Backend Architecture](#1.3)

Sources: [docs/index.rst:13-16](), [README.md:33-42]()

---

