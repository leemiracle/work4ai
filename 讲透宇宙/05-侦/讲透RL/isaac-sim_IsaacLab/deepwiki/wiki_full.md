# Page: Overview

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

# Page: System Architecture and Extensions

# System Architecture and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/refs.bib](docs/source/_static/refs.bib)
- [docs/source/api/index.rst](docs/source/api/index.rst)
- [docs/source/api/lab_newton/isaaclab_newton.physics.rst](docs/source/api/lab_newton/isaaclab_newton.physics.rst)
- [pyproject.toml](pyproject.toml)
- [scripts/tools/check_instanceable.py](scripts/tools/check_instanceable.py)
- [source/isaaclab/docs/CHANGELOG.rst](source/isaaclab/docs/CHANGELOG.rst)
- [source/isaaclab/isaaclab/actuators/newton/adapter.py](source/isaaclab/isaaclab/actuators/newton/adapter.py)
- [source/isaaclab/isaaclab/assets/articulation/ordering_resolvers.py](source/isaaclab/isaaclab/assets/articulation/ordering_resolvers.py)
- [source/isaaclab/pyproject.toml](source/isaaclab/pyproject.toml)
- [source/isaaclab/test/cli/test_uv_run_pyproject.py](source/isaaclab/test/cli/test_uv_run_pyproject.py)
- [source/isaaclab/test/sim/test_newton_manager_visualization_state.py](source/isaaclab/test/sim/test_newton_manager_visualization_state.py)
- [source/isaaclab_assets/isaaclab_assets/robots/arl_robot_1.py](source/isaaclab_assets/isaaclab_assets/robots/arl_robot_1.py)
- [source/isaaclab_contrib/docs/README.md](source/isaaclab_contrib/docs/README.md)
- [source/isaaclab_contrib/isaaclab_contrib/__init__.py](source/isaaclab_contrib/isaaclab_contrib/__init__.py)
- [source/isaaclab_contrib/isaaclab_contrib/actuators/__init__.py](source/isaaclab_contrib/isaaclab_contrib/actuators/__init__.py)
- [source/isaaclab_contrib/isaaclab_contrib/assets/__init__.py](source/isaaclab_contrib/isaaclab_contrib/assets/__init__.py)
- [source/isaaclab_contrib/isaaclab_contrib/assets/multirotor/__init__.py](source/isaaclab_contrib/isaaclab_contrib/assets/multirotor/__init__.py)
- [source/isaaclab_contrib/isaaclab_contrib/assets/multirotor/multirotor_cfg.py](source/isaaclab_contrib/isaaclab_contrib/assets/multirotor/multirotor_cfg.py)
- [source/isaaclab_contrib/isaaclab_contrib/assets/multirotor/multirotor_data.py](source/isaaclab_contrib/isaaclab_contrib/assets/multirotor/multirotor_data.py)
- [source/isaaclab_contrib/isaaclab_contrib/mdp/__init__.py](source/isaaclab_contrib/isaaclab_contrib/mdp/__init__.py)
- [source/isaaclab_contrib/isaaclab_contrib/mdp/actions/__init__.py](source/isaaclab_contrib/isaaclab_contrib/mdp/actions/__init__.py)
- [source/isaaclab_contrib/isaaclab_contrib/mdp/actions/thrust_actions.py](source/isaaclab_contrib/isaaclab_contrib/mdp/actions/thrust_actions.py)
- [source/isaaclab_contrib/isaaclab_contrib/mdp/actions/thrust_actions_cfg.py](source/isaaclab_contrib/isaaclab_contrib/mdp/actions/thrust_actions_cfg.py)
- [source/isaaclab_contrib/test/custom_coupling/test_manager.py](source/isaaclab_contrib/test/custom_coupling/test_manager.py)
- [source/isaaclab_newton/docs/CHANGELOG.rst](source/isaaclab_newton/docs/CHANGELOG.rst)
- [source/isaaclab_newton/isaaclab_newton/cloner/newton_clone_utils.py](source/isaaclab_newton/isaaclab_newton/cloner/newton_clone_utils.py)
- [source/isaaclab_newton/isaaclab_newton/cloner/replicate.py](source/isaaclab_newton/isaaclab_newton/cloner/replicate.py)
- [source/isaaclab_newton/isaaclab_newton/physics/__init__.pyi](source/isaaclab_newton/isaaclab_newton/physics/__init__.pyi)
- [source/isaaclab_newton/isaaclab_newton/physics/newton_manager.py](source/isaaclab_newton/isaaclab_newton/physics/newton_manager.py)
- [source/isaaclab_newton/isaaclab_newton/physics/newton_manager_cfg.py](source/isaaclab_newton/isaaclab_newton/physics/newton_manager_cfg.py)
- [source/isaaclab_newton/pyproject.toml](source/isaaclab_newton/pyproject.toml)
- [source/isaaclab_newton/test/cloner/test_newton_builder_world_hook.py](source/isaaclab_newton/test/cloner/test_newton_builder_world_hook.py)
- [source/isaaclab_newton/test/cloner/test_rename_builder_labels.py](source/isaaclab_newton/test/cloner/test_rename_builder_labels.py)
- [source/isaaclab_newton/test/physics/test_newton_manager_abstraction.py](source/isaaclab_newton/test/physics/test_newton_manager_abstraction.py)
- [source/isaaclab_ov/docs/CHANGELOG.rst](source/isaaclab_ov/docs/CHANGELOG.rst)
- [source/isaaclab_ov/pyproject.toml](source/isaaclab_ov/pyproject.toml)
- [source/isaaclab_physx/docs/CHANGELOG.rst](source/isaaclab_physx/docs/CHANGELOG.rst)
- [source/isaaclab_physx/pyproject.toml](source/isaaclab_physx/pyproject.toml)
- [source/isaaclab_tasks/docs/CHANGELOG.rst](source/isaaclab_tasks/docs/CHANGELOG.rst)
- [source/isaaclab_tasks/pyproject.toml](source/isaaclab_tasks/pyproject.toml)
- [source/isaaclab_visualizers/docs/CHANGELOG.rst](source/isaaclab_visualizers/docs/CHANGELOG.rst)
- [source/isaaclab_visualizers/pyproject.toml](source/isaaclab_visualizers/pyproject.toml)
- [tools/wheel_builder/uv-overrides.txt](tools/wheel_builder/uv-overrides.txt)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope
This page details Isaac Lab's modular extension architecture, explaining how the framework is organized into a `uv`-managed workspace of independent extensions, their dependency layering, and how core APIs decouple from physics and rendering backends.

Sources: [pyproject.toml:23-35](), [source/isaaclab/pyproject.toml:1-41](), [source/isaaclab_newton/pyproject.toml:1-39]()

---

## uv Workspace and Extension Inventory
Isaac Lab is organized as a workspace of modular extensions, each distributed as an independent Python package managed via `uv`. The root workspace configuration explicitly defines all member packages and their local editable sources [pyproject.toml:23-35]().

| Extension | Purpose | Key Dependencies |
|-----------|---------|------------------|
| `isaaclab` | Core framework (assets, sensors, managers, simulation context, CLI) | PyTorch, gymnasium, warp-lang [source/isaaclab/pyproject.toml:1-41]() |
| `isaaclab_physx` | PhysX physics backend integration | `isaaclab` [source/isaaclab_physx/pyproject.toml:1-39]() |
| `isaaclab_ov` | Omniverse USD staging and OVPhysX / OVRTX rendering integrations | `isaaclab`, `ovstage` [source/isaaclab_ov/pyproject.toml:20-23]() |
| `isaaclab_newton` | Newton physics backend (MJWarp, XPBD, VBD, etc.) integration | `isaaclab` [source/isaaclab_newton/pyproject.toml:20-22]() |
| `isaaclab_tasks` | Pre-built task environments suite for robot learning | `isaaclab`, `isaaclab_assets` [source/isaaclab_tasks/pyproject.toml:20-23]() |
| `isaaclab_rl` | Multi-framework RL integration (skrl, RSL-RL, SB3, etc.) | `isaaclab` |
| `isaaclab_visualizers` | Pluggable visualizer backends (Kit, Newton GL/RTX, Rerun, Viser) | `isaaclab` [source/isaaclab_visualizers/pyproject.toml:1-39]() |
| `isaaclab_teleop` | Teleoperation devices and XR streaming support | `isaaclab` |
| `isaaclab_mimic` | Imitation learning utilities, trajectory generation, and data pools | `isaaclab`, `isaaclab_tasks` |
| `isaaclab_assets` | Pre-configured robot and object asset definitions (URDFs, USD) | `isaaclab` [source/isaaclab_tasks/pyproject.toml:20-23]() |
| `isaaclab_contrib` | Community-contributed features, experimental assets, and couplers | `isaaclab` |
| `isaaclab_experimental` | Experimental frontends, e.g., Warp MDP frontend | `isaaclab` |
| `isaaclab_ppisp` | Policy distillation and deployment support | `isaaclab` |

Sources: [pyproject.toml:23-35](), [source/isaaclab/pyproject.toml:1-41](), [source/isaaclab_newton/pyproject.toml:1-39](), [source/isaaclab_ov/pyproject.toml:20-23](), [source/isaaclab_physx/pyproject.toml:1-39](), [source/isaaclab_tasks/pyproject.toml:20-23]()

---

## Dependency Layering and Workspace Architecture
The extensions adhere to a strict dependency hierarchy. Core abstractions (`isaaclab`) remain completely independent of specific physics solvers or rendering engines, relying instead on backend adapter packages (`isaaclab_physx`, `isaaclab_ov`, `isaaclab_newton`, `isaaclab_visualizers`) to bridge abstract operations to runtime engines.

### Diagram: Workspace Dependency Layering to Code Entities
```mermaid
graph TB
    subgraph "WorkspaceRoot"
        isaaclab["isaaclab.SimulationContext"]
        
        subgraph "BackendExtensions"
            physx["isaaclab_physx.PhysxManager"]
            ov["isaaclab_ov.OvPhysxManager"]
            newton["isaaclab_newton.NewtonManager"]
            vis["isaaclab.visualizers.BaseVisualizer"]
        end
        
        subgraph "ApplicationAndTaskExtensions"
            assets["isaaclab.assets.Articulation"]
            tasks["isaaclab_tasks.ManagerBasedRLEnv"]
            rl["isaaclab_rl"]
            teleop["isaaclab_teleop"]
            mimic["isaaclab_mimic"]
            contrib["isaaclab_contrib"]
            exp["isaaclab_experimental"]
            ppisp["isaaclab_ppisp"]
        end
    end

    isaaclab --> physx
    isaaclab --> ov
    isaaclab --> newton
    isaaclab --> vis
    isaaclab --> assets
    isaaclab --> tasks
    isaaclab --> rl
    isaaclab --> teleop
    isaaclab --> mimic
    isaaclab --> contrib
    isaaclab --> exp
    isaaclab --> ppisp
    assets --> tasks
    tasks --> mimic
```

Sources: [pyproject.toml:23-35](), [source/isaaclab/pyproject.toml:1-41](), [source/isaaclab_newton/pyproject.toml:1-39](), [source/isaaclab_ov/pyproject.toml:20-23](), [source/isaaclab_physx/pyproject.toml:1-39](), [source/isaaclab_tasks/pyproject.toml:20-23]()

---

## Packaging, Entry Points, and Build System
Isaac Lab utilizes `uv` to manage the Python environment, packages, and dependency resolution. Conda and legacy shell-based installation scripts have been deprecated in favor of `uv sync` and `uv run` workflows [source/isaaclab/docs/CHANGELOG.rst:84-89]().

The primary entry point `isaaclab` is exposed via the project script configuration in `source/isaaclab/pyproject.toml`:
```toml
[project.scripts]
isaaclab = "isaaclab.cli:cli"
```
Subcommands such as `train`, `play`, and `leapp` are handled directly through this unified CLI interface without polluting the global script namespace [source/isaaclab/pyproject.toml:27-31]().

### Diagram: CLI Execution Flow to Internal Subcommands
```mermaid
graph LR
    cli["isaaclab.cli:cli"] --> train["isaaclab.cli.train:run_train"]
    cli --> play["isaaclab.cli.play:run_play"]
    cli --> leapp["isaaclab.cli.leapp:run_leapp"]
    train --> sim["isaaclab.sim:SimulationContext"]
    play --> sim
```

Sources: [pyproject.toml:23-35](), [source/isaaclab/pyproject.toml:27-31](), [source/isaaclab/docs/CHANGELOG.rst:84-89]()

---

# Page: Key Features and Capabilities

# Key Features and Capabilities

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

</details>



This page details the core features and capabilities of Isaac Lab, a GPU-accelerated robotics simulation and learning framework. It covers the architectural design and implementation details of manager-based and direct environments, multi-backend physics engines, pluggable rendering and visualization subsystems, domain randomization, multi-framework reinforcement learning (RL) integration, teleoperation and imitation learning pipelines, policy export tools, and bundled demonstration assets.

---

## 1. Environment System Paradigms

Isaac Lab provides multiple environment abstractions designed for different simulation requirements, ranging from compositional, manager-based reinforcement learning environments to high-performance direct environments and specialized multi-agent and imitation-learning wrappers.

### Environment Class Hierarchy

```mermaid
graph TB
    subgraph "Environment Base Classes"
        DirRLEnv["DirectRLEnv\n(isaaclab.envs.DirectRLEnv)"]
        MgrRLEnv["ManagerBasedRLEnv\n(isaaclab.envs.ManagerBasedRLEnv)"]
        DirMARLEnv["DirectMARLEnv\n(isaaclab.envs.DirectMARLEnv)"]
        MimicEnv["ManagerBasedRLMimicEnv\n(isaaclab_mimic.ManagerBasedRLMimicEnv)"]
    end

    subgraph "Configuration Classes"
        DirCfg["DirectRLEnvCfg"]
        MgrCfg["ManagerBasedRLEnvCfg"]
        DirMARLCfg["DirectMARLEnvCfg"]
        MimicCfg["MimicEnvCfg"]
    end
    
    DirCfg --> DirRLEnv
    MgrCfg --> MgrRLEnv
    DirMARLCfg --> DirMARLEnv
    MimicCfg --> MimicEnv
    
    MgrRLEnv --> MimicEnv

    style DirRLEnv fill:none,stroke:#000
    style MgrRLEnv fill:none,stroke:#000
    style DirMARLEnv fill:none,stroke:#000
    style MimicEnv fill:none,stroke:#000
```

Sources: [docs/index.rst:8-39](), [docs/source/refs/release_notes.rst:54-77]()

- **`ManagerBasedRLEnv`**: A compositional paradigm where modular managers (`ActionManager`, `ObservationManager`, `RewardManager`, `TerminationManager`, `EventManager`, `CommandManager`, `CurriculumManager`) govern runtime behavior.
- **`DirectRLEnv`**: Bypasses managers to execute environment logic directly within native step loops (`_get_observations()`, `_compute_rewards()`, `_step()`), maximizing GPU throughput.
- **`DirectMARLEnv`**: Extends direct control for multi-agent settings.
- **`ManagerBasedRLMimicEnv`**: Adds demonstration replay and subtask trajectory generation for imitation learning workflows.

Sources: [README.md:20-29](), [docs/source/concepts/reinforcement_learning.rst:65-94]()

---

## 2. Multi-Backend Physics Support

Isaac Lab 3.0 introduces a multi-backend architecture that decouples core environment APIs from underlying physics engines.

```mermaid
graph LR
    subgraph "Core Scene API"
        Scene["InteractiveScene\n(isaaclab.scene.InteractiveScene)"]
    end
    
    subgraph "Physics Factory"
        Factory["Physics Backend Dispatcher\n(isaaclab.devices / scene selectors)"]
    end

    subgraph "Backend Implementations"
        PhysX["Isaac Sim PhysX\n(isaaclab_physx)"]
        OVPhysX["OV PhysX\n(isaaclab_ov)"]
        Newton["Newton Engine\n(isaaclab_newton)"]
    end
    
    Scene --> Factory
    Factory -->|physics=physx| PhysX
    Factory -->|physics=ov_physx| OVPhysX
    Factory -->|physics=newton| Newton

    style Scene fill:none,stroke:#000
    style Factory fill:none,stroke:#000
    style PhysX fill:none,stroke:#000
    style OVPhysX fill:none,stroke:#000
    style Newton fill:none,stroke:#000
```

Sources: [docs/index.rst:13-29](), [docs/source/refs/release_notes.rst:54-77]()

- **Isaac Sim PhysX (`isaaclab_physx`)**: Leverages NVIDIA PhysX integrated with Isaac Sim for photo-realistic scenes, complex colliders, and full RTX rendering.
- **OV PhysX (`isaaclab_ov`)**: A lightweight PhysX wrapper providing kernel execution without a full Isaac Sim GUI installation.
- **Newton (`isaaclab_newton`)**: A standalone physics engine featuring solvers such as `MJWarp`, `XPBD`, `VBD`, `Kamino`, and `MPM`, supporting deformables and coupled rigid-soft interactions.

Sources: [README.md:20-41](), [docs/source/how-to/configure_rendering.rst:25-39]()

---

## 3. Pluggable Rendering and Visualization Subsystems

Rendering (producing camera and vision observations) is decoupled from visualization (providing interactive GUI or streaming viewports for users).

```mermaid
graph TD
    subgraph "Sensor Request"
        Cam["CameraCfg / TiledCamera"]
    end

    subgraph "Renderer Backends"
        NewtonWarp["NewtonWarpRendererCfg\n(isaaclab_newton.renderers)"]
        OVRTX["OVRTXRendererCfg\n(isaaclab_ov.renderers)"]
        IsaacRTX["IsaacRtxRendererGlobalSettingsCfg\n(isaaclab_physx.renderers)"]
    end

    subgraph "Visualizer Backends"
        KitVis["Kit Visualizer\n(--viz kit)"]
        NewtonGL["Newton GL/RTX Visualizer\n(--viz newton_gl)"]
        StreamVis["Rerun / Viser Streaming"]
    end

    Cam --> NewtonWarp
    Cam --> OVRTX
    Cam --> IsaacRTX
    
    NewtonWarp --> NewtonGL
    OVRTX --> KitVis
    IsaacRTX --> KitVis
    KitVis --> StreamVis

    style Cam fill:none,stroke:#000
    style NewtonWarp fill:none,stroke:#000
    style OVRTX fill:none,stroke:#000
    style IsaacRTX fill:none,stroke:#000
    style KitVis fill:none,stroke:#000
    style NewtonGL fill:none,stroke:#000
    style StreamVis fill:none,stroke:#000
```

Sources: [docs/source/how-to/configure_rendering.rst:25-153](), [docs/source/refs/release_notes.rst:80-92]()

- **`NewtonWarp` Renderer**: Optimized for Newton workflows, delivering high camera throughput with minimal VRAM utilization.
- **`OVRTX` Renderer**: Kit-less RTX renderer supporting path-traced or minimal shading pipelines.
- **`Isaac RTX`**: Legacy high-fidelity renderer integrated into Isaac Sim via Omniverse Kit extensions.
- **Visualizer Selectors (`--viz`)**: Options like `kit`, `newton_gl`, `rerun`, and `viser` control how environments are displayed at runtime.

Sources: [docs/source/how-to/configure_rendering.rst:17-39](), [docs/source/concepts/reinforcement_learning.rst:25-31]()

---

## 4. Domain Randomization and Event Management

Domain randomization is driven by the `EventManager`, which executes procedural modifications across distinct lifecycle hooks:

| Event Mode | Execution Timing | Typical Randomizations |
|------------|------------------|------------------------|
| `prestartup` | Prior to physics scene creation | Collision material properties, mesh scales |
| `startup` | After physics initialization | Rigid body mass, inertia tensors, center of mass |
| `reset` | At each environment reset | Initial joint angles, object poses, velocity noise |
| `interval` | Periodically during episodes | External force pushes, wind perturbations, actuator gain offsets |

Sources: [docs/source/overview/environments.rst]() (see codebase integration in `isaaclab.managers.event_manager`)

---

## 5. Multi-Framework Reinforcement Learning Integration

Isaac Lab standardizes vectorized environment interfaces (`VecEnv`) across popular reinforcement learning frameworks via `isaaclab_rl`:

```mermaid
graph LR
    subgraph "Isaac Lab Env"
        Env["ManagerBasedRLEnv"]
    end

    subgraph "RL Wrappers"
        RSL["RslRlVecEnvWrapper"]
        SKRL["SkrlVecEnvWrapper"]
        RLGames["RlGamesVecEnvWrapper"]
        SB3["Sb3VecEnvWrapper"]
        TorchRL["TorchRL EnvBase"]
    end

    subgraph "Frameworks"
        RSL_RL["RSL-RL (PPO / Distillation)"]
        SKRL_FW["skrl (PyTorch / JAX / Warp)"]
        RLG_FW["RL-Games (PPO / SAC / PBT)"]
        SB3_FW["Stable-Baselines3"]
        TRL_FW["TorchRL"]
    end

    Env --> RSL --> RSL_RL
    Env --> SKRL --> SKRL_FW
    Env --> RLGames --> RLG_FW
    Env --> SB3 --> SB3_FW
    Env --> TorchRL --> TRL_FW

    style Env fill:none,stroke:#000
    style RSL fill:none,stroke:#000
    style SKRL fill:none,stroke:#000
    style RLGames fill:none,stroke:#000
    style SB3 fill:none,stroke:#000
    style TorchRL fill:none,stroke:#000
```

Sources: [docs/source/concepts/reinforcement_learning.rst:57-94]()

- **RSL-RL**: Default recommended library for high-speed GPU locomotion and manipulation.
- **skrl & RL-Games**: Support advanced architectures, multi-agent training, and population-based training (PBT).
- **Stable-Baselines3 & TorchRL**: Standard baselines and modular PyTorch-native RL construction.
- **RLinf**: Specialized fine-tuning for Vision-Language-Action (VLA) models using Ray and FSDP.

Sources: [docs/source/concepts/reinforcement_learning.rst:65-94]()

---

## 6. Teleoperation and Imitation Learning Pipeline

The framework provides an end-to-end suite for demonstration collection, annotation, and imitation learning:

- **`isaaclab_teleop`**: Integrates input hardware (`IsaacTeleopDevice`) including keyboards, gamepads, SpaceMouse, Haply haptic devices, OpenXR hand tracking, and VR anchors.
- **`isaaclab_mimic`**: Implements `ManagerBasedRLMimicEnv`, supporting trajectory subtask segmentation, waypoint extraction, and HDF5 dataset recording (`record_demos.py`).
- **Robomimic Integration**: Direct dataset compatibility for visuomotor learning and robust evaluation.

Sources: [docs/source/refs/release_notes.rst:105-118]()

---

## 7. Policy Export and Deployment (LEAPP)

The **LEAPP** framework handles exporting trained policies from training runtimes to hardware deployment targets:

- **Tracing & Export**: Converts trained checkpoints into optimized TorchScript or ONNX models.
- **Proxy Environments**: Validates exported models inside simulation proxies before physical transfer.
- **Target Domains**: Deploys across robotic modalities including gear assembly, manipulator reach tasks, COMPASS/NuRec navigation, and typing tasks.

Sources: [docs/source/refs/release_notes.rst:116-118](), [docs/source/how-to/configure_rendering.rst:100-104]()

---

## 8. Examples, Demos, and Tutorials

Isaac Lab packages runnable scripts and interactive demonstrations under `examples/` and `scripts/tutorials/`:
- **Zoo Demos**: Multi-robot locomotion and manipulation tasks.
- **Feature Demos**: Isolated examples for MPM soft bodies, cable pulleys, ray-casting sensors, and tiled camera rendering.
- **CLI Access**: Executable via `uv run isaaclab demo <name>` or structured tutorials.

Sources: [README.md:37-54](), [docs/source/how-to/index.rst:43-182]()

---

Sources:
- [docs/index.rst]()
- [README.md]()
- [docs/source/how-to/configure_rendering.rst]()
- [docs/source/concepts/reinforcement_learning.rst]()
- [docs/source/refs/release_notes.rst]()
- [docs/source/how-to/index.rst]()

---

# Page: Multi-Backend Architecture

# Multi-Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/concepts/backend-architecture-dark.svg](docs/source/_static/concepts/backend-architecture-dark.svg)
- [docs/source/_static/concepts/backend-architecture-light.svg](docs/source/_static/concepts/backend-architecture-light.svg)
- [docs/source/concepts/backends_and_presets.rst](docs/source/concepts/backends_and_presets.rst)
- [docs/source/concepts/warp_environments.rst](docs/source/concepts/warp_environments.rst)
- [docs/source/features/hydra.rst](docs/source/features/hydra.rst)
- [docs/source/overview/core-concepts/multi_backend_architecture.rst](docs/source/overview/core-concepts/multi_backend_architecture.rst)
- [docs/source/overview/core-concepts/physical-backends/direct-api-access/index.rst](docs/source/overview/core-concepts/physical-backends/direct-api-access/index.rst)
- [docs/source/overview/core-concepts/physical-backends/index.rst](docs/source/overview/core-concepts/physical-backends/index.rst)
- [docs/source/overview/core-concepts/physical-backends/joint_and_body_ordering.rst](docs/source/overview/core-concepts/physical-backends/joint_and_body_ordering.rst)
- [docs/source/overview/core-concepts/physical-backends/newton/warp-env-migration.rst](docs/source/overview/core-concepts/physical-backends/newton/warp-env-migration.rst)
- [docs/source/overview/core-concepts/physical-backends/ovphysx/index.rst](docs/source/overview/core-concepts/physical-backends/ovphysx/index.rst)
- [docs/source/overview/core-concepts/physical-backends/physx/index.rst](docs/source/overview/core-concepts/physical-backends/physx/index.rst)
- [skills/user/migrate-2x-to-3x/supplemental-checks.md](skills/user/migrate-2x-to-3x/supplemental-checks.md)
- [skills/user/migrate-from-isaac-gym/SKILL.md](skills/user/migrate-from-isaac-gym/SKILL.md)
- [skills/user/select-backends/SKILL.md](skills/user/select-backends/SKILL.md)
- [source/isaaclab_tasks/isaaclab_tasks/core/cartpole/cartpole_direct_camera_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/core/cartpole/cartpole_direct_camera_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/cartpole/cartpole_manager_camera_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/core/cartpole/cartpole_manager_camera_env_cfg.py)

</details>



## Purpose and Scope

This page details the Isaac Lab multi-backend architecture, which decouples core robotics APIs, reinforcement learning environments, and user-facing abstractions from underlying physics and rendering implementations. Specifically, this covers:
* The factory-based separation of core APIs (`isaaclab`) from backend implementations (`isaaclab_physx`, `isaaclab_newton`, `isaaclab_ov`).
* Command-line argument and Hydra preset resolution (`physics=`, `renderer=`, `presets=`, `visualizer=`) to target appropriate simulation backends and solvers.
* The Scene Data Provider (`SceneDataProvider`) subsystem for unified transform routing and format conversion.
* Backend-neutral asset and sensor APIs that allow uniform interaction with PhysX, OVPhysX, and Newton engines.

Sources: `[docs/source/concepts/backends_and_presets.rst:1-45](), [source/isaaclab/isaaclab/scene_data/scene_data_provider.py:1-110]()`

---

## 1. Factory-Based Separation of Core APIs and Backend Implementations

Isaac Lab separates high-level robotics abstractions from concrete physics and rendering engines. The core package (`isaaclab`) exposes public asset classes, manager designs, and configuration templates, while backend-specific extension packages provide the execution engines.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    Environment["EnvironmentAndTaskCode"]
    PublicAPI["PublicAssetAndSensorAPI"]
    end

    subgraph "CodeEntitySpace"
    CoreEnv["ManagerBasedRLEnv"] --> PublicClass["Articulation"]
    PublicClass --> FactoryBase["FactoryBase.__new__()"]
    FactoryBase --> PhysXImpl["isaaclab_physx.assets.Articulation"]
    FactoryBase --> NewtonImpl["isaaclab_newton.assets.Articulation"]
    FactoryBase --> OvPhysXImpl["isaaclab_ov.assets.Articulation"]
    end

    Environment --> CoreEnv
    CoreEnv --> PublicAPI
    PublicAPI --> FactoryBase

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Factory-based resolution bridging natural language environment definitions to concrete backend code entities.*

When importing core classes like `Articulation` or `RigidObject` from `isaaclab.assets`, instantiation passes through a meta-class or factory method (`FactoryBase`) that inspects the active simulation manager to delegate creation to the correct subclass in `isaaclab_physx`, `isaaclab_newton`, or `isaaclab_ov`.

Sources: `[docs/source/_static/concepts/backend-architecture-light.svg:1-60](), [skills/user/select-backends/SKILL.md:1-30]()`

---

## 2. Resolution Mechanics for `physics=` and `renderer=` Selections

Task environments define multi-backend compatibility using configuration presets (`PresetCfg`). When launching an environment via the CLI, arguments such as `physics=newton_mjwarp`, `physics=ovphysx`, or `renderer=newton_renderer` dynamically resolve which solver configuration and backend implementation initialize during startup.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    CLIArg["CommandArg(physics=newton_mjwarp renderer=newton_renderer)"]
    end

    subgraph "CodeEntitySpace"
    Parser["CliParserAndHydraResolver"] --> PresetCfg["PresetCfg"]
    PresetCfg --> SimCfg["SimulationCfg.physics: PhysicsCfg"]
    SimCfg --> SimContext["SimulationContext.get_or_create_backend()"]
    SimContext --> NewtonMgr["NewtonManager"]
    NewtonMgr --> NewtonSolver["MJWarpSolver"]
    end

    CLIArg --> Parser

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Resolution mechanics mapping CLI selectors to concrete simulation managers and solvers.*

Users can inspect supported selectors using task help commands or list environment capabilities programmatically:

| Selector | Example | What it changes |
| :--- | :--- | :--- |
| `physics=NAME` | `physics=newton_mjwarp` | Selects a physics configuration, backend, and solver. |
| `renderer=NAME` | `renderer=newton_renderer` | Selects a renderer configuration for camera-based tasks. |
| `visualizer=NAME` | `visualizer=newton_gl` | Selects interactive viewers (`none` disables them). |
| `presets=NAME` | `presets=rgb` | Applies task-specific mode bundles or observation layouts. |

Sources: `[docs/source/concepts/backends_and_presets.rst:30-110]()`

---

## 3. The Scene Data Provider (SDP)

The **Scene Data Provider** (`SceneDataProvider`) acts as an intermediate data translation layer between simulation backend outputs and renderers or visualization consumers (`kit`, `newton_gl`, `rerun`, `viser`, `isaac_rtx`). It manages raw transform buffers, minimizes redundant data copying, and performs format conversions.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    BackendOutput["SimulationBackendTransforms"]
    end

    subgraph "CodeEntitySpace"
    Backend["SimulationBackend"] -->|get_transforms| SDP["SceneDataProvider"]
    SDP -->|PassthroughCheck| Cache["TimestampedBufferCache"]
    Cache -->|ConversionKernels| Format["SceneDataFormat(Vec3_Quat/Matrix44/Fabric)"]
    Format --> Renderers["PluggableRenderers(OVRTX/IsaacRTX/NewtonWarp)"]
    end

    BackendOutput --> Backend

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 3: Data flow through the Scene Data Provider and timestamped buffer caches.*

### Key SDP Implementation Classes and Functions

* `SceneDataProvider`: Primary coordinator class defined in `[source/isaaclab/isaaclab/scene_data/scene_data_provider.py:57-110]`. It controls transform access, caching, and allocation.
* `get_transforms()`: Method on `SceneDataProvider` that binds shared transforms or translates them into caller-specified `SceneDataFormat` targets (`[source/isaaclab/isaaclab/scene_data/scene_data_provider.py:72-110]()`).
* `REQUIRES_STAGE_AND_MODEL`: Mapping dictionary defining metadata dependencies (USD stage vs. Newton model requirements) for visualizer and renderer backends (`[source/isaaclab/isaaclab/scene_data/scene_data_provider.py:25-35]()`).

Sources: `[source/isaaclab/isaaclab/scene_data/scene_data_provider.py:1-150]()`

---

## 4. Backend-Neutral Asset and Sensor APIs

To preserve portability across simulation backends, asset and sensor interfaces expose identical properties and data structures regardless of the engine executing the internal dynamics.

| Abstraction | Core Namespace | PhysX Implementation | Newton Implementation |
| :--- | :--- | :--- | :--- |
| **Articulations** | `isaaclab.assets.Articulation` | `isaaclab_physx.assets.Articulation` | `isaaclab_newton.assets.Articulation` |
| **Rigid Objects** | `isaaclab.assets.RigidObject` | `isaaclab_physx.assets.RigidObject` | `isaaclab_newton.assets.RigidObject` |
| **Contact Sensors** | `isaaclab.sensors.ContactSensor` | `isaaclab_physx.sensors.ContactSensor` | `isaaclab_newton.sensors.ContactSensor` |

This structural isolation ensures that reinforcement learning observation terms, action transformers, and reward functions remain entirely agnostic to whether collision detection and integration are handled by PhysX GPU kernels or MuJoCo-Warp graph captures.

Sources: `[docs/source/concepts/backends_and_presets.rst:35-50](), [skills/user/select-backends/SKILL.md:20-35]()`

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/_lib/with-python-package-retries.sh](.github/actions/_lib/with-python-package-retries.sh)
- [.github/actions/install-ci-collect/action.yml](.github/actions/install-ci-collect/action.yml)
- [.github/actions/install-ci-run/action.yml](.github/actions/install-ci-run/action.yml)
- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/changelog-check.yml](.github/workflows/changelog-check.yml)
- [.github/workflows/nightly-changelog.yml](.github/workflows/nightly-changelog.yml)
- [.github/workflows/skills-check.yml](.github/workflows/skills-check.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [VERSION](VERSION)
- [apps/isaaclab.python.headless.kit](apps/isaaclab.python.headless.kit)
- [apps/isaaclab.python.headless.rendering.kit](apps/isaaclab.python.headless.rendering.kit)
- [apps/isaaclab.python.kit](apps/isaaclab.python.kit)
- [apps/isaaclab.python.rendering.kit](apps/isaaclab.python.rendering.kit)
- [apps/isaaclab.python.xr.openxr.headless.kit](apps/isaaclab.python.xr.openxr.headless.kit)
- [apps/isaaclab.python.xr.openxr.kit](apps/isaaclab.python.xr.openxr.kit)
- [docker/cluster/osmo_multi_gpu_workflow.yaml](docker/cluster/osmo_multi_gpu_workflow.yaml)
- [docs/_redirect/index.html](docs/_redirect/index.html)
- [docs/source/features/hpc_clusters.rst](docs/source/features/hpc_clusters.rst)
- [docs/source/isaaclab/installation.rst](docs/source/isaaclab/installation.rst)
- [docs/source/refs/release_notes.rst](docs/source/refs/release_notes.rst)
- [tools/changelog/cli.py](tools/changelog/cli.py)
- [tools/changelog/test/test_cli.py](tools/changelog/test/test_cli.py)

</details>



This page provides a high-level overview of installing and running Isaac Lab 3.0 using modern package management tools like `uv`, Kit application configuration files, containerized Docker environments, and high-performance cluster deployments. Isaac Lab unifies robot learning workflows across multiple backends, requiring careful alignment of system dependencies, Python versions, and runtime configurations [README.md:20-24]().

For detailed instructions, architecture considerations, and platform-specific edge cases, refer to the respective child pages linked below.

Sources: [README.md:20-24]()

---

## 2.1. Installation Methods

Isaac Lab 3.0 leverages `uv` as the primary dependency and environment manager, replacing legacy shell-script wrappers. Installation involves anchoring to a specific release of NVIDIA Isaac Sim (version 6.2.0) and Python 3.12, alongside matching PyTorch and CUDA builds [README.md:7-10](). Workstations require robust hardware specifications including at least 32 GB RAM, 16 GB GPU VRAM, and up-to-date NVIDIA production drivers.

Optional integrations and backends are enabled via modular extras during `uv sync` or `uv run` invocations [README.md:17-18](). Asset caching and environment configuration ensure reproducible local development.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserInstall["UserInstallationRequest"]
        SimReq["IsaacSim620AndPython312"]
    end
    
    subgraph "CodeEntitySpace"
        PyProject["pyproject.toml"]
        UVSync["uv_sync_command"]
        ExtraFlags["extra_integrations_flag"]
    end
    
    UserInstall --> SimReq
    SimReq --> PyProject
    PyProject --> UVSync
    UVSync --> ExtraFlags
```
**Diagram: Installation Configuration Routing to Code Entities**

Sources: [README.md:7-10](), [README.md:17-18]()

For details, see [Installation Methods](#2.1).

---

## 2.2. The isaaclab CLI and uv Workflows

The unified `isaaclab` command-line interface provides streamlined entrypoints for training, evaluation, environment inspection, benchmarking, and policy export. Powered by `uv run` and `uv sync` workflows, commands automatically resolve package environments without requiring manual virtual environment activation [README.md:122-126]().

Key utility subcommands include task verification via `zero_agent` and `random_agent`, runtime benchmarking, task enumeration, and code formatting hooks [README.md:122-126]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLICommand["UnifiedCLICommand"]
        TaskExecution["TaskTrainingAndPlayback"]
    end
    
    subgraph "CodeEntitySpace"
        UVRun["uv_run_executable"]
        IsaacLabCLI["isaaclab_cli_entrypoint"]
        ScriptModules["scripts_modules_directory"]
    end
    
    CLICommand --> UVRun
    UVRun --> IsaacLabCLI
    IsaacLabCLI --> ScriptModules
    ScriptModules --> TaskExecution
```
**Diagram: CLI Invocation Mapping to Execution Scripts**

Sources: [README.md:122-126]()

For details, see [The isaaclab CLI and uv Workflows](#2.2).

---

## 2.3. Application Configuration (.kit files)

Omniverse Kit experience files (`.kit`) define how the underlying simulation runtime initializes, specifying extension dependencies, rendering pipelines, headless vs. GUI modes, physics subsystems, and Extended Reality (XR) streaming configurations [apps/isaaclab.python.kit:1-68](), [apps/isaaclab.python.headless.kit:1-40](), [apps/isaaclab.python.xr.openxr.kit:1-57](). 

Isaac Lab 3.0 also supports kit-less execution paths where physics backends (such as Newton or standalone PhysX) bypass the heavy Kit application framework entirely for maximum throughput and reduced overhead [docs/source/refs/release_notes.rst:62-77]().

Sources: [apps/isaaclab.python.kit:1-68](), [apps/isaaclab.python.headless.kit:1-40](), [apps/isaaclab.python.xr.openxr.kit:1-57](), [docs/source/refs/release_notes.rst:62-77]()

For details, see [Application Configuration (.kit files)](#2.3).

---

## 2.4. Docker Deployment

Containerized deployments ensure consistency across development, testing, and cloud environments. Isaac Lab uses container orchestration scripts (`container.py` and `container.sh`), base and specialist Dockerfiles (`Dockerfile.base`, `Dockerfile.curobo`, `Dockerfile.kitless`), and `docker-compose` profiles to manage runtime volumes, GPU passthrough, and X11 graphics forwarding [docs/source/refs/release_notes.rst:119-132](). 

Containers share the same `uv` dependency lock files to guarantee version parity with local workstations [README.md:17-18]().

Sources: [docs/source/refs/release_notes.rst:119-132](), [README.md:17-18]()

For details, see [Docker Deployment](#2.4).

---

## 2.5. Cloud and Cluster Deployment

For large-scale reinforcement learning and parallel policy generation, Isaac Lab supports distributed cluster architectures. Workflows integrate with cluster resource managers like SLURM and PBS using Singularity or Apptainer container images [docs/source/features/hpc_clusters.rst:1-15](). 

Additionally, multi-GPU training orchestration via NVIDIA OSMO (`docker/cluster/osmo_multi_gpu_workflow.yaml`) and cloud deployment configurations enable high-throughput scaling beyond single-node hardware limits [.pre-commit-config.yaml:23-26]().

Sources: [.pre-commit-config.yaml:23-26](), [docs/source/features/hpc_clusters.rst:1-15]()

For details, see [Cloud and Cluster Deployment](#2.5).

---

# Page: Installation Methods

# Installation Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/_lib/with-python-package-retries.sh](.github/actions/_lib/with-python-package-retries.sh)
- [.github/actions/install-ci-collect/action.yml](.github/actions/install-ci-collect/action.yml)
- [.github/actions/install-ci-run/action.yml](.github/actions/install-ci-run/action.yml)
- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/changelog-check.yml](.github/workflows/changelog-check.yml)
- [.github/workflows/check-links.yml](.github/workflows/check-links.yml)
- [.github/workflows/docs.yaml](.github/workflows/docs.yaml)
- [.github/workflows/license-check.yaml](.github/workflows/license-check.yaml)
- [.github/workflows/license-exceptions.json](.github/workflows/license-exceptions.json)
- [.github/workflows/nightly-changelog.yml](.github/workflows/nightly-changelog.yml)
- [.github/workflows/pre-commit.yaml](.github/workflows/pre-commit.yaml)
- [.github/workflows/skills-check.yml](.github/workflows/skills-check.yml)
- [.github/workflows/wheel.yml](.github/workflows/wheel.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docker/cluster/osmo_multi_gpu_workflow.yaml](docker/cluster/osmo_multi_gpu_workflow.yaml)
- [docs/Makefile](docs/Makefile)
- [docs/README.md](docs/README.md)
- [docs/_extensions/isaaclab_docs.py](docs/_extensions/isaaclab_docs.py)
- [docs/_redirect/index.html](docs/_redirect/index.html)
- [docs/conf.py](docs/conf.py)
- [docs/source/features/hpc_clusters.rst](docs/source/features/hpc_clusters.rst)
- [docs/source/isaaclab/installation.rst](docs/source/isaaclab/installation.rst)
- [docs/source/policy_deployment/06_so101_typing/so101_typing_policy.rst](docs/source/policy_deployment/06_so101_typing/so101_typing_policy.rst)
- [docs/source/policy_deployment/index.rst](docs/source/policy_deployment/index.rst)
- [source/isaaclab/isaaclab/cli/commands/misc.py](source/isaaclab/isaaclab/cli/commands/misc.py)
- [source/isaaclab/isaaclab/sim/spawners/__init__.py](source/isaaclab/isaaclab/sim/spawners/__init__.py)
- [source/isaaclab/isaaclab/sim/utils/prims.py](source/isaaclab/isaaclab/sim/utils/prims.py)
- [source/isaaclab/isaaclab/sim/utils/queries.py](source/isaaclab/isaaclab/sim/utils/queries.py)
- [source/isaaclab/isaaclab/sim/utils/semantics.py](source/isaaclab/isaaclab/sim/utils/semantics.py)
- [source/isaaclab/isaaclab/sim/utils/stage.py](source/isaaclab/isaaclab/sim/utils/stage.py)
- [source/isaaclab/isaaclab/sim/utils/transforms.py](source/isaaclab/isaaclab/sim/utils/transforms.py)
- [source/isaaclab/isaaclab/utils/assets.py](source/isaaclab/isaaclab/utils/assets.py)
- [source/isaaclab/test/cli/test_misc_commands.py](source/isaaclab/test/cli/test_misc_commands.py)
- [source/isaaclab/test/cli/test_wheel_builder_metadata.py](source/isaaclab/test/cli/test_wheel_builder_metadata.py)
- [source/isaaclab/test/sim/test_utils_prims.py](source/isaaclab/test/sim/test_utils_prims.py)
- [source/isaaclab/test/sim/test_utils_stage.py](source/isaaclab/test/sim/test_utils_stage.py)
- [source/isaaclab/test/sim/test_utils_transforms.py](source/isaaclab/test/sim/test_utils_transforms.py)
- [source/isaaclab/test/utils/test_assets.py](source/isaaclab/test/utils/test_assets.py)
- [source/isaaclab_assets/isaaclab_assets/robots/franka.py](source/isaaclab_assets/isaaclab_assets/robots/franka.py)
- [source/isaaclab_assets/isaaclab_assets/robots/universal_robots.py](source/isaaclab_assets/isaaclab_assets/robots/universal_robots.py)
- [source/isaaclab_assets/test/test_valid_configs.py](source/isaaclab_assets/test/test_valid_configs.py)
- [tools/changelog/cli.py](tools/changelog/cli.py)
- [tools/changelog/test/test_cli.py](tools/changelog/test/test_cli.py)
- [tools/test/test_doc_redirects.py](tools/test/test_doc_redirects.py)
- [tools/wheel_builder/build.sh](tools/wheel_builder/build.sh)
- [tools/wheel_builder/gen_pyproject.py](tools/wheel_builder/gen_pyproject.py)

</details>



## Purpose and Scope

This page details the primary installation approaches for Isaac Lab 3.0, covering system requirements, Python version compatibility, `uv`-based workspace synchronization, wheel building, architecture-specific considerations, and asset caching configuration [docs/conf.py:59-77](), [docs/Makefile:1-29](). Isaac Lab is a GPU-accelerated robotics simulation and learning framework built on top of NVIDIA Isaac Sim [README.md:17-20](), utilizing a multi-backend architecture (`isaaclab`, `isaaclab_physx`, `isaaclab_newton`, `isaaclab_ov`, etc.) [docs/conf.py:25-50]().

Sources: [README.md:17-20](), [docs/conf.py:25-77](), [docs/Makefile:1-29]()

---

## Isaac Sim Dependency and Version Compatibility

Isaac Lab is built on top of Isaac Sim and requires strict version alignment. The platform targets specific Isaac Sim releases and Python versions [docs/conf.py:69-89]():

| Isaac Lab Version | Isaac Sim Version | Python Version | Supported Platforms |
|-------------------|-------------------|----------------|---------------------|
| `release/3.0.0` / `develop` | Isaac Sim 6.2.0 [docs/conf.py:83]() | Python 3.12 [.github/workflows/docs.yaml:68]() | Linux x86_64, Windows 11, Linux ARM64 (DGX Spark) |
| `v3.0.0` tag | Isaac Sim 6.2.0 [docs/conf.py:83]() | Python 3.12 [.github/workflows/docs.yaml:68]() | Linux x86_64, Windows 11 |
| `v2.x` branches | Isaac Sim 4.5 / 5.0 / 5.1 | Python 3.10 / 3.11 | Linux x86_64, Windows 11 |

Sources: [docs/conf.py:59-95](), [.github/workflows/docs.yaml:65-70]()

---

## System Requirements

### Hardware Requirements
- **OS:** Ubuntu 22.04+ (or Ubuntu 24.04), Windows 11, or Linux ARM64 (DGX Spark).
- **RAM:** At least 32 GB RAM.
- **GPU VRAM:** Minimum 16 GB VRAM (additional VRAM required for intensive RTX rendering workflows).
- **Driver:** NVIDIA production branch driver `580.65.06` or newer on Linux, `580.88` or newer on Windows, and `580.95.05` or later on Linux x86_64/aarch64.

### Software Requirements
- **GLIBC:** Linux installations require **GLIBC 2.35 or newer** to support the Isaac Sim binary wheels.
- **Python:** Python 3.12 is required for Isaac Sim workflows [.github/workflows/docs.yaml:68]().
- **Package Manager:** `uv` is the primary and recommended dependency resolver and environment manager [.github/workflows/docs.yaml:65-70](), [.github/workflows/license-check.yaml:52-57]().

Sources: [.github/workflows/docs.yaml:65-70](), [.github/workflows/license-check.yaml:52-57]()

---

## Installation Methods Overview

Isaac Lab 3.0 supports multiple installation paths depending on whether you are doing core development, running standalone simulations with Newton, or using published pip wheels:

| Installation Method | Target Environment / Tool | Use Case | Extras Required |
|---------------------|---------------------------|----------|-----------------|
| **Automatic Setup with `uv`** (Recommended) | Local workspace clone + `uv run` / `uv sync` | Active development, running tasks, training policies | `--extra isaacsim`, `--extra ovphysx`, etc. [.github/workflows/license-check.yaml:64-65]() |
| **Pip / Wheel Installation** | Isolated Python environment | Integrating Isaac Lab into external third-party packages | `pip install isaaclab[...]` [.github/workflows/license-exceptions.json:3-5]() |
| **Kit-less / Newton Execution** | Standalone Python execution | Fast CPU/GPU simulation without full Omniverse Kit runtime | None (Newton is self-contained) |
| **Docker Containers** | OCI Containers / Docker Engine | Cloud clusters, headless multi-GPU scaling, CI pipelines | Handled inside `Dockerfile` / container scripts |

Sources: [.github/workflows/license-exceptions.json:3-5](), [.github/workflows/license-check.yaml:64-65]()

---

## Installation Method Dependency Flow

This diagram illustrates how dependency resolution flows through `uv` workspaces and optional extras in Isaac Lab 3.0.

Title: "Installation Dependency and Workspace Resolution Flow"
```mermaid
graph TB
    subgraph "WorkspaceRoot"
        PYPROJECT["pyproject.toml"]
        LOCK["uv.lock"]
    end

    subgraph "OptionalExecutionExtras"
        EXTRA_SIM["--extra isaacsim"]
        EXTRA_OV["--extra ovphysx"]
        EXTRA_ALL["--extra all"]
    end

    subgraph "RuntimeLaunchers"
        UV_RUN["uv sync --extra"]
        CLI["isaaclab CLI"]
    end

    PYPROJECT --> LOCK
    LOCK --> UV_RUN
    EXTRA_SIM --> UV_RUN
    EXTRA_OV --> UV_RUN
    EXTRA_ALL --> UV_RUN
    UV_RUN --> CLI
```

Sources: [docs/conf.py:69-78](), [.github/workflows/license-check.yaml:64-65]()

---

## Automatic Setup with `uv` (Recommended)

`uv` automatically manages virtual environments, resolves package graphs from `pyproject.toml`, and caches wheels without requiring manual environment activation [.github/workflows/docs.yaml:65-75](), [.github/workflows/license-check.yaml:52-73]().

### Linux / Windows Setup Commands
Clone the repository and run workflows using `uv run` with the appropriate physics backend or extra [.github/workflows/license-check.yaml:64-65]():

```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone repository
git clone https://github.com/isaac-sim/IsaacLab.git
cd IsaacLab

# Newton backend without Isaac Sim (standalone)
uv run isaaclab train --rl_library rsl_rl --task Isaac-Cartpole-Direct physics=newton_mjwarp

# OV PhysX backend (kit-less PhysX)
uv run --extra ovphysx isaaclab train --rl_library rsl_rl --task Isaac-Cartpole-Direct physics=ovphysx

# Full Isaac Sim support (with Omniverse Kit)
uv run --extra isaacsim isaaclab train --rl_library rsl_rl --task Isaac-Cartpole-Direct physics=isaacsim_physx
```

Sources: [.github/workflows/docs.yaml:65-75](), [.github/workflows/license-check.yaml:52-73]()

---

## Pip and Wheel Installation

Isaac Lab provides build tooling to generate PEP 517 compliant wheels for distribution and external project integration.

### Building Local Wheels
To stage and build the wheel package locally, invoke `uv build`:

```bash
uv build
```

Metadata and dependency requirements are automatically resolved via `pyproject.toml` [docs/conf.py:69-78]().

Sources: [docs/conf.py:69-78]()

---

## Code Entity Mapping: Installation and Wheel Build Pipeline

This diagram bridges natural language installation concepts to underlying code entities and modules in the codebase.

Title: "Installation and Wheel Build Code Entity Mapping"
```mermaid
graph TD
    subgraph "UserInvocationSpace"
        CLI_RUN["uv run isaaclab train"]
        WHEEL_BUILD["uv build"]
    end

    subgraph "PythonPackageAndResolverSpace"
        PYPROJECT["pyproject.toml"]
        ASSETS_PY["source/isaaclab/isaaclab/utils/assets.py"]
        STAGE_PY["source/isaaclab/isaaclab/sim/utils/stage.py"]
    end

    subgraph "TargetArtifactSpace"
        UV_LOCK["uv.lock"]
        DIST_WHI["dist/isaaclab-*.whl"]
    end

    CLI_RUN --> PYPROJECT
    CLI_RUN --> UV_LOCK
    WHEEL_BUILD --> PYPROJECT
    ASSETS_PY --> DIST_WHI
    STAGE_PY --> DIST_WHI
```

Sources: [docs/conf.py:69-78](), [source/isaaclab/isaaclab/utils/assets.py:1-40](), [source/isaaclab/isaaclab/sim/utils/stage.py:1-25]()

---

## Asset Caching Configuration

Assets used in Isaac Lab (such as USD models, robot meshes, and environments) are hosted on AWS S3 cloud buckets [source/isaaclab/isaaclab/utils/assets.py:68-96](). To avoid recurring download latencies, caching should be configured using `configure_storage_profile()` or `configure_asset_region_profile()` defined in [source/isaaclab/isaaclab/utils/assets.py:140-166]().

### Configuring Asset Region Profiles
Asset region profiles (such as `us` or `china`) control `omni.client` S3 routing endpoints and CDN mirrors [source/isaaclab/isaaclab/utils/assets.py:84-96]():

```python
import isaaclab.utils.assets as asset_utils

# Configure asset region profile programmatically
asset_utils.configure_asset_region_profile()
```

The environment variable `ISAACSIM_ASSET_REGION_PROFILE` determines the active profile [source/isaaclab/isaaclab/utils/assets.py:66]().

### Using a Local Asset Root (Air-Gapped Environments)
For air-gapped or restricted network environments, set the `ISAACSIM_ASSET_ROOT` environment variable prior to launching [source/isaaclab/isaaclab/utils/assets.py:179-188]():

```bash
export ISAACSIM_ASSET_ROOT=/path/to/Assets/Isaac/X.Y
```

This variable takes precedence over cloud asset configurations and redirects resolved asset roots to your local directory structure [source/isaaclab/isaaclab/test/utils/test_assets.py:26-33]().

Sources: [source/isaaclab/isaaclab/utils/assets.py:1-190](), [source/isaaclab/test/utils/test_assets.py:1-43]()

---

# Page: The isaaclab CLI and uv Workflows

# The isaaclab CLI and uv Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/lab_newton/isaaclab_newton.physics.rst](docs/source/api/lab_newton/isaaclab_newton.physics.rst)
- [docs/source/developer-tools/template_generator.rst](docs/source/developer-tools/template_generator.rst)
- [docs/source/how-to/configuring_rl_training.rst](docs/source/how-to/configuring_rl_training.rst)
- [pyproject.toml](pyproject.toml)
- [source/isaaclab/isaaclab/actuators/newton/adapter.py](source/isaaclab/isaaclab/actuators/newton/adapter.py)
- [source/isaaclab/isaaclab/assets/articulation/ordering_resolvers.py](source/isaaclab/isaaclab/assets/articulation/ordering_resolvers.py)
- [source/isaaclab/isaaclab/cli/__init__.py](source/isaaclab/isaaclab/cli/__init__.py)
- [source/isaaclab/isaaclab/cli/commands/list_envs.py](source/isaaclab/isaaclab/cli/commands/list_envs.py)
- [source/isaaclab/isaaclab/cli/utils.py](source/isaaclab/isaaclab/cli/utils.py)
- [source/isaaclab/test/cli/test_install.py](source/isaaclab/test/cli/test_install.py)
- [source/isaaclab/test/cli/test_installed_workflow_entrypoints.py](source/isaaclab/test/cli/test_installed_workflow_entrypoints.py)
- [source/isaaclab/test/cli/test_list_envs.py](source/isaaclab/test/cli/test_list_envs.py)
- [source/isaaclab/test/cli/test_template_generator.py](source/isaaclab/test/cli/test_template_generator.py)
- [source/isaaclab/test/cli/test_uv_run_pyproject.py](source/isaaclab/test/cli/test_uv_run_pyproject.py)
- [source/isaaclab/test/sim/test_newton_manager_visualization_state.py](source/isaaclab/test/sim/test_newton_manager_visualization_state.py)
- [source/isaaclab_contrib/test/custom_coupling/test_manager.py](source/isaaclab_contrib/test/custom_coupling/test_manager.py)
- [source/isaaclab_newton/isaaclab_newton/cloner/newton_clone_utils.py](source/isaaclab_newton/isaaclab_newton/cloner/newton_clone_utils.py)
- [source/isaaclab_newton/isaaclab_newton/cloner/replicate.py](source/isaaclab_newton/isaaclab_newton/cloner/replicate.py)
- [source/isaaclab_newton/isaaclab_newton/physics/__init__.pyi](source/isaaclab_newton/isaaclab_newton/physics/__init__.pyi)
- [source/isaaclab_newton/isaaclab_newton/physics/newton_manager.py](source/isaaclab_newton/isaaclab_newton/physics/newton_manager.py)
- [source/isaaclab_newton/isaaclab_newton/physics/newton_manager_cfg.py](source/isaaclab_newton/isaaclab_newton/physics/newton_manager_cfg.py)
- [source/isaaclab_newton/test/cloner/test_newton_builder_world_hook.py](source/isaaclab_newton/test/cloner/test_newton_builder_world_hook.py)
- [source/isaaclab_newton/test/cloner/test_rename_builder_labels.py](source/isaaclab_newton/test/cloner/test_rename_builder_labels.py)
- [source/isaaclab_newton/test/physics/test_newton_manager_abstraction.py](source/isaaclab_newton/test/physics/test_newton_manager_abstraction.py)
- [tools/template/generator.py](tools/template/generator.py)
- [tools/template/templates/external/pyproject.toml.jinja](tools/template/templates/external/pyproject.toml.jinja)
- [tools/wheel_builder/uv-overrides.txt](tools/wheel_builder/uv-overrides.txt)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page documents the unified `isaaclab` command-line interface (CLI) and the `uv`-based workspace and execution workflows in Isaac Lab. It details how the Python-based entrypoint (`isaaclab`) dispatches subcommands (`train`, `train_multigpu`, `play`, `zero_agent`, `random_agent`, `benchmark`, `microbenchmark`, `list_envs`, `demo`, `example`, `teleop`, `format`, and `leapp` export/deploy), how `uv run`/`uv sync` manages dependencies across extensions, and how runtime environment utilities resolve Python interpreters and local Isaac Sim source builds.

Sources: [source/isaaclab/isaaclab/cli/__init__.py:46-198](), [source/isaaclab/isaaclab/cli/utils.py:1-122]()

---

## Unified `isaaclab` CLI Architecture

The CLI is structured as a modular package centered around `source/isaaclab/isaaclab/cli/__init__.py` [source/isaaclab/isaaclab/cli/__init__.py:1-198](). When invoked, `cli()` inspects `sys.argv`, handles runtime command dispatch, and verifies whether the active environment shares its interpreter with a local Isaac Sim source build before delegating to specific subcommand modules.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserInvocation["User CLI Invocation<br/>isaaclab <subcommand>"]
        RuntimeCheck["Environment & Simulator Verification"]
    end

    subgraph "Code Entity Space"
        EntryPoint["cli()<br/>[source/isaaclab/isaaclab/cli/__init__.py:175-198]()"]
        SubcommandsTable["subcommands dict<br/>[source/isaaclab/isaaclab/cli/__init__.py:177-186]()"]
        RuntimeCheckFunc["runs_isaac_sim_python()<br/>[source/isaaclab/isaaclab/cli/utils.py:89-122]()"]
        RunPythonCommand["run_python_command()<br/>[source/isaaclab/isaaclab/cli/utils.py]()"]
    end

    UserInvocation --> EntryPoint
    EntryPoint --> SubcommandsTable
    EntryPoint --> RuntimeCheckFunc
    RuntimeCheckFunc --> RunPythonCommand
```

Sources: [source/isaaclab/isaaclab/cli/__init__.py:175-198](), [source/isaaclab/isaaclab/cli/utils.py:89-122]()

---

## Subcommand Reference

The `isaaclab` CLI exposes several core subcommands for reinforcement learning, simulation execution, code quality, and policy export.

```mermaid
graph TB
    subgraph "Natural Language Space"
        TrainCmd["Reinforcement Learning Training"]
        PlayCmd["Policy Playback & Visualization"]
        BenchmarkCmd["Performance Benchmarking"]
        FormatCmd["Code Formatting & Linting"]
        LeappCmd["Policy Export & Deployment"]
    end

    subgraph "Code Entity Space"
        TrainFunc["train()<br/>[source/isaaclab/isaaclab/cli/__init__.py:60-65]()"]
        PlayFunc["play()<br/>[source/isaaclab/isaaclab/cli/__init__.py:74-79]()"]
        BenchmarkFunc["benchmark()<br/>[source/isaaclab/isaaclab/cli/__init__.py:157-166]()"]
        FormatFunc["command_format<br/>[source/isaaclab/isaaclab/cli/commands/format.py]()"]
        LeappFunc["leapp()<br/>[source/isaaclab/isaaclab/cli/__init__.py:81-103]()"]
    end

    TrainCmd --> TrainFunc
    PlayCmd --> PlayFunc
    BenchmarkCmd --> BenchmarkFunc
    FormatCmd --> FormatFunc
    LeappCmd --> LeappFunc
```

### Subcommand Summary

| Subcommand | Implementation Function | Description |
| :--- | :--- | :--- |
| `train` | `train()` [source/isaaclab/isaaclab/cli/__init__.py:60-65]() | Runs unified reinforcement learning training via `isaaclab_rl.entrypoints` [source/isaaclab/isaaclab/cli/__init__.py:62](). |
| `train_multigpu` | `train_multigpu()` [source/isaaclab/isaaclab/cli/__init__.py:67-72]() | Runs multi-GPU distributed reinforcement learning training [source/isaaclab/isaaclab/cli/__init__.py:69](). |
| `play` | `play()` [source/isaaclab/isaaclab/cli/__init__.py:74-79]() | Runs policy playback and evaluation loops [source/isaaclab/isaaclab/cli/__init__.py:76](). |
| `zero_agent` | `zero_agent()` [source/isaaclab/isaaclab/cli/__init__.py:105-110]() | Executes environments with a zero-action agent [source/isaaclab/isaaclab/cli/__init__.py:107](). |
| `random_agent` | `random_agent()` [source/isaaclab/isaaclab/cli/__init__.py:112-117]() | Executes environments with a random-action agent [source/isaaclab/isaaclab/cli/__init__.py:114](). |
| `list_envs` | `list_envs()` [source/isaaclab/isaaclab/cli/__init__.py:119-122]() | Lists all registered Isaac Lab gymnasium environments [source/isaaclab/isaaclab/cli/commands/list_envs.py](). |
| `format` | `command_format()` [source/isaaclab/isaaclab/cli/__init__.py:13]() | Formats codebase files via pre-commit and ruff checks. |
| `leapp` | `leapp()` [source/isaaclab/isaaclab/cli/__init__.py:81-103]() | Handles `export` or `deploy` workflows for trained policies [source/isaaclab/isaaclab/cli/__init__.py:87](). |
| `benchmark` | `benchmark()` [source/isaaclab/isaaclab/cli/__init__.py:157-166]() | Executes startup, runtime, training, or playback benchmarks [source/isaaclab/isaaclab/cli/__init__.py:163](). |

Sources: [source/isaaclab/isaaclab/cli/__init__.py:46-166](), [source/isaaclab/isaaclab/cli/commands/list_envs.py]()

---

## UV Workspace and Environment Sync Workflows

Isaac Lab is structured as a `uv` workspace containing multiple editable packages (e.g., `isaaclab`, `isaaclab_physx`, `isaaclab_ov`, `isaaclab_tasks`, `isaaclab_rl`, `isaaclab_assets`). Developers use `uv run` and `uv sync` to manage dependencies deterministically across environments as defined in `pyproject.toml` [pyproject.toml:1-108]() and locked via `uv.lock` [uv.lock:1-33]().

- **Routine Execution**: Always execute scripts and tests through the managed virtual environment using `uv run python`.
- **Dependency Extra Selection**: When building documentation or running developer utilities, select specific extras such as `--extra dev` or `--extra test` [pyproject.toml:123-149]().
- **Worktree Isolation**: Separate Git worktrees can maintain their own `uv` virtual environments while reusing downloaded package archives from the global `uv` cache.

Sources: [pyproject.toml:1-188](), [uv.lock:1-33]()

---

## CLI Utilities and Simulator Resolution

The CLI utility module (`source/isaaclab/isaaclab/cli/utils.py`) provides path resolution, environment variable handling, and interpreter validation for Kit and Isaac Sim binaries.

### Key Utility Functions

- `is_isaac_sim_source_build()`: Inspects whether an installation path contains the live source marker `.isaaclab_source_build` [source/isaaclab/isaaclab/cli/utils.py:49-58]().
- `runs_isaac_sim_python()`: Verifies if the target virtual environment Python executable resolves inside the Kit directory or shares base interpreter configuration via `pyvenv.cfg` [source/isaaclab/isaaclab/cli/utils.py:89-122]().
- `run_python_command()`: Wraps subprocess execution while injecting platform-specific runtime requirements.

Sources: [source/isaaclab/isaaclab/cli/utils.py:49-122]()

---

# Page: Application Configuration (.kit files)

# Application Configuration (.kit files)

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
- [docs/source/refs/release_notes.rst](docs/source/refs/release_notes.rst)

</details>



This page describes Isaac Lab's `.kit` experience files, which configure the Omniverse Kit application's operational mode, extensions, and settings. These files determine whether the application runs with a GUI, enables rendering capabilities, supports XR devices, and which extensions are loaded. Isaac Lab 3.0 uses unified experience files configured for multi-backend execution [README.md:20-24]().

For information about launching the application and setting command-line arguments, see [Simulation Launch (launch_simulation and AppLauncher)](../3.1/)(). For runtime simulation configuration (physics solvers, timesteps, etc.), see [Simulation Context and Lifecycle](../3.2/)().

## What are .kit Files?

Kit experience files (`.kit`) are TOML-formatted configuration files that define how the Omniverse Kit application starts. They specify:

- **Package metadata**: Title, version, and description [apps/isaaclab.python.kit:5-11]().
- **Extension dependencies**: Which Omniverse and Isaac Lab extensions to load [apps/isaaclab.python.kit:13-72]().
- **Carb settings**: Runtime configuration parameters for physics, rendering, UI, and performance [apps/isaaclab.python.headless.kit:13-106]().
- **Extension search paths**: Directories containing extensions [apps/isaaclab.python.headless.kit:180-208]().

When launching the application, an experience file path is passed to determine the application's capabilities and behavior [apps/isaaclab.python.kit:5-12]().

Sources: [apps/isaaclab.python.kit:1-107](), [apps/isaaclab.python.headless.kit:1-188]()

## Available Experience Files

Isaac Lab provides several preconfigured `.kit` files located in the `apps/` directory, targeting Isaac Lab 3.0 [apps/isaaclab.python.kit:8]().

| File | GUI | Rendering | XR Support | Primary Use Case |
|------|-----|-----------|------------|------------------|
| `isaaclab.python.kit` | ✓ | ✓ | ✗ | Interactive development and visualization [apps/isaaclab.python.kit:6-7]() |
| `isaaclab.python.rendering.kit` | ✓ | ✓ | ✗ | GUI with optimized camera rendering [apps/isaaclab.python.rendering.kit:10-11]() |
| `isaaclab.python.headless.kit` | ✗ | ✗ | ✗ | Headless RL training without vision [apps/isaaclab.python.headless.kit:6-7]() |
| `isaaclab.python.headless.rendering.kit` | ✗ | ✓ | ✗ | Headless RL training with vision [apps/isaaclab.python.headless.rendering.kit:10-11]() |
| `isaaclab.python.xr.openxr.kit` | XR | ✓ | ✓ | Teleoperation with VR/AR headsets [apps/isaaclab.python.xr.openxr.kit:6-7]() |
| `isaaclab.python.xr.openxr.headless.kit` | ✗ | ✓ | ✓ | XR streaming without local viewport [apps/isaaclab.python.xr.openxr.headless.kit:6-7]() |

Sources: [apps/isaaclab.python.kit:1-107](), [apps/isaaclab.python.headless.kit:1-188](), [apps/isaaclab.python.headless.rendering.kit:1-153](), [apps/isaaclab.python.xr.openxr.kit:1-85](), [apps/isaaclab.python.xr.openxr.headless.kit:1-73]()

## Experience File Architecture

The following diagram maps the TOML configuration sections of a `.kit` file to core simulation code entities, bridging natural language configurations to runtime components.

### Diagram: Kit Configuration to Simulation Code Entities
```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language & TOML Configuration"]
        PKG[""[package] metadata""]
        DEP[""[dependencies] extensions""]
        SET[""[settings] carb parameters""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        SimApp[""SimulationApp (isaacsim.simulation_app)""]
        KitLauncher[""KitLauncher (isaaclab_physx.app)""]
        CarbInt[""Carb Settings Interface""]
    end

    PKG -- "defines app name/version" --> SimApp
    DEP -- "omni.physx.fabric" --> KitLauncher
    SET -- "physics.fabricUseGPUInterop" --> CarbInt
    SET -- "rtx.post.dlss.execMode" --> CarbInt

    KitLauncher -- "initializes" --> SimApp
    SimApp -- "configures" --> CarbInt
```
Sources: [apps/isaaclab.python.kit:5-107](), [apps/isaaclab.python.headless.kit:13-171]()

## Key Configuration Sections

### Extension Dependencies and Load Order
Extensions are listed under `[dependencies]`. Isaac Lab extensions and core runtime packages integrate through these declarations [apps/isaaclab.python.kit:13-72]().

```toml
[dependencies]
"isaacsim.simulation_app" = {}
"isaacsim.core.version" = {}
"omni.physx.physx" = {}
```

Sources: [apps/isaaclab.python.kit:13-72]()

### Fabric and Scene Delegation
Fabric Scene Delegate (FSD) controls how scene data is synchronized between PhysX and the USD stage/renderer. Headless non-rendering modes disable full scene delegate population to minimize overhead [apps/isaaclab.python.headless.kit:85-90](), whereas rendering modes enable it to facilitate transform reading by render delegates [apps/isaaclab.python.headless.rendering.kit:38-48]().

| Setting | Headless (No Render) | Headless (With Render) |
|---------|----------------------|------------------------|
| `app.useFabricSceneDelegate` | `false` [apps/isaaclab.python.headless.kit:89]() | `true` [apps/isaaclab.python.headless.rendering.kit:46]() |
| `rtx.hydra.readTransformsFromFabricInRenderDelegate` | N/A | `true` [apps/isaaclab.python.headless.rendering.kit:48]() |

Sources: [apps/isaaclab.python.headless.kit:85-90](), [apps/isaaclab.python.headless.rendering.kit:38-50]()

### Physics Performance Settings
Isaac Lab configurations optimize PhysX by disabling synchronization back to USD during training loops, which removes significant CPU-GPU serialization bottlenecks [apps/isaaclab.python.headless.kit:161-175]().

```toml
[settings.physics]
updateToUsd = false
updateVelocitiesToUsd = false
fabricUpdateTransformations = false
fabricUpdateJointStates = false
fabricUseGPUInterop = true
```

Sources: [apps/isaaclab.python.headless.kit:161-175](), [apps/isaaclab.python.headless.rendering.kit:136-150]()

### Rendering Quality and Performance
Rendering configurations define options for RTX rendering, DLSS execution modes, and view tiles [apps/isaaclab.python.headless.rendering.kit:58-95]().

```toml
[settings]
rtx.post.dlss.execMode = 2
omni.replicator.asyncRendering = false
```

Sources: [apps/isaaclab.python.headless.rendering.kit:58-95]()

## XR and OpenXR Configuration
For teleoperation and XR workflows, dedicated `.kit` files enable the OpenXR extension and configure the AR profile [apps/isaaclab.python.xr.openxr.kit:43-85]().

### Diagram: XR Configuration and Teleoperation Data Flow
```mermaid
graph LR
    subgraph XRHardware ["XR Hardware Space"]
        HMD[""Headset (OpenXR)""]
        Hand[""Hand Tracking Sensors""]
    end

    subgraph KitXR ["Kit OpenXR Extension Space"]
        XRSystem[""omni.kit.xr.system.openxr""]
        HandTrk[""isaacsim.xr.openxr.hand_tracking""]
    end

    subgraph IsaacLabSpace ["Isaac Lab Teleop Space"]
        TeleopSession[""TeleopSessionLifecycle""]
        MDP[""Isaac Lab Teleop MDP""]
    end

    HMD --> XRSystem
    Hand --> HandTrk
    XRSystem --> TeleopSession
    HandTrk --> MDP
```
Sources: [apps/isaaclab.python.xr.openxr.kit:43-85](), [apps/isaaclab.python.xr.openxr.headless.kit:35-48]()

## Search Paths and Asset Roots
Experience files define where Kit locates extensions via `[settings.app.exts].folders` [apps/isaaclab.python.headless.kit:180-208]() and asset roots via `persistent.isaac.asset_root.default` [apps/isaaclab.python.xr.openxr.kit:110-113]().

Sources: [apps/isaaclab.python.headless.kit:180-208](), [apps/isaaclab.python.xr.openxr.kit:110-113]()

## Kit-Less Execution Path
Isaac Lab 3.0 supports multi-backend execution where non-Kit physics backends (such as Newton or pure Warp pipelines) execute without loading the full Omniverse Kit runtime [README.md:20-24](). In these kit-less workflows, Python executes directly with native tensor backends, bypassing `.kit` experience files entirely while retaining identical manager-based environment APIs.

Sources: [README.md:20-24](), [docs/source/refs/release_notes.rst:36-40]()

## Python Environment Integration
To prevent output duplication and keep log streams clean during heavy training loops, Isaac Lab kit files disable Kit's internal interception of Python standard output [apps/isaaclab.python.headless.kit:66-70]().

```toml
[settings.app.python]
interceptSysStdOutput = false
logSysStdOutput = false
```

Sources: [apps/isaaclab.python.headless.kit:66-70](), [apps/isaaclab.python.kit:155-159]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/actions/_lib/compute-deps-hash/action.yml](.github/actions/_lib/compute-deps-hash/action.yml)
- [.github/actions/_lib/setup-docker-config/action.yml](.github/actions/_lib/setup-docker-config/action.yml)
- [.github/actions/_lib/test_registry_credential_fallback.py](.github/actions/_lib/test_registry_credential_fallback.py)
- [.github/actions/validate-kitless-image/action.yml](.github/actions/validate-kitless-image/action.yml)
- [.github/workflows/config.yaml](.github/workflows/config.yaml)
- [.github/workflows/kitless-docker.yml](.github/workflows/kitless-docker.yml)
- [.github/workflows/nightly-isaacsim-image.yml](.github/workflows/nightly-isaacsim-image.yml)
- [.github/workflows/publish-images.yaml](.github/workflows/publish-images.yaml)
- [.gitignore](.gitignore)
- [docker/.env.base](docker/.env.base)
- [docker/.env.kitless](docker/.env.kitless)
- [docker/Dockerfile.base](docker/Dockerfile.base)
- [docker/Dockerfile.curobo](docker/Dockerfile.curobo)
- [docker/Dockerfile.kitless](docker/Dockerfile.kitless)
- [docker/container.py](docker/container.py)
- [docker/container.sh](docker/container.sh)
- [docker/docker-compose.yaml](docker/docker-compose.yaml)
- [docker/test/test_container_profiles.py](docker/test/test_container_profiles.py)
- [docker/test/test_dockerfile_nonroot.py](docker/test/test_dockerfile_nonroot.py)
- [docker/test/test_image_invariants.py](docker/test/test_image_invariants.py)
- [docker/test/test_security_dependencies.py](docker/test/test_security_dependencies.py)
- [docker/utils/container_interface.py](docker/utils/container_interface.py)
- [docker/utils/volume_mounts.py](docker/utils/volume_mounts.py)
- [docker/x11.yaml](docker/x11.yaml)

</details>



## Purpose and Scope

This section covers Isaac Lab's containerized deployment infrastructure, detailing the container management scripts, specialized Dockerfile variants (`base`, `curobo`, and `kitless`), Docker Compose profiles, persistent volume caching, X11 forwarding, and automated image validation testing. By running these container configurations, users interact with GPU-accelerated simulation environments built on top of NVIDIA Isaac Sim or standalone runtime stacks.

Sources: [docker/Dockerfile.base:1-30](), [docker/container.py:1-32]()

---

## Container Management: `container.py` and `container.sh`

Container lifecycle operations are managed primarily through the Python-based CLI utility `container.py` [docker/container.py:1-182](). A legacy wrapper shell script `container.sh` issues a warning and delegates execution directly to `container.py` [docker/container.sh:1-17](). 

The core orchestration logic resides within the `ContainerInterface` class defined in `docker/utils/container_interface.py`, which processes compose files, environment variables, name suffixes, and execution modes (`build`, `start`, `enter`, `config`, `copy`, and `stop`) [docker/utils/container_interface.py:17-170]().

```mermaid
graph TB
    subgraph "CLI Entrypoint"
        CP["container.py"] -->|parse_cli_args| PCA[parse_cli_args]
        CS["container.sh"] -->|delegates to| CP
    end

    subgraph "Code Entity Space: ContainerInterface"
        PCA -->|instantiates| CI[ContainerInterface]
        CI -->|reads| SF[StateFile .container.cfg]
        CI -->|_run_docker_command| DC[docker compose]
        CI -->|is_container_running| DI[docker container inspect]
        CI -->|does_image_exist| II[docker image inspect]
    end

    subgraph "Lifecycle Actions"
        CI -->|build| BuildImg["Build Image"]
        CI -->|start| StartCont["Start Container"]
        CI -->|enter| EnterCont["Interactive Bash"]
        CI -->|stop| StopCont["Stop / Remove"]
    end
```
**Diagram: Container Management Flow and Code Entities**

Sources: [docker/container.sh:1-17](), [docker/container.py:22-116](), [docker/utils/container_interface.py:17-170]()

---

## Dockerfile Variants: Base, cuRobo, and Kit-less

Isaac Lab provides three main Dockerfile configurations tailored for different simulation and compute requirements:

1. **`Dockerfile.base`**: Extends the NVIDIA Isaac Sim base image (`nvcr.io/nvidia/isaac-sim`), configures the pinned `uv` package manager (`ghcr.io/astral-sh/uv`), sets up the Carbonite environment shim, creates an unprivileged user (`isaaclab` with UID/GID 1000), and syncs dependencies from `uv.lock` [docker/Dockerfile.base:1-156]().
2. **`Dockerfile.curobo`**: Extends the Isaac Sim base setup by compiling and integrating the CUDA toolkit (version 13.0) to support cuRobo motion-generation workflows while preserving PyTorch runtime wheels [docker/Dockerfile.curobo:1-158](), [docker/test/test_dockerfile_nonroot.py:54-70]().
3. **`Dockerfile.kitless`**: A multi-stage standalone image built on Ubuntu 24.04 that omits the heavy Isaac Sim/Kit runtime entirely [docker/Dockerfile.kitless:1-177](). It targets GPU-accelerated training using Newton physics, OVRTX rendering, and reinforcement learning frameworks [docker/Dockerfile.kitless:8-10](), [docker/test/test_dockerfile_nonroot.py:71-104]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        BaseImg["Base Isaac Sim Image"]
        CuRoboImg["cuRobo Extension Image"]
        KitlessImg["Kit-less Standalone Image"]
    end

    subgraph "Code Entity Space: Dockerfiles"
        BaseImg -->|uses| FB["docker/Dockerfile.base"]
        CuRoboImg -->|uses| FC["docker/Dockerfile.curobo"]
        KitlessImg -->|uses| FK["docker/Dockerfile.kitless"]
    end

    subgraph "Runtime Stack"
        FB -->|includes| SimKit["Isaac Sim Kit Runtime"]
        FC -->|includes| CUDA13["CUDA 13.0 Toolkit"]
        FK -->|includes| Newton["Newton Physics & OVRTX"]
    end
```
**Diagram: Dockerfile Architecture Mapping**

Sources: [docker/Dockerfile.base:1-156](), [docker/Dockerfile.curobo:1-158](), [docker/Dockerfile.kitless:1-177](), [docker/test/test_dockerfile_nonroot.py:54-104]()

---

## Docker Compose Profiles and Volume Persistence

Container orchestration is managed via `docker/docker-compose.yaml`, which defines service profiles (`base` and `kitless`) and shared extension fields (`x-default-isaac-lab-volumes`, `x-kitless-isaac-lab-volumes`) [docker/docker-compose.yaml:1-198](). 

Named volumes isolate and persist caches (such as `isaac-cache-kit`, `isaac-cache-ov`, `isaac-cache-pip`, `isaac-cache-uv`, and `isaac-cache-warp`) across container lifecycles, preventing rebuild overhead [docker/docker-compose.yaml:10-94](). Bind mounts link host directories (`source/`, `scripts/`, `apps/`, `tools/`, `docs/`) directly into the container workspace to support live editing [docker/docker-compose.yaml:45-65]().

Sources: [docker/docker-compose.yaml:1-198]()

---

## X11 Forwarding and Display Configuration

GUI-backed visualization inside containers is managed through dynamic X11 forwarding integration [docker/container.py:143-159](). The `container.py` script invokes `x11_utils.x11_check` using the persistent state configuration (`.container.cfg`) to inject appropriate X11 environment variables and volume mounts (such as `/tmp/.X11-unix`) when forwarding is enabled [docker/container.py:143-159](), [docker/utils/container_interface.py:58]().

Sources: [docker/container.py:143-159](), [docker/utils/container_interface.py:58]()

---

## Image Testing and CI Validation

Automated pytest suites validate image compliance, non-root user security enforcement, dependency consistency, and volume mount parsing [docker/test/test_dockerfile_nonroot.py:1-140](). Key test assertions include:
- Verifying that every Dockerfile creates and switches to the unprivileged `isaaclab` user (`uid/gid 1000`) [docker/test/test_dockerfile_nonroot.py:29-38]().
- Ensuring all Dockerfiles pin the identical digest of the `uv` package manager [docker/test/test_dockerfile_nonroot.py:39-53]().
- Validating that `docker-compose.yaml` volume targets match required cache and log mount paths [docker/test/test_dockerfile_nonroot.py:122-138]().

Sources: [docker/test/test_dockerfile_nonroot.py:1-140]()

---

# Page: Cloud and Cluster Deployment

# Cloud and Cluster Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/_lib/with-python-package-retries.sh](.github/actions/_lib/with-python-package-retries.sh)
- [.github/actions/install-ci-collect/action.yml](.github/actions/install-ci-collect/action.yml)
- [.github/actions/install-ci-run/action.yml](.github/actions/install-ci-run/action.yml)
- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/changelog-check.yml](.github/workflows/changelog-check.yml)
- [.github/workflows/nightly-changelog.yml](.github/workflows/nightly-changelog.yml)
- [.github/workflows/skills-check.yml](.github/workflows/skills-check.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docker/cluster/.env.cluster](docker/cluster/.env.cluster)
- [docker/cluster/cluster_interface.sh](docker/cluster/cluster_interface.sh)
- [docker/cluster/osmo_multi_gpu_workflow.yaml](docker/cluster/osmo_multi_gpu_workflow.yaml)
- [docker/cluster/run_singularity.sh](docker/cluster/run_singularity.sh)
- [docker/cluster/submit_job_pbs.sh](docker/cluster/submit_job_pbs.sh)
- [docker/cluster/submit_job_slurm.sh](docker/cluster/submit_job_slurm.sh)
- [docs/_redirect/index.html](docs/_redirect/index.html)
- [docs/source/features/hpc_clusters.rst](docs/source/features/hpc_clusters.rst)
- [docs/source/isaaclab/installation.rst](docs/source/isaaclab/installation.rst)
- [tools/changelog/cli.py](tools/changelog/cli.py)
- [tools/changelog/test/test_cli.py](tools/changelog/test/test_cli.py)

</details>



## Purpose and Scope

This document details the deployment workflows for Isaac Lab in high-performance computing (HPC) clusters and cloud environments. It covers Singularity and Apptainer containerization integrated with SLURM or PBS workload managers, multi-GPU orchestration via NVIDIA OSMO workflow specifications (`docker/cluster/osmo_multi_gpu_workflow.yaml`), and execution considerations for containerized cloud nodes.

---

## 1. HPC Cluster Deployment with Singularity and Apptainer

For multi-node HPC clusters running **SLURM** or **PBS**, Isaac Lab utilizes **Singularity/Apptainer** rather than Docker [docs/source/features/hpc_clusters.rst:8-12](). This design avoids root permission requirements on compute nodes while retaining native CUDA and GPU performance.

### Cluster Interface Architecture

The host-side script `docker/cluster/cluster_interface.sh` orchestrates image building, archiving, and job dispatch, while `docker/cluster/run_singularity.sh` executes within the compute node environment.

Title: "Cluster Submission and Execution Workflow"
```mermaid
graph TB
    subgraph "LocalHost"
        DockerDaemon["DockerDaemon<br/>(isaac-lab-profile:latest)"]
        ClusterInterface["docker/cluster/cluster_interface.sh<br/>(submit_job / push)"]
    end

    subgraph "RemoteCluster"
        SIFStorage["CLUSTER_SIF_PATH<br/>(.tar / .sif archives)"]
        JobScheduler["SLURM / PBS<br/>(submit_job_slurm.sh)"]
        ComputeNode["docker/cluster/run_singularity.sh"]
    end

    ApptainerBuild["ApptainerBuild<br/>(apptainer build --sandbox --fakeroot)"]

    DockerDaemon -->|apptainer build| ApptainerBuild
    ApptainerBuild -->|tar & scp| SIFStorage
    ClusterInterface -->|ssh submit_job| JobScheduler
    JobScheduler -->|sbatch / qsub| ComputeNode
    ComputeNode -->|mounts cache & syncs code| RunUv["uv run --no-sync isaaclab"]

    subgraph "Sources"
        S1["docker/cluster/cluster_interface.sh:165-175"]
        S2["docker/cluster/run_singularity.sh:59-71"]
    end
```
**Sources:** [docker/cluster/cluster_interface.sh:165-175](), [docker/cluster/run_singularity.sh:59-71]()

### Execution Workflow and Cache Management

1. **Push Phase**: The local Docker image is exported via `apptainer build --sandbox --fakeroot`, compressed into a `.tar` archive, and transferred to `CLUSTER_SIF_PATH` via `scp` [docker/cluster/cluster_interface.sh:165-175]().
2. **Job Submission**: The `cluster_interface.sh` script delegates execution to either `submit_job_slurm.sh` or `submit_job_pbs.sh` based on `CLUSTER_JOB_SCHEDULER` configuration [docker/cluster/cluster_interface.sh:78-92](), [docker/cluster/.env.cluster:7]().
3. **Compute Node Initialization**: `docker/cluster/run_singularity.sh` executes on the allocated node, setting up cache directories defined in `CLUSTER_ISAAC_SIM_CACHE_DIR` [docker/cluster/run_singularity.sh:9-25](), [docker/cluster/.env.cluster:10]():
   * `${CLUSTER_ISAAC_SIM_CACHE_DIR}/cache/kit`
   * `${CLUSTER_ISAAC_SIM_CACHE_DIR}/cache/ov`
   * `${CLUSTER_ISAAC_SIM_CACHE_DIR}/cache/pip`
   * `${CLUSTER_ISAAC_SIM_CACHE_DIR}/cache/glcache`
   * `${CLUSTER_ISAAC_SIM_CACHE_DIR}/logs`
4. **Execution**: The container starts with `--nv --writable --containall`, establishing symlinks for `_isaac_sim` and running tasks via `uv` [docker/cluster/run_singularity.sh:70-71]().

**Sources:** [docker/cluster/run_singularity.sh:9-81](), [docker/cluster/cluster_interface.sh:74-92](), [docker/cluster/.env.cluster:1-22]()

---

## 2. OSMO Multi-GPU Workflows

NVIDIA **OSMO** handles cloud-native workflow scheduling for distributed or single-node multi-GPU training tasks. The configuration file `docker/cluster/osmo_multi_gpu_workflow.yaml` defines a parameterized YAML template.

### OSMO Workflow Specification and Execution

Title: "OSMO Multi-GPU Task Pipeline"
```mermaid
graph LR
    subgraph "SubmissionInterface"
        SubCmd["osmo workflow submit<br/>osmo_multi_gpu_workflow.yaml"]
    end

    subgraph "OSMOEngine"
        YamlSpec["docker/cluster/osmo_multi_gpu_workflow.yaml"]
        DefaultVals["default-values:<br/>num_gpu, num_cpu, memory, image"]
    end

    subgraph "ComputeTaskContainer"
        VulkanFix["VulkanICDIsolation<br/>(/usr/share/vulkan -> _hidden)"]
        ThreadSplit["ThreadPartitioning<br/>OMP_NUM_THREADS = num_cpu / num_gpu"]
        Router{"num_gpu > 1?"}
        MultiProc["isaaclab train_multigpu"]
        SingleProc["isaaclab train"]
    end

    SubCmd --> YamlSpec
    YamlSpec --> DefaultVals
    DefaultVals --> VulkanFix
    VulkanFix --> ThreadSplit
    ThreadSplit --> Router
    Router -->|Yes| MultiProc
    Router -->|No| SingleProc

    subgraph "Sources"
        S1["docker/cluster/osmo_multi_gpu_workflow.yaml:9-14"]
        S2["docker/cluster/osmo_multi_gpu_workflow.yaml:50-73"]
    end
```
**Sources:** [docker/cluster/osmo_multi_gpu_workflow.yaml:9-14](), [docker/cluster/osmo_multi_gpu_workflow.yaml:50-73]()

### Implementation Details and Environment Variables

* **Vulkan ICD Isolation**: Isaac Sim containers ship with built-in Vulkan ICD drivers. The runner script hides system-level Vulkan drivers (`/usr/share/vulkan`) to avoid loader collisions on shared compute nodes [docker/cluster/osmo_multi_gpu_workflow.yaml:46-52]().
* **Thread Partitioning**: Allocated CPUs are split across worker processes to avoid oversubscription:
  $$\text{OMP\_NUM\_THREADS} = \max\left(1, \frac{\text{num\_cpu}}{\text{num\_gpu}}\right)$$
  This configuration propagates to `MKL_NUM_THREADS` and `OPENBLAS_NUM_THREADS` [docker/cluster/osmo_multi_gpu_workflow.yaml:56-61]().
* **Distributed Routing**: When `num_gpu > 1`, the workflow executes `isaaclab train_multigpu` with `nproc_per_node` and `master_port`; otherwise, it executes single-process `isaaclab train` [docker/cluster/osmo_multi_gpu_workflow.yaml:63-73]().

**Sources:** [docker/cluster/osmo_multi_gpu_workflow.yaml:35-73]()

---

## 3. Cloud and Container Execution Considerations

Containerized execution in cloud nodes and clusters requires specific environmental configurations:

* **Package Synchronization**: Inside Singularity or OSMO runtimes, python environments execute with `uv run --no-sync` to utilize pre-packaged dependencies without triggering external package updates or network calls [docker/cluster/run_singularity.sh:71](), [docker/cluster/osmo_multi_gpu_workflow.yaml:64-70]().
* **Environment Variables**: Mandatory parameters such as `ACCEPT_EULA=Y`, `OMNI_KIT_ACCEPT_EULA=YES`, and cluster scratch paths are injected directly at job submission [docker/cluster/osmo_multi_gpu_workflow.yaml:35-40](), [docker/cluster/.env.cluster:1-22]().
* **Log Synchronization**: Code changes are copied to a temporary runtime directory (`${CLUSTER_ISAACLAB_DIR}_${datetime}`), while simulation outputs and logs write back to the persistent `CLUSTER_ISAACLAB_DIR/logs` directory [docs/source/features/hpc_clusters.rst:59-63]().

**Sources:** [docker/cluster/run_singularity.sh:70-71](), [docker/cluster/osmo_multi_gpu_workflow.yaml:35-40](), [docs/source/features/hpc_clusters.rst:59-63]()

---

# Page: Core Simulation Components

# Core Simulation Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/isaaclab/isaaclab/app/app_launcher.py](source/isaaclab/isaaclab/app/app_launcher.py)
- [source/isaaclab/isaaclab/sim/simulation_cfg.py](source/isaaclab/isaaclab/sim/simulation_cfg.py)
- [source/isaaclab/isaaclab/sim/simulation_context.py](source/isaaclab/isaaclab/sim/simulation_context.py)
- [source/isaaclab/test/sim/test_simulation_render_config.py](source/isaaclab/test/sim/test_simulation_render_config.py)

</details>



This page provides an overview of the fundamental building blocks of Isaac Lab simulations: simulation launch configurations, lifecycle management via `SimulationContext`, USD stage utilities and frame views, scene cloning, backend-neutral physical assets, actuators, sensors, and asset spawners. These components form the unified foundation supporting multi-backend simulation execution across PhysX, OVPhysX, and Newton.

For detailed technical documentation, refer to the child pages linked at the end of each section.

## Core Component Architecture

The following diagram illustrates how user scripts, application launch routines, the `SimulationContext`, configuration structures, and scene entities interact during initialization and execution.

### Simulation Component Interactions
```mermaid
graph TB
    subgraph "Launch & Context"
        UserScript["User Script<br/>(train.py, play.py)"]
        LaunchSim["launch_simulation<br/>(isaaclab.app.sim_launcher)"]
        SimContext["SimulationContext<br/>(isaaclab.sim.SimulationContext)"]
    end

    subgraph "Configuration & Stage"
        SimCfg["SimulationCfg<br/>(isaaclab.sim.SimulationCfg)"]
        PhysicsCfg["PhysicsCfg / PhysxCfg<br/>(isaaclab.physics.PhysicsCfg)"]
        Stage["USD Stage<br/>(isaaclab.sim.utils.stage)"]
    end

    subgraph "Scene & Assets"
        InteractiveScene["InteractiveScene<br/>(isaaclab.scene.InteractiveScene)"]
        Articulations["Articulation & RigidObject<br/>(isaaclab.assets)"]
        Sensors["SensorSuite<br/>(isaaclab.sensors)"]
    end

    UserScript --> LaunchSim
    UserScript --> SimCfg
    SimCfg --> PhysicsCfg
    LaunchSim --> SimContext
    SimCfg --> SimContext
    SimContext --> Stage
    Stage --> InteractiveScene
    InteractiveScene --> Articulations
    InteractiveScene --> Sensors
```

Sources: [source/isaaclab/isaaclab/app/app_launcher.py:41-67](), [source/isaaclab/isaaclab/sim/simulation_context.py:54-164](), [source/isaaclab/isaaclab/sim/simulation_cfg.py:35-151]()

---

## 3.1. Simulation Launch (launch_simulation and AppLauncher)

Isaac Lab provides a robust launch infrastructure separating application lifecycle initialization from script execution. The modern approach uses `launch_simulation` alongside CLI and environment-variable argument parsing, while `AppLauncher` remains as a deprecated adapter for legacy workflows [source/isaaclab/isaaclab/app/app_launcher.py:41-67]().

For details, see [Simulation Launch (launch_simulation and AppLauncher)](#3.1).

Sources: [source/isaaclab/isaaclab/app/app_launcher.py:41-67]()

---

## 3.2. Simulation Context and Lifecycle

The `SimulationContext` is a singleton class responsible for coordinating physics stepping, rendering intervals, stage creation, and reset callbacks [source/isaaclab/isaaclab/sim/simulation_context.py:54-164](). It consumes `SimulationCfg` and `PhysicsCfg` declarations to instantiate backend resource managers [source/isaaclab/isaaclab/sim/simulation_cfg.py:35-151]().

For details, see [Simulation Context and Lifecycle](#3.2).

Sources: [source/isaaclab/isaaclab/sim/simulation_context.py:54-164](), [source/isaaclab/isaaclab/sim/simulation_cfg.py:35-151]()

---

## 3.3. USD Stage Utilities and Frame Views

`isaaclab.sim.utils` exposes stage manipulation, prim creation, transform standardization, and semantic labeling helpers. Batched transform read and write operations are exposed through `UsdFrameView` and backend-specific frame view adapters.

For details, see [USD Stage Utilities and Frame Views](#3.3).

Sources: [source/isaaclab/isaaclab/sim/simulation_context.py:54-164]()

---

## 3.4. Interactive Scene and Cloning

The scene composition layer (`InteractiveScene`) integrates multiple assets, sensors, and environment clones. The cloner subsystem manages clone plans, replication sessions, USD cloning, and backend-specific replication for PhysX and Newton engines.

For details, see [Interactive Scene and Cloning](#3.4).

Sources: [source/isaaclab/isaaclab/sim/simulation_context.py:119-121]()

---

## 3.5. Assets: Articulation and RigidObject

Physical assets such as `Articulation`, `RigidObject`, `RigidObjectCollection`, and deformables abstract backend-specific physics buffers into unified data classes and tensor views, supporting multi-backend execution [source/isaaclab/isaaclab/sim/simulation_cfg.py:35-151]().

For details, see [Assets: Articulation and RigidObject](#3.5).

Sources: [source/isaaclab/isaaclab/sim/simulation_cfg.py:35-151]()

---

## 3.6. Actuators and Controllers

Actuator models encompass implicit drives, ideal PD controllers, DC motors, and neural network-based actuator policies (`use_newton_actuators` support) [source/isaaclab/isaaclab/sim/simulation_cfg.py:100-116](). These are complemented by operational space controllers, differential IK, Pink IK, and RMPFlow implementations.

For details, see [Actuators and Controllers](#3.6).

Sources: [source/isaaclab/isaaclab/sim/simulation_cfg.py:100-116]()

---

## 3.7. Sensors

The sensor framework centers on `SensorBase` and provides cameras, tiled cameras, ray casters, contact sensors, IMUs, frame transformers, and joint wrench sensors with per-backend implementations.

For details, see [Sensors](#3.7).

Sources: [source/isaaclab/isaaclab/sim/simulation_context.py:54-164]()

---

## 3.8. Spawners, Schemas and Asset Converters

`sim.spawners` provides declarative factories for shapes, lights, meshes, materials, and sensors [source/isaaclab/isaaclab/sim/simulation_cfg.py:43-69](). This is accompanied by composable schema fragments and asset converters for URDF, MJCF, and mesh formats.

For details, see [Spawners, Schemas and Asset Converters](#3.8).

Sources: [source/isaaclab/isaaclab/sim/simulation_cfg.py:43-69]()

---

# Page: Simulation Launch (launch_simulation and AppLauncher)

# Simulation Launch (launch_simulation and AppLauncher)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/how-to/create_direct_rl_env.rst](docs/source/how-to/create_direct_rl_env.rst)
- [scripts/tutorials/07_visualizers/run_tiled_camera_visualizer.py](scripts/tutorials/07_visualizers/run_tiled_camera_visualizer.py)
- [source/isaaclab/isaaclab/app/__init__.pyi](source/isaaclab/isaaclab/app/__init__.pyi)
- [source/isaaclab/isaaclab/app/app_launcher.py](source/isaaclab/isaaclab/app/app_launcher.py)
- [source/isaaclab/isaaclab/app/logging_utils.py](source/isaaclab/isaaclab/app/logging_utils.py)
- [source/isaaclab/isaaclab/app/sim_launcher.py](source/isaaclab/isaaclab/app/sim_launcher.py)
- [source/isaaclab/isaaclab/sim/simulation_cfg.py](source/isaaclab/isaaclab/sim/simulation_cfg.py)
- [source/isaaclab/isaaclab/sim/simulation_context.py](source/isaaclab/isaaclab/sim/simulation_context.py)
- [source/isaaclab/test/app/test_launch_simulation_require_kit.py](source/isaaclab/test/app/test_launch_simulation_require_kit.py)
- [source/isaaclab/test/sim/test_simulation_render_config.py](source/isaaclab/test/sim/test_simulation_render_config.py)
- [source/isaaclab/test/visualizers/test_streaming_view.py](source/isaaclab/test/visualizers/test_streaming_view.py)
- [source/isaaclab_physx/isaaclab_physx/app/kit_launcher.py](source/isaaclab_physx/isaaclab_physx/app/kit_launcher.py)
- [source/isaaclab_physx/test/app/test_kit_launcher.py](source/isaaclab_physx/test/app/test_kit_launcher.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/cli_args_rlinf.py](source/isaaclab_rl/isaaclab_rl/entrypoints/backends/cli_args_rlinf.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_rlinf.py](source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_rlinf.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rlinf.py](source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rlinf.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/simple_agents.py](source/isaaclab_rl/isaaclab_rl/entrypoints/simple_agents.py)
- [source/isaaclab_rl/test/test_entrypoints.py](source/isaaclab_rl/test/test_entrypoints.py)
- [source/isaaclab_tasks/isaaclab_tasks/utils/__init__.pyi](source/isaaclab_tasks/isaaclab_tasks/utils/__init__.pyi)
- [source/isaaclab_tasks/isaaclab_tasks/utils/hydra.py](source/isaaclab_tasks/isaaclab_tasks/utils/hydra.py)
- [source/isaaclab_tasks/isaaclab_tasks/utils/parse_cfg.py](source/isaaclab_tasks/isaaclab_tasks/utils/parse_cfg.py)
- [source/isaaclab_tasks/test/core/test_distributed_device_resolution.py](source/isaaclab_tasks/test/core/test_distributed_device_resolution.py)
- [source/isaaclab_tasks/test/core/test_hydra.py](source/isaaclab_tasks/test/core/test_hydra.py)
- [source/isaaclab_tasks/test/core/test_preset_kit_decision.py](source/isaaclab_tasks/test/core/test_preset_kit_decision.py)
- [source/isaaclab_tasks/test/core/test_runtime_compatibility.py](source/isaaclab_tasks/test/core/test_runtime_compatibility.py)
- [source/isaaclab_tasks/test/core/test_sim_launcher_visualizer_intent.py](source/isaaclab_tasks/test/core/test_sim_launcher_visualizer_intent.py)

</details>



This leaf page details the simulation launch architecture in Isaac Lab, covering the modern `launch_simulation` context manager, the separation between `sim_launcher` and backend-specific launchers like `KitLauncher`, CLI/environment variable parsing, device resolution, visualizer intent, and the deprecated `AppLauncher` adapter.

## 1. Overview and Architecture

Isaac Lab introduces a flexible, multi-backend simulation launch framework [source/isaaclab/isaaclab/app/sim_launcher.py:6-12](). Unlike monolithic initialization approaches, the modern launch system inspects the simulation configuration (`SimulationCfg`) and CLI/environment inputs once via a lightweight scan to determine whether heavy runtimes (such as Omniverse Kit via `KitLauncher`) are required [source/isaaclab/isaaclab/app/sim_launcher.py:6-12]().

The core entry point is `launch_simulation`, which acts as a context manager coordinating process lifecycle management across backends (PhysX, OVPhysX, Newton, etc.) [source/isaaclab/isaaclab/app/sim_launcher.py:50-75]().

Sources: [source/isaaclab/isaaclab/app/sim_launcher.py:6-75]()

## 2. The `launch_simulation` Context Manager

`launch_simulation` is implemented as a context manager that accepts either a simulation configuration, an environment configuration, or a physics config directly, alongside CLI arguments [source/isaaclab/isaaclab/app/sim_launcher.py:50-75](). It resolves the appropriate `SimulationLauncher` implementation subclass (specified via `launcher_type` or defaulted to `KitLauncher` if Kit is required) [source/isaaclab/isaaclab/app/sim_launcher.py:46-56]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SimulationLaunchRequest"]
        B["ConfigurationScan"]
        C["RuntimeInitialization"]
    end
    
    subgraph "CodeEntitySpace"
        D["launch_simulation() <br/> source/isaaclab/isaaclab/app/sim_launcher.py"] --> E["SimulationLauncher <br/> source/isaaclab/isaaclab/app/sim_launcher.py"]
        E --> F["KitLauncher <br/> source/isaaclab_physx/isaaclab_physx/app/kit_launcher.py"]
    end
    
    A --> D
    B --> E
    C --> F
```

Sources: [source/isaaclab/isaaclab/app/sim_launcher.py:46-75](), [source/isaaclab_physx/isaaclab_physx/app/kit_launcher.py:96-120]()

## 3. The `sim_launcher` and `KitLauncher` Split

The separation of concerns between core simulation orchestration (`sim_launcher`) and backend-specific app launchers (`kit_launcher`) allows Isaac Lab to run kitless (e.g., with Newton or headless PhysX/OVPhysX backends) without importing heavy Omniverse Kit binaries.

- **`SimulationLauncher`**: Defined in `source/isaaclab/isaaclab/app/sim_launcher.py:50-75]()`, this abstract base class defines the interface for process-level startup and teardown (`close()`).
- **`KitLauncher`**: Defined in `source/isaaclab_physx/isaaclab_physx/app/kit_launcher.py:96-120]()`, this concrete subclass configures and instantiates `isaacsim.simulation_app.SimulationApp`, handles extension ordering, and sets up Carbonite settings.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SL["AbstractSimulationLauncher"]
        KL["KitBackendLauncher"]
    end
    
    subgraph "CodeEntitySpace"
        S1["SimulationLauncher <br/> source/isaaclab/isaaclab/app/sim_launcher.py"] --> S2["close(exit_code) <br/> source/isaaclab/isaaclab/app/sim_launcher.py"]
        K1["KitLauncher <br/> source/isaaclab_physx/isaaclab_physx/app/kit_launcher.py"] --> K2["__init__(launcher_args) <br/> source/isaaclab_physx/isaaclab_physx/app/kit_launcher.py"]
    end

    SL --> S1
    KL --> K1
```

Sources: [source/isaaclab/isaaclab/app/sim_launcher.py:50-75](), [source/isaaclab_physx/isaaclab_physx/app/kit_launcher.py:96-120]()

## 4. CLI Arguments, Environment Variables, and Device Resolution

The launcher parses command-line arguments and environment variables to configure execution parameters. `add_launcher_args(parser)` registers arguments like `--device`, `--viz`, `--headless`, and `--livestream` [source/isaaclab/isaaclab/app/sim_launcher.py:76-82]().

`_StoreAndMarkExplicit` (defined in `source/isaaclab_physx/isaaclab_physx/app/kit_launcher.py:84-95]()`) ensures that explicitly provided CLI arguments override default values and environment variables correctly. Device resolution (e.g. `SimulationCfg.device`, defined in `source/isaaclab/isaaclab/sim/simulation_cfg.py:43-51]()`) maps strings like `"cuda:0"` or `"cpu"` to underlying CUDA devices using `set_cuda_device` [source/isaaclab/isaaclab/app/sim_launcher.py:38]() and `KitLauncher` settings [source/isaaclab/isaaclab/sim/simulation_cfg.py:49]().

Sources: [source/isaaclab/isaaclab/app/sim_launcher.py:38-82](), [source/isaaclab_physx/isaaclab_physx/app/kit_launcher.py:84-95](), [source/isaaclab/isaaclab/sim/simulation_cfg.py:43-51]()

## 5. Visualizer Intent and Pluggable Renderers

Visualizers and renderers are selected via the `--viz` CLI flag or `SimulationCfg.visualizer_cfgs` [source/isaaclab/isaaclab/sim/simulation_cfg.py:140-146]() and resolved through visualizer parsers and configuration resolution utilities [source/isaaclab/isaaclab/sim/simulation_context.py:33](). 

The launcher determines whether Kit is needed based on the presence of Kit-dependent cameras or visualizers like `"kit"` or `"newton_rtx"` [source/isaaclab/isaaclab/app/sim_launcher.py]() [source/isaaclab_tasks/test/core/test_sim_launcher_visualizer_intent.py:56-71](). For instance, selecting `--viz kit` automatically ensures Kit starts and enables streaming views if configured [source/isaaclab_tasks/test/core/test_sim_launcher_visualizer_intent.py:88-132]().

Sources: [source/isaaclab/isaaclab/sim/simulation_cfg.py:140-146](), [source/isaaclab/isaaclab/app/sim_launcher.py:33](), [source/isaaclab_tasks/test/core/test_sim_launcher_visualizer_intent.py:56-132]()

## 6. The Deprecated `AppLauncher` Adapter

The legacy `AppLauncher` class (defined in `source/isaaclab/isaaclab/app/app_launcher.py:41-68]()`) is maintained as a deprecated adapter for scripts that have not yet migrated to `launch_simulation`. 

It emits a warning (`logger.warning("AppLauncher is deprecated; use isaaclab.app.launch_simulation.")`) and internally delegates startup to `launch_simulation` with `require_kit=True` [source/isaaclab/isaaclab/app/app_launcher.py:50-59](). New code should exclusively use `launch_simulation` and `add_launcher_args` [source/isaaclab/isaaclab/app/app_launcher.py:44-47]().

Sources: [source/isaaclab/isaaclab/app/app_launcher.py:41-67]()

---

# Page: Simulation Context and Lifecycle

# Simulation Context and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/isaaclab/isaaclab/app/app_launcher.py](source/isaaclab/isaaclab/app/app_launcher.py)
- [source/isaaclab/isaaclab/physics/physics_manager.py](source/isaaclab/isaaclab/physics/physics_manager.py)
- [source/isaaclab/isaaclab/sim/simulation_cfg.py](source/isaaclab/isaaclab/sim/simulation_cfg.py)
- [source/isaaclab/isaaclab/sim/simulation_context.py](source/isaaclab/isaaclab/sim/simulation_context.py)
- [source/isaaclab/test/sim/test_simulation_context.py](source/isaaclab/test/sim/test_simulation_context.py)
- [source/isaaclab/test/sim/test_simulation_render_config.py](source/isaaclab/test/sim/test_simulation_render_config.py)
- [source/isaaclab_physx/isaaclab_physx/physics/physx_manager.py](source/isaaclab_physx/isaaclab_physx/physics/physx_manager.py)
- [source/isaaclab_physx/test/assets/test_rigid_object.py](source/isaaclab_physx/test/assets/test_rigid_object.py)
- [source/isaaclab_physx/test/sim/test_physx_scene_data_backend.py](source/isaaclab_physx/test/sim/test_physx_scene_data_backend.py)
- [source/isaaclab_physx/test/sim/test_simulation_context_kit.py](source/isaaclab_physx/test/sim/test_simulation_context_kit.py)

</details>



This page details the `SimulationContext` singleton, stepping, rendering, and reset semantics, the backend registry, `PhysicsManager` event callbacks, and the configuration parameters defined in `SimulationCfg` and `PhysicsCfg`.

**Sources:** [source/isaaclab/isaaclab/sim/simulation_context.py:54-163](), [source/isaaclab/isaaclab/sim/simulation_cfg.py:36-151]()

---

## SimulationContext Singleton

`SimulationContext` is a singleton class managing the simulation lifecycle, physics configuration, stepping, rendering, and USD stage access [source/isaaclab/isaaclab/sim/simulation_context.py:54-65](). 

### Singleton Enforcement and Access

Construction of `SimulationContext` raises a `RuntimeError` if an instance already exists [source/isaaclab/isaaclab/sim/simulation_context.py:108-112](). Call `SimulationContext.instance()` to retrieve the active context or `SimulationContext.clear_instance()` to reset the singleton state before constructing a replacement [source/isaaclab/isaaclab/sim/simulation_context.py:73-75]().

Reset callbacks can be registered globally via `SimulationContext.add_reset_callback()` so that external launchers or supervisors can execute custom post-reset logic without modifying the environment code directly [source/isaaclab/isaaclab/sim/simulation_context.py:78-88]().

### Initialization Workflow

When instantiated with a `SimulationCfg` object, `SimulationContext` executes the following sequence:
1. Validates or creates a default `SimulationCfg` and resolves the selected `PhysicsCfg` via `_resolve_physx_auto_cfg` [source/isaaclab/isaaclab/sim/simulation_context.py:116-130]().
2. Prepares the USD stage either by creating a new in-memory stage or retrieving the current thread-local or cached stage [source/isaaclab/isaaclab/sim/simulation_context.py:134-146]().
3. Inserts the stage into the USD stage cache and binds it to the thread-local context [source/isaaclab/isaaclab/sim/simulation_context.py:148-153]().
4. Instantiates Kit stage backends if running under an Omniverse Kit application [source/isaaclab/isaaclab/sim/simulation_context.py:155-160]().
5. Acquires the settings manager interface and normalizes visualizer configurations [source/isaaclab/isaaclab/sim/simulation_context.py:162-163]().

```mermaid
graph TD
    Init["SimulationContext.__init__"] --> ParseCfg["Resolve PhysicsCfg"]
    ParseCfg --> StageInit["Get or Create USD Stage"]
    StageInit --> CacheStage["Insert Stage into UsdUtils.StageCache"]
    CacheStage --> KitBackend["Initialize KitStageBackendCfg if has_kit()"]
    KitBackend --> Settings["Acquire get_settings_manager()"]
```
Sources: [source/isaaclab/isaaclab/sim/simulation_context.py:99-163]()

---

## Backend Registry and Resource Management

`SimulationContext` maintains a backend registry (`self._backend_registry`) that stores active resource instances mapped to their respective configuration objects [source/isaaclab/isaaclab/sim/simulation_context.py:118]().

### BackendCfg and Instantiation

Resources inherit or conform to `BackendCfg`, which specifies a `class_type` callable [source/isaaclab/isaaclab/sim/simulation_cfg.py:25-34](). The context checks if a requested backend configuration is already registered; if so, it returns the cached instance, preventing duplicate allocations and lifecycle desynchronization.

```mermaid
classDiagram
    class SimulationContext {
        +_backend_registry: list
        +get_or_create_backend(cfg)
        +close_backend(resource)
    }
    class BackendCfg {
        +class_type: Callable
    }
    class PhysicsCfg {
        +class_type: Callable
    }
    class RendererCfg {
        +class_type: Callable
    }
    SimulationContext --> BackendCfg : "manages"
    BackendCfg <|-- PhysicsCfg
    BackendCfg <|-- RendererCfg
```
Sources: [source/isaaclab/isaaclab/sim/simulation_context.py:118](), [source/isaaclab/isaaclab/sim/simulation_cfg.py:25-34]()

---

## Stepping, Rendering, and Reset Semantics

### Stepping (`step`)

The `step(render=True)` method advances the physics simulation by `SimulationCfg.dt`:
- Fires pre-physics step registered callbacks [source/isaaclab/isaaclab/sim/simulation_context.py]().
- Steps the underlying physics backend [source/isaaclab/isaaclab/sim/simulation_context.py]().
- Fires post-physics step callbacks and updates articulation kinematics [source/isaaclab/isaaclab/sim/simulation_context.py]().
- Conditionally calls `render()` if `render=True` [source/isaaclab/isaaclab/sim/simulation_context.py]().

### Rendering (`render`)

The `render()` method synchronizes Fabric physics buffers and updates the Omniverse Kit application or active visualizers [source/isaaclab/isaaclab/sim/simulation_context.py](). It coordinates camera viewports, headless video frame capture, and renderer pipelines without advancing physics time.

### Reset (`reset`)

- **Soft Reset (`soft=True`)**: Re-initializes internal tensors and scene buffers without destroying or reloading the USD stage, providing fast reinforcement learning environment resets [source/isaaclab/isaaclab/sim/simulation_context.py]().
- **Full Reset (`soft=False`)**: Rebuilds the entire physics scene, re-evaluates USD prims, and re-allocates backend views [source/isaaclab/isaaclab/sim/simulation_context.py]().
- Invokes all registered class-level reset callbacks upon completion [source/isaaclab/isaaclab/sim/simulation_context.py:78-88]().

```mermaid
sequenceDiagram
    participant User as User
    participant Sim as SimulationContext
    participant Phys as PhysicsManager
    participant Rend as RenderContext

    User->>Sim: step(render=True)
    Sim->>Phys: step physics dt
    Sim->>Phys: update kinematics
    alt render == True
        Sim->>Rend: render() / sync Fabric buffers
    end
    Sim-->>User: return

    User->>Sim: reset(soft=False)
    Sim->>Phys: full scene reload & buffer realloc
    Sim->>Sim: fire _reset_callbacks
```
Sources: [source/isaaclab/isaaclab/sim/simulation_context.py:54-163]()

---

## PhysicsManager Event Callbacks

Physics backends implement the `PhysicsManager` interface, which provides a unified event dispatch mechanism using `PhysicsEvent` [source/isaaclab/isaaclab/physics/physics_manager.py:31-56]().

### Lifecycle Events (`PhysicsEvent`)

- `PhysicsEvent.MODEL_INIT`: Fired during scene construction; used to register rigid bodies, joints, and constraints with the solver [source/isaaclab/isaaclab/physics/physics_manager.py:41-45]().
- `PhysicsEvent.PHYSICS_READY`: Fired after data structures are allocated; assets can query initial poses and velocities [source/isaaclab/isaaclab/physics/physics_manager.py:47-51]().
- `PhysicsEvent.STOP`: Fired when the simulation terminates or shuts down [source/isaaclab/isaaclab/physics/physics_manager.py:53-55]().

Callbacks return a `CallbackHandle` instance, which provides a `.deregister()` method to remove the callback from the manager [source/isaaclab/isaaclab/physics/physics_manager.py:57-70]().

Sources: [source/isaaclab/isaaclab/physics/physics_manager.py:31-70]()

---

## Configuration Parameters: SimulationCfg and PhysicsCfg

### SimulationCfg Parameters

`SimulationCfg` defines global runtime configurations:

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `device` | `str` | `"cuda:0"` | Computation device (`cpu`, `cuda`, `cuda:N`) [source/isaaclab/isaaclab/sim/simulation_cfg.py:43-51]() |
| `dt` | `float` | `1.0 / 60.0` | Physics simulation time-step in seconds [source/isaaclab/isaaclab/sim/simulation_cfg.py:53-54]() |
| `gravity` | `tuple[float, float, float]` | `(0.0, 0.0, -9.81)` | Gravity vector in $m/s^2$ [source/isaaclab/isaaclab/sim/simulation_cfg.py:56-57]() |
| `physics_prim_path` | `str` | `"/physicsScene"` | USD prim path for the `PhysicsScene` [source/isaaclab/isaaclab/sim/simulation_cfg.py:59-60]() |
| `use_fabric` | `bool` | `True` | Enable direct Fabric buffer reading without USD overhead [source/isaaclab/isaaclab/sim/simulation_cfg.py:71-80]() |
| `render_interval` | `int` | `1` | Number of physics steps per render step [source/isaaclab/isaaclab/sim/simulation_cfg.py:82-83]() |
| `physics` | `PhysicsCfg \| None` | `None` | Backend physics manager configuration [source/isaaclab/isaaclab/sim/simulation_cfg.py:118-123]() |

### PhysicsCfg Parameters

`PhysicsCfg` subclasses (such as `PhysxCfg` or `NewtonCfg`) configure solver-specific parameters, iteration limits, GPU heap sizes, contact buffers, and determinism flags [source/isaaclab/isaaclab/sim/simulation_cfg.py:118-123]().

Sources: [source/isaaclab/isaaclab/sim/simulation_cfg.py:36-123]()

---

## Component Integration

```mermaid
graph TD
    SimCtx["SimulationContext (isaaclab.sim.SimulationContext)"] --> SimCfg["SimulationCfg (isaaclab.sim.SimulationCfg)"]
    SimCtx --> PhysMgr["PhysicsManager (isaaclab.physics.PhysicsManager)"]
    SimCtx --> PhysxBackend["PhysxManager (isaaclab_physx.physics.PhysxManager)"]
    SimCtx --> NewtonBackend["NewtonManager (isaaclab_newton.physics.NewtonManager)"]
    PhysMgr --> Evt["PhysicsEvent (MODEL_INIT, PHYSICS_READY, STOP)"]
```
Sources: [source/isaaclab/isaaclab/sim/simulation_context.py:54-163](), [source/isaaclab/isaaclab/physics/physics_manager.py:31-56]()

---

# Page: USD Stage Utilities and Frame Views

# USD Stage Utilities and Frame Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/how-to/profile_with_nsys.rst](docs/source/how-to/profile_with_nsys.rst)
- [docs/source/how-to/save_camera_output.rst](docs/source/how-to/save_camera_output.rst)
- [docs/source/how-to/simulation_performance.rst](docs/source/how-to/simulation_performance.rst)
- [scripts/benchmarks/benchmark_view_comparison.py](scripts/benchmarks/benchmark_view_comparison.py)
- [scripts/benchmarks/benchmark_xform_prim_view.py](scripts/benchmarks/benchmark_xform_prim_view.py)
- [scripts/environments/state_machine/lift_cube_sm.py](scripts/environments/state_machine/lift_cube_sm.py)
- [scripts/environments/state_machine/open_cabinet_sm.py](scripts/environments/state_machine/open_cabinet_sm.py)
- [scripts/tutorials/04_sensors/add_sensors_on_robot.py](scripts/tutorials/04_sensors/add_sensors_on_robot.py)
- [scripts/tutorials/04_sensors/run_frame_transformer.py](scripts/tutorials/04_sensors/run_frame_transformer.py)
- [scripts/tutorials/04_sensors/run_ray_caster.py](scripts/tutorials/04_sensors/run_ray_caster.py)
- [scripts/tutorials/04_sensors/run_ray_caster_camera.py](scripts/tutorials/04_sensors/run_ray_caster_camera.py)
- [scripts/tutorials/04_sensors/run_usd_camera.py](scripts/tutorials/04_sensors/run_usd_camera.py)
- [source/isaaclab/isaaclab/sensors/ray_caster/base_ray_caster.py](source/isaaclab/isaaclab/sensors/ray_caster/base_ray_caster.py)
- [source/isaaclab/isaaclab/sensors/ray_caster/ray_caster_camera_cfg.py](source/isaaclab/isaaclab/sensors/ray_caster/ray_caster_camera_cfg.py)
- [source/isaaclab/isaaclab/sim/spawners/__init__.py](source/isaaclab/isaaclab/sim/spawners/__init__.py)
- [source/isaaclab/isaaclab/sim/utils/prims.py](source/isaaclab/isaaclab/sim/utils/prims.py)
- [source/isaaclab/isaaclab/sim/utils/queries.py](source/isaaclab/isaaclab/sim/utils/queries.py)
- [source/isaaclab/isaaclab/sim/utils/semantics.py](source/isaaclab/isaaclab/sim/utils/semantics.py)
- [source/isaaclab/isaaclab/sim/utils/stage.py](source/isaaclab/isaaclab/sim/utils/stage.py)
- [source/isaaclab/isaaclab/sim/utils/transforms.py](source/isaaclab/isaaclab/sim/utils/transforms.py)
- [source/isaaclab/isaaclab/sim/views/fabric_xform_selection.py](source/isaaclab/isaaclab/sim/views/fabric_xform_selection.py)
- [source/isaaclab/isaaclab/sim/views/xform_prim_view.py](source/isaaclab/isaaclab/sim/views/xform_prim_view.py)
- [source/isaaclab/isaaclab/utils/assets.py](source/isaaclab/isaaclab/utils/assets.py)
- [source/isaaclab/isaaclab/utils/math.py](source/isaaclab/isaaclab/utils/math.py)
- [source/isaaclab/isaaclab/utils/warp/ops.py](source/isaaclab/isaaclab/utils/warp/ops.py)
- [source/isaaclab/test/markers/check_markers_visibility.py](source/isaaclab/test/markers/check_markers_visibility.py)
- [source/isaaclab/test/sensors/test_multi_mesh_ray_caster.py](source/isaaclab/test/sensors/test_multi_mesh_ray_caster.py)
- [source/isaaclab/test/sensors/test_ray_caster_integration.py](source/isaaclab/test/sensors/test_ray_caster_integration.py)
- [source/isaaclab/test/sim/test_utils_prims.py](source/isaaclab/test/sim/test_utils_prims.py)
- [source/isaaclab/test/sim/test_utils_stage.py](source/isaaclab/test/sim/test_utils_stage.py)
- [source/isaaclab/test/sim/test_utils_transforms.py](source/isaaclab/test/sim/test_utils_transforms.py)
- [source/isaaclab/test/sim/test_views_xform_prim.py](source/isaaclab/test/sim/test_views_xform_prim.py)
- [source/isaaclab/test/utils/test_assets.py](source/isaaclab/test/utils/test_assets.py)
- [source/isaaclab/test/utils/test_math.py](source/isaaclab/test/utils/test_math.py)
- [source/isaaclab_assets/isaaclab_assets/robots/franka.py](source/isaaclab_assets/isaaclab_assets/robots/franka.py)
- [source/isaaclab_assets/isaaclab_assets/robots/universal_robots.py](source/isaaclab_assets/isaaclab_assets/robots/universal_robots.py)
- [source/isaaclab_assets/test/test_valid_configs.py](source/isaaclab_assets/test/test_valid_configs.py)
- [source/isaaclab_contrib/isaaclab_contrib/sensors/tacsl_sensor/visuotactile_sensor.py](source/isaaclab_contrib/isaaclab_contrib/sensors/tacsl_sensor/visuotactile_sensor.py)
- [source/isaaclab_newton/isaaclab_newton/sim/views/newton_site_frame_view.py](source/isaaclab_newton/isaaclab_newton/sim/views/newton_site_frame_view.py)
- [source/isaaclab_newton/test/sim/test_views_xform_prim_newton.py](source/isaaclab_newton/test/sim/test_views_xform_prim_newton.py)
- [source/isaaclab_ov/isaaclab_ov/sim/views/ovphysx_frame_view.py](source/isaaclab_ov/isaaclab_ov/sim/views/ovphysx_frame_view.py)
- [source/isaaclab_ov/test/sim/test_views_xform_prim_ovphysx.py](source/isaaclab_ov/test/sim/test_views_xform_prim_ovphysx.py)
- [source/isaaclab_physx/isaaclab_physx/sim/views/fabric_frame_view.py](source/isaaclab_physx/isaaclab_physx/sim/views/fabric_frame_view.py)
- [source/isaaclab_physx/test/sim/test_views_xform_prim_fabric.py](source/isaaclab_physx/test/sim/test_views_xform_prim_fabric.py)

</details>



This page covers the technical implementation of USD stage utilities, math/warp helpers, and batched frame views within Isaac Lab. It details the primitives, transform operations, semantic queries, stage management functions, mathematical utilities, and backend-specific frame views (`UsdFrameView`, `FabricFrameView`, and `NewtonSiteFrameView`).

---

## 1. USD Stage and Prims Utilities (`sim.utils`)

Isaac Lab provides lower-level USD manipulation routines in `sim.utils` (`stage.py`, `prims.py`, `queries.py`, `semantics.py`, `transforms.py`). These helpers abstract USD API boilerplate to create, query, and manipulate scene composition arcs, prim properties, and coordinate systems.

### Stage Management and Path Resolution

Stage operations handle memory allocation, file opening, and asset path re-anchoring when layers are transferred. 
- `create_new_stage()` initializes an in-memory `Usd.Stage` and inserts it into the USD stage cache [source: `source/isaaclab/isaaclab/sim/utils/stage.py:137-163`].
- `open_stage()` loads an existing USD file after validating its file format support [source: `source/isaaclab/isaaclab/sim/utils/stage.py:165-188`].
- `resolve_paths()` recalculates external asset references and payloads when layer content is copied between different directory locations using `UsdUtils.ModifyAssetPaths` [source: `source/isaaclab/isaaclab/sim/utils/stage.py:66-130`].

```mermaid
graph TD
  A["create_new_stage()"] --> B["Usd.Stage.CreateInMemory()"]
  B --> C["UsdUtils.StageCache.Get().Insert()"]
  D["open_stage(usd_path)"] --> E["Usd.Stage.IsSupportedFile()"]
  E --> F["Usd.Stage.Open()"]
  G["resolve_paths()"] --> H["UsdUtils.ModifyAssetPaths()"]

  subgraph StageUtils ["sim.utils.stage"]
    A
    D
    G
  end
```
*Diagram 1: Stage management flow bridging helper entrypoints to USD core routines.*

Sources: `source/isaaclab/isaaclab/sim/utils/stage.py:66-188`

### Prim Creation and Transforms

The `create_prim()` function defines new USD prims, applies positional/rotational transformations, attaches USD references, sets custom attributes, and assigns semantic labels [source: `source/isaaclab/isaaclab/sim/utils/prims.py:46-170`].
- It prevents duplicate definitions by checking if a prim already exists at `prim_path` [source: `source/isaaclab/isaaclab/sim/utils/prims.py:143-145`].
- Transform operations are standardized to the USD ordering convention: translation, orientation (quaternion), and scale [source: `source/isaaclab/isaaclab/sim/utils/prims.py:75-77`].

Sources: `source/isaaclab/isaaclab/sim/utils/prims.py:46-170`, `source/isaaclab/test/sim/test_utils_prims.py:57-123`

### Asset Storage Profiles and Resolution

Asset routing relies on environment overrides (`ISAACSIM_ASSET_ROOT`, `ISAACSIM_ASSET_REGION_PROFILE`) or falls back to paths parsed from `isaaclab.python.kit` [source: `source/isaaclab/isaaclab/utils/assets.py:48-188`]. `configure_storage_profile()` configures `omni.client` for remote S3 or CDN buckets (e.g., regional mirrors) in memory [source: `source/isaaclab/isaaclab/utils/assets.py:113-157`].

Sources: `source/isaaclab/isaaclab/utils/assets.py:48-188`, `source/isaaclab/test/utils/test_assets.py:26-120`

---

## 2. Mathematical and Warp Utilities (`isaaclab.utils.math`)

Isaac Lab provides GPU-accelerated math and tensor operations optimized for batched simulation workflows via PyTorch and Warp.

### Key Math Operations

Functions in `isaaclab.utils.math` support batched tensor inputs through PyTorch broadcasting:
- `scale_transform(x, lower, upper)` normalizes inputs to `[-1, 1]` [source: `source/isaaclab/isaaclab/utils/math.py:28-47`].
- `unscale_transform(x, lower, upper)` denormalizes inputs from `[-1, 1]` to `(lower, upper)` [source: `source/isaaclab/isaaclab/utils/math.py:49-68`].
- `saturate(x, lower, upper)` clamps inputs element-wise [source: `source/isaaclab/isaaclab/utils/math.py:70-84`].
- `normalize(x, eps)` scales vectors to unit length along the last dimension [source: `source/isaaclab/isaaclab/utils/math.py:86-98`].
- `wrap_to_pi(angles)` wraps radian angles to `[-\pi, \pi]` [source: `source/isaaclab/isaaclab/utils/math.py:100-124`].
- `matrix_from_quat(quaternions)` converts `(x, y, z, w)` unit quaternions into `(..., 3, 3)` rotation matrices [source: `source/isaaclab/isaaclab/utils/math.py:165-197`].

Sources: `source/isaaclab/isaaclab/utils/math.py:28-197`, `source/isaaclab/test/utils/test_math.py:28-150`

---

## 3. Frame Views Architecture and Backends

A **FrameView** abstracts collections of transforms corresponding to selected prims or simulation bodies, providing batched read and write operations.

### Class Hierarchy and Backend Binding

```mermaid
graph TD
  BaseFrameView["BaseFrameView\n(isaaclab.sim.views.base_frame_view)"] --> UsdFrameView["UsdFrameView\n(isaaclab.sim.views.usd_frame_view)"]
  BaseFrameView --> FabricFrameView["FabricFrameView\n(isaaclab_physx.sim.views.fabric_frame_view)"]
  BaseFrameView --> NewtonSiteFrameView["NewtonSiteFrameView\n(isaaclab_newton.sim.views.newton_site_frame_view)"]
  UsdFrameView -.->|Fallback| FabricFrameView

  subgraph FrameViewHierarchy ["FrameView Code Entities"]
    BaseFrameView
    UsdFrameView
    FabricFrameView
    NewtonSiteFrameView
  end
```
*Diagram 2: Class inheritance and module organization for frame views.*

Sources: `source/isaaclab/isaaclab/sim/views/xform_prim_view.py:1-10`, `source/isaaclab_physx/isaaclab_physx/sim/views/fabric_frame_view.py:47-86`, `source/isaaclab_newton/isaaclab_newton/sim/views/newton_site_frame_view.py:24-30`

### 3.1 UsdFrameView (Native USD)
Managed via standard USD traversal and `UsdGeom.XformCache`. It provides fallback support and non-accelerated stage queries. `XformPrimView` is retained as an alias for backward compatibility [source: `source/isaaclab/isaaclab/sim/views/xform_prim_view.py:1-10`].

Sources: `source/isaaclab/isaaclab/sim/views/usd_frame_view.py:1-100` (implied)

### 3.2 FabricFrameView (PhysX Backend)
Implemented in `isaaclab_physx`, `FabricFrameView` uses NVIDIA Omniverse Fabric to accelerate transform read/write operations via Warp kernels [source: `source/isaaclab_physx/isaaclab_physx/sim/views/fabric_frame_view.py:47-86`]:
- Interacts directly with `omni:fabric:worldMatrix` and `omni:fabric:localMatrix` attributes [source: `source/isaaclab_physx/isaaclab_physx/sim/views/fabric_frame_view.py:52-56`].
- Automatically pauses Fabric hierarchy change listeners during writer scopes to prevent feedback loops [source: `source/isaaclab_physx/isaaclab_physx/sim/views/fabric_frame_view.py:94-121`].

Sources: `source/isaaclab_physx/isaaclab_physx/sim/views/fabric_frame_view.py:47-140`, `source/isaaclab_physx/test/sim/test_views_xform_prim_fabric.py:139-163`

### 3.3 NewtonSiteFrameView (Newton Backend)
Implemented in `isaaclab_newton`, `NewtonSiteFrameView` resolves frame data directly from Newton body labels without needing USD sync ticks [source: `source/isaaclab_newton/isaaclab_newton/sim/views/newton_site_frame_view.py:6-30`]:
- Uses compiled Warp kernels (such as `_compute_site_world_transforms` and `_gather_site_local_transforms`) to calculate world poses from body states [source: `source/isaaclab_newton/isaaclab_newton/sim/views/newton_site_frame_view.py:55-91`].
- Supports multi-environment expansion patterns matching body labels [source: `source/isaaclab_newton/test/sim/test_views_xform_prim_newton.py:148-169`].

Sources: `source/isaaclab_newton/isaaclab_newton/sim/views/newton_site_frame_view.py:55-115`, `source/isaaclab_newton/test/sim/test_views_xform_prim_newton.py:115-169`

---

## 4. Batched Transform Read/Write & Warp Kernels

Frame views rely on batched Warp kernels to process transform data concurrently on the GPU. For example, `_compute_site_world_transforms` combines body orientations with local site offsets:

```python
@wp.kernel
def _compute_site_world_transforms(
    body_q: wp.array(dtype=wp.transformf),
    site_body: wp.array(dtype=wp.int32),
    site_local: wp.array(dtype=wp.transformf),
    indices: wp.array(dtype=wp.int32),
    out_pos: wp.array(dtype=wp.vec3f),
    out_quat: wp.array(dtype=wp.vec4f),
):
    i = wp.tid()
    si = indices[i]
    bid = site_body[si]
    if bid == WORLD_BODY_INDEX:
        world = site_local[si]
    else:
        world = wp.transform_multiply(body_q[bid], site_local[si])
    out_pos[i] = wp.transform_get_translation(world)
    q = wp.transform_get_rotation(world)
    out_quat[i] = wp.vec4f(q[0], q[1], q[2], q[3])
```

Sources: `source/isaaclab_newton/isaaclab_newton/sim/views/newton_site_frame_view.py:55-75`

---

# Page: Interactive Scene and Cloning

# Interactive Scene and Cloning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/lab_ov/isaaclab_ov.cloner.rst](docs/source/api/lab_ov/isaaclab_ov.cloner.rst)
- [docs/source/how-to/cloning.rst](docs/source/how-to/cloning.rst)
- [examples/demos/rizon_sharpa_coffee.py](examples/demos/rizon_sharpa_coffee.py)
- [source/isaaclab/isaaclab/assets/asset_base_cfg.py](source/isaaclab/isaaclab/assets/asset_base_cfg.py)
- [source/isaaclab/isaaclab/cloner/__init__.pyi](source/isaaclab/isaaclab/cloner/__init__.pyi)
- [source/isaaclab/isaaclab/cloner/clone_plan.py](source/isaaclab/isaaclab/cloner/clone_plan.py)
- [source/isaaclab/isaaclab/cloner/cloner_cfg.py](source/isaaclab/isaaclab/cloner/cloner_cfg.py)
- [source/isaaclab/isaaclab/cloner/replicate_session.py](source/isaaclab/isaaclab/cloner/replicate_session.py)
- [source/isaaclab/isaaclab/cloner/usd.py](source/isaaclab/isaaclab/cloner/usd.py)
- [source/isaaclab/isaaclab/scene/interactive_scene.py](source/isaaclab/isaaclab/scene/interactive_scene.py)
- [source/isaaclab/isaaclab/scene/interactive_scene_cfg.py](source/isaaclab/isaaclab/scene/interactive_scene_cfg.py)
- [source/isaaclab/isaaclab/sensors/sensor_base_cfg.py](source/isaaclab/isaaclab/sensors/sensor_base_cfg.py)
- [source/isaaclab/test/cloner/test_replicate_session.py](source/isaaclab/test/cloner/test_replicate_session.py)
- [source/isaaclab/test/envs/test_event_requirements.py](source/isaaclab/test/envs/test_event_requirements.py)
- [source/isaaclab/test/scene/test_interactive_scene.py](source/isaaclab/test/scene/test_interactive_scene.py)
- [source/isaaclab/test/sim/test_cloner.py](source/isaaclab/test/sim/test_cloner.py)
- [source/isaaclab_ov/isaaclab_ov/cloner/replicate.py](source/isaaclab_ov/isaaclab_ov/cloner/replicate.py)
- [source/isaaclab_ov/isaaclab_ov/envs/mdp/events.py](source/isaaclab_ov/isaaclab_ov/envs/mdp/events.py)
- [source/isaaclab_ov/test/assets/test_rigid_object.py](source/isaaclab_ov/test/assets/test_rigid_object.py)
- [source/isaaclab_ov/test/test_randomize_rigid_body_material_mdp.py](source/isaaclab_ov/test/test_randomize_rigid_body_material_mdp.py)
- [source/isaaclab_physx/isaaclab_physx/cloner/replicate.py](source/isaaclab_physx/isaaclab_physx/cloner/replicate.py)
- [source/isaaclab_physx/isaaclab_physx/envs/mdp/events.py](source/isaaclab_physx/isaaclab_physx/envs/mdp/events.py)
- [source/isaaclab_physx/test/envs/test_events.py](source/isaaclab_physx/test/envs/test_events.py)
- [source/isaaclab_physx/test/sim/test_cloner.py](source/isaaclab_physx/test/sim/test_cloner.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/rizon_sharpa_coffee/README.md](source/isaaclab_tasks/isaaclab_tasks/contrib/rizon_sharpa_coffee/README.md)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/rizon_sharpa_coffee/assets.py](source/isaaclab_tasks/isaaclab_tasks/contrib/rizon_sharpa_coffee/assets.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/rizon_sharpa_coffee/demo_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/rizon_sharpa_coffee/demo_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/rizon_sharpa_coffee/rendering.py](source/isaaclab_tasks/isaaclab_tasks/contrib/rizon_sharpa_coffee/rendering.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/rizon_sharpa_coffee/robot.py](source/isaaclab_tasks/isaaclab_tasks/contrib/rizon_sharpa_coffee/robot.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/rizon_sharpa_coffee/scripted.py](source/isaaclab_tasks/isaaclab_tasks/contrib/rizon_sharpa_coffee/scripted.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/stack/mdp/stack_events.py](source/isaaclab_tasks/isaaclab_tasks/contrib/stack/mdp/stack_events.py)

</details>



This page explains the `InteractiveScene` composition, the cloning subsystem including clone plans and replicate sessions, USD-based cloning utilities, and backend-specific replication mechanisms for PhysX, OVPhysX, and Newton physics engines in Isaac Lab. This is a leaf page focusing on the technical details of how multi-environment scenes are configured, cloned, and instantiated efficiently with backend-aware replication.

---

## 3.4 Interactive Scene and Cloning

### Purpose and Scope

The `InteractiveScene` class serves as a central orchestrator for constructing multi-environment simulation scenes in Isaac Lab `[source/isaaclab/isaaclab/scene/interactive_scene.py:58-105]()`. It interprets an `InteractiveSceneCfg` configuration describing all assets, sensors, and environment parameters, and creates multiple environment instances by cloning prototype assets `[source/isaaclab/isaaclab/scene/interactive_scene.py:61-66]`.

Cloning follows a unified high-level lifecycle `[docs/source/how-to/cloning.rst:15-25]()`: 
- formulate a clone plan describing assets to replicate and their groupings in environments `[docs/source/how-to/cloning.rst:10-13]`,
- execute multi-backend replication steps via `ReplicateSession` (`[source/isaaclab/isaaclab/cloner/replicate_session.py:81-141]()`) using USD stage manipulation or native physics replication APIs (`[source/isaaclab_physx/isaaclab_physx/cloner/replicate.py:26-52]()`, `[source/isaaclab_ov/isaaclab_ov/cloner/replicate.py:133-148]()`),
- organize cloned entities into backend-neutral collections accessible by name or type `[source/isaaclab/isaaclab/scene/interactive_scene.py:58-105]()`.

Backend-specific replication strategies are provided for PhysX, OVPhysX, and Newton, enabling efficient resource sharing and runtime simulation initialization.

Sources:
- `source/isaaclab/isaaclab/scene/interactive_scene.py:58-105`
- `docs/source/how-to/cloning.rst:10-25`
- `source/isaaclab/isaaclab/cloner/replicate_session.py:81-141`
- `source/isaaclab_physx/isaaclab_physx/cloner/replicate.py:26-52`
- `source/isaaclab_ov/isaaclab_ov/cloner/replicate.py:133-148`

---

### 3.4.1 InteractiveScene Class Composition and Workflow

The core scene representation is the `InteractiveScene` class (`[source/isaaclab/isaaclab/scene/interactive_scene.py:58-165]()`). It performs these primary roles:

- Maintains collections of scene entities by categories such as articulations, rigid objects, deformables, cables, sensors, surface grippers, and visualization materials `[source/isaaclab/isaaclab/scene/interactive_scene.py:116-124]()`.
- Parses the given `InteractiveSceneCfg` configuration to collect asset configurations and construct clone plans `[source/isaaclab/isaaclab/scene/interactive_scene.py:137-145]()`.
- Uses the cloner subsystem (`isaaclab.cloner`) to replicate assets across the environment instances `[source/isaaclab/isaaclab/scene/interactive_scene.py:143-145]()`.
- Provides indexed and name-based access to the created assets from the scene instance `[source/isaaclab/isaaclab/scene/interactive_scene.py:68-96]()`.
- Manages simulation context (`[source/isaaclab/isaaclab/scene/interactive_scene.py:125]`) and USD stage references (`[source/isaaclab/isaaclab/scene/interactive_scene.py:126-127]()`) to perform USD-level cloning.
- Coordinates resetting and updating transform/state buffers across all contained entities.

#### Entity Access

Entities are accessible from the scene dictionary interface by the names configured in `InteractiveSceneCfg` `[source/isaaclab/isaaclab/scene/interactive_scene.py:68-96]()`:

```python
scene = InteractiveScene(cfg=MySceneCfg(num_envs=128))
robot = scene["robot"]  # Arbitrary access
robot = scene.articulations["robot"]  # Typed access
```

#### Notes on Computation Responsibilities

`InteractiveScene` limits itself to common operations on entities (resetting internal buffers, writing buffers to simulation, and updating buffers from simulation). It delegates task-specific logic like action application and observation computation to manager modules (`[source/isaaclab/isaaclab/scene/interactive_scene.py:98-105]()`).

Sources:
- `source/isaaclab/isaaclab/scene/interactive_scene.py:58-165`

---

### 3.4.2 Cloning Subsystem Overview

The cloning subsystem in `isaaclab.cloner` is a layered architecture managing multi-backend asset population `[docs/source/how-to/cloning.rst:10-13]()`:

- **Clone Plans (`ClonePlan`):** Immutable structures describing which asset prototypes exist in which world prototypes and how environments are spatially arranged `[docs/source/how-to/cloning.rst:79-84]()`.
- **Replicate Sessions (`ReplicateSession`):** Scoped contexts that coordinate cloning by preparing plans and invoking backend-specific replicators `[source/isaaclab/isaaclab/cloner/replicate_session.py:81-141]()`.
- **USD Cloning Utilities:** Low-level functions for replicating USD primitives and entire subtrees across environment namespaces `[docs/source/how-to/cloning.rst:22-24]()`.
- **Backend-Specific Replication:** Adapter mechanisms for PhysX, OVPhysX, and Newton backends to directly replicate native physics scene constructions `[source/isaaclab_physx/isaaclab_physx/cloner/replicate.py:23-52]`, `[source/isaaclab_ov/isaaclab_ov/cloner/replicate.py:133-148]()`.

Sources:
- `docs/source/how-to/cloning.rst:10-84`
- `source/isaaclab/isaaclab/cloner/replicate_session.py:81-141`
- `source/isaaclab_physx/isaaclab_physx/cloner/replicate.py:23-52`
- `source/isaaclab_ov/isaaclab_ov/cloner/replicate.py:133-148`

---

### 3.4.3 ClonePlan and ReplicateSession

A `ClonePlan` encodes the global scene architecture (`[docs/source/how-to/cloning.rst:79-84]()`):

- `asset_cfgs`: all asset configurations
- `topology`: which assets go into which world prototypes
- `env_template`: pattern describing environment namespace formatting
- `positions`: spatial origins for each environment instance

`ReplicateSession` (`[source/isaaclab/isaaclab/cloner/replicate_session.py:81-141]()`) acts as a high-level manager:
- Given asset configs, number of environments, spacing, and options, it builds a `ClonePlan` `[source/isaaclab/isaaclab/scene/interactive_scene.py:143]()`.
- It calculates discrete environment positions using `grid_transforms` `[source/isaaclab/isaaclab/scene/interactive_scene.py:147]()`.
- It invokes USD and physics backend replications based on declared `cloning_contexts` `[source/isaaclab/isaaclab/cloner/replicate_session.py:116-140]()`.

```mermaid
flowchart TD
    A["InteractiveSceneCfg"] --> B["_collect_asset_cfgs"]
    B --> C["ReplicateSession"]
    C --> D["ClonePlan"]
    D --> E["UsdReplicateContext"]
    D --> F["PhysxReplicateContext"]
    D --> G["OvPhysxReplicateContext"]
    E & F & G --> H["Simulation Runtime Initialized"]
```
Sources:
- `source/isaaclab/isaaclab/scene/interactive_scene.py:137-152`
- `source/isaaclab/isaaclab/cloner/replicate_session.py:81-141`
- `docs/source/how-to/cloning.rst:79-84`

---

### 3.4.4 USD Cloning

USD-level cloning is the canonical composition of static assets and is backend-neutral `[docs/source/how-to/cloning.rst:10-13]()`. The utility function `usd_replicate` replicates USD primitive trees under source paths to destination environment namespaces `[docs/source/test/sim/test_cloner.py:59-65]()`. It is optimized to handle nested child prims, preserving authored local transforms and schema metadata `[docs/source/test/sim/test_cloner.py:93-125]()`.

USD cloning supports mask-based replication (replicating only to appropriate environment subsets) and preserves relative offsets between prototypes and environment roots `[docs/source/test/sim/test_cloner.py:55-74]`, `[source/isaaclab/test/sim/test_cloner.py:93-125]()`.

```mermaid
flowchart LR
    subgraph USDStage ["USD Stage"]
        SourceTemplate["/World/template/Robot"]
        WorldEnv0["/World/envs/env_0/Robot"]
        WorldEnv1["/World/envs/env_1/Robot"]
    end

    SourceTemplate -->|usd_replicate| WorldEnv0
    SourceTemplate -->|usd_replicate| WorldEnv1
```
Sources:
- `docs/source/how-to/cloning.rst:10-13`
- `source/isaaclab/test/sim/test_cloner.py:40-125`

---

### 3.4.5 Backend-Specific Replication

Replication to backends is necessary to create native physics representations for environment clones.

#### PhysX Replication

PhysX replication uses a native replicator interface managed by `PhysxReplicateContext` (`[source/isaaclab_physx/isaaclab_physx/cloner/replicate.py:23-52]()`). The procedure:
- Retrieves source prototype paths and world prototype templates `[source/isaaclab_physx/isaaclab_physx/cloner/replicate.py:38-41]()`.
- Invokes `_replicate_instances` to batch replicate physics worlds using the PhysX replicator interface (`[source/isaaclab_physx/isaaclab_physx/cloner/replicate.py:51]`, `[source/isaaclab_physx/isaaclab_physx/cloner/replicate.py:147-152]()`).
- Excludes self-replication when the source environment matches a destination `[source/isaaclab_physx/isaaclab_physx/cloner/replicate.py:51]`, `[source/isaaclab_physx/isaaclab_physx/cloner/replicate.py:114-117]()`.

#### OVPhysX Replication

OVPhysX replication uses `OvPhysxReplicateContext` (`[source/isaaclab_ov/isaaclab_ov/cloner/replicate.py:133-148]()`). It constructs `CloneRecipe` objects (`[source/isaaclab_ov/isaaclab_ov/cloner/replicate.py:42-130]()`) that validate joint limits, rotation axes, and tendon layouts across variants before registering instances with Omniverse staging systems.

#### Newton Replication

Newton replication compiles model builders and topology definitions to construct multi-physics representations for CPU/GPU warp-based solvers, integrating custom geometry, terrain heightfields, and deformables `[source/isaaclab_tasks/isaaclab_tasks/contrib/rizon_sharpa_coffee/demo_env_cfg.py:60-101]()`.

```mermaid
sequenceDiagram
    participant ReplicateSession as ReplicateSession
    participant PhysXCtx as PhysxReplicateContext
    participant OVPhysXCtx as OvPhysxReplicateContext
    participant Stage as Usd.Stage

    ReplicateSession->>PhysXCtx: replicate(plan, asset_prototype_ids)
    PhysXCtx->>Stage: get_physx_replicator_interface()
    ReplicateSession->>OVPhysXCtx: replicate(plan, asset_prototype_ids)
    OVPhysXCtx->>Stage: _clone_recipes & ovstage replication
```
Sources:
- `source/isaaclab_physx/isaaclab_physx/cloner/replicate.py:23-152`
- `source/isaaclab_ov/isaaclab_ov/cloner/replicate.py:42-148`
- `source/isaaclab_tasks/isaaclab_tasks/contrib/rizon_sharpa_coffee/demo_env_cfg.py:60-101`

---

### 3.4.6 Data Flow Summary and Key Classes/Functions

| Concept                  | Code Entity / File                                       | Description                                                             |
|--------------------------|---------------------------------------------------------|-------------------------------------------------------------------------|
| Interactive Scene        | `InteractiveScene` (`scene/interactive_scene.py`)       | Container for scene entities, parses config, invokes cloning            |
| Clone Plan               | `ClonePlan` (`cloner/clone_plan.py`)                     | Immutable description of assets and environment prototype layout        |
| Replicate Session        | `ReplicateSession` (`cloner/replicate_session.py`)       | Context manager for clone plan execution and backend replication        |
| USD Replication          | `usd_replicate` (`cloner/usd.py`)                        | Function to replicate USD prim trees to new environment namespaces      |
| PhysX Replication        | `PhysxReplicateContext` (`isaaclab_physx/cloner/replicate.py`) | Native PhysX replicator batched for environment groups                   |
| OVPhysX Replication      | `OvPhysxReplicateContext` (`isaaclab_ov/isaaclab_ov/cloner/replicate.py`) | Omniverse stage clone recipes and physics replication                   |

Sources:
- `source/isaaclab/isaaclab/scene/interactive_scene.py:58-165`
- `source/isaaclab/isaaclab/cloner/replicate_session.py:81-141`
- `source/isaaclab_physx/isaaclab_physx/cloner/replicate.py:23-52`
- `source/isaaclab_ov/isaaclab_ov/cloner/replicate.py:133-148`

---

### 3.4.7 Mermaid Diagrams

#### Diagram 1: Natural Space to Code Entities for InteractiveScene and Cloning Subsystem

```mermaid
graph TD
    UserSceneCfg["InteractiveSceneCfg"] --> InteractiveSceneClass["InteractiveScene [isaaclab.scene.interactive_scene.InteractiveScene]"]
    InteractiveSceneClass --> CollectCfgs["_collect_asset_cfgs [isaaclab.scene.interactive_scene]"]
    CollectCfgs --> ReplicateSessionClass["ReplicateSession [isaaclab.cloner.replicate_session.ReplicateSession]"]
    ReplicateSessionClass --> ClonePlanObj["ClonePlan [isaaclab.cloner.clone_plan.ClonePlan]"]
    ClonePlanObj --> UsdContext["UsdReplicateContext [isaaclab.cloner.usd.UsdReplicateContext]"]
    ClonePlanObj --> PhysXContext["PhysxReplicateContext [isaaclab_physx.cloner.replicate.PhysxReplicateContext]"]
    ClonePlanObj --> OVPhysXContext["OvPhysxReplicateContext [isaaclab_ov.cloner.replicate.OvPhysxReplicateContext]"]

    subgraph CodeEntitySpace ["Code Entity Space"]
    InteractiveSceneClass
    CollectCfgs
    ReplicateSessionClass
    ClonePlanObj
    UsdContext
    PhysXContext
    OVPhysXContext
    end
```

#### Diagram 2: Backend-Specific Replication Architecture Flow

```mermaid
sequenceDiagram
    participant Scene as InteractiveScene [interactive_scene.py]
    participant Session as ReplicateSession [replicate_session.py]
    participant PhysX as PhysxReplicateContext [replicate.py]
    participant OV as OvPhysxReplicateContext [replicate.py]

    Scene->>Session: with ReplicateSession(...) as session:
    Session->>PhysX: replicate(plan, asset_prototype_ids)
    Session->>OV: replicate(plan, asset_prototype_ids)
    PhysX-->>Scene: Native PhysX instances bound
    OV-->>Scene: OVPhysX clone recipes published
```

Sources:
- `source/isaaclab/isaaclab/scene/interactive_scene.py:107-156`
- `source/isaaclab/isaaclab/cloner/replicate_session.py:81-141`
- `source/isaaclab_physx/isaaclab_physx/cloner/replicate.py:23-52`
- `source/isaaclab_ov/isaaclab_ov/cloner/replicate.py:133-148`

---

# Page: Assets: Articulation and RigidObject

# Assets: Articulation and RigidObject

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/isaaclab/isaaclab/assets/articulation/articulation.py](source/isaaclab/isaaclab/assets/articulation/articulation.py)
- [source/isaaclab/isaaclab/assets/articulation/articulation_cfg.py](source/isaaclab/isaaclab/assets/articulation/articulation_cfg.py)
- [source/isaaclab/isaaclab/assets/articulation/ordering_kernels.py](source/isaaclab/isaaclab/assets/articulation/ordering_kernels.py)
- [source/isaaclab/isaaclab/assets/rigid_object/rigid_object.py](source/isaaclab/isaaclab/assets/rigid_object/rigid_object.py)
- [source/isaaclab/isaaclab/assets/rigid_object/rigid_object_cfg.py](source/isaaclab/isaaclab/assets/rigid_object/rigid_object_cfg.py)
- [source/isaaclab/isaaclab/assets/rigid_object_collection/rigid_object_collection.py](source/isaaclab/isaaclab/assets/rigid_object_collection/rigid_object_collection.py)
- [source/isaaclab/isaaclab/assets/rigid_object_collection/rigid_object_collection_cfg.py](source/isaaclab/isaaclab/assets/rigid_object_collection/rigid_object_collection_cfg.py)
- [source/isaaclab/test/assets/test_articulation_ordering_kernels.py](source/isaaclab/test/assets/test_articulation_ordering_kernels.py)
- [source/isaaclab_newton/isaaclab_newton/assets/articulation/articulation.py](source/isaaclab_newton/isaaclab_newton/assets/articulation/articulation.py)
- [source/isaaclab_newton/isaaclab_newton/assets/articulation/articulation_data.py](source/isaaclab_newton/isaaclab_newton/assets/articulation/articulation_data.py)
- [source/isaaclab_newton/isaaclab_newton/assets/articulation/kernels.py](source/isaaclab_newton/isaaclab_newton/assets/articulation/kernels.py)
- [source/isaaclab_newton/isaaclab_newton/assets/kernels.py](source/isaaclab_newton/isaaclab_newton/assets/kernels.py)
- [source/isaaclab_newton/isaaclab_newton/assets/rigid_object/rigid_object.py](source/isaaclab_newton/isaaclab_newton/assets/rigid_object/rigid_object.py)
- [source/isaaclab_newton/isaaclab_newton/assets/rigid_object/rigid_object_data.py](source/isaaclab_newton/isaaclab_newton/assets/rigid_object/rigid_object_data.py)
- [source/isaaclab_newton/isaaclab_newton/assets/rigid_object_collection/rigid_object_collection.py](source/isaaclab_newton/isaaclab_newton/assets/rigid_object_collection/rigid_object_collection.py)
- [source/isaaclab_newton/isaaclab_newton/assets/rigid_object_collection/rigid_object_collection_data.py](source/isaaclab_newton/isaaclab_newton/assets/rigid_object_collection/rigid_object_collection_data.py)
- [source/isaaclab_newton/test/assets/test_articulation.py](source/isaaclab_newton/test/assets/test_articulation.py)
- [source/isaaclab_newton/test/assets/test_rigid_object.py](source/isaaclab_newton/test/assets/test_rigid_object.py)
- [source/isaaclab_ov/isaaclab_ov/assets/articulation/articulation.py](source/isaaclab_ov/isaaclab_ov/assets/articulation/articulation.py)
- [source/isaaclab_ov/isaaclab_ov/assets/articulation/articulation_data.py](source/isaaclab_ov/isaaclab_ov/assets/articulation/articulation_data.py)
- [source/isaaclab_ov/isaaclab_ov/assets/rigid_object/rigid_object.py](source/isaaclab_ov/isaaclab_ov/assets/rigid_object/rigid_object.py)
- [source/isaaclab_ov/isaaclab_ov/assets/rigid_object/rigid_object_data.py](source/isaaclab_ov/isaaclab_ov/assets/rigid_object/rigid_object_data.py)
- [source/isaaclab_ov/isaaclab_ov/assets/rigid_object_collection/rigid_object_collection.py](source/isaaclab_ov/isaaclab_ov/assets/rigid_object_collection/rigid_object_collection.py)
- [source/isaaclab_ov/isaaclab_ov/assets/rigid_object_collection/rigid_object_collection_data.py](source/isaaclab_ov/isaaclab_ov/assets/rigid_object_collection/rigid_object_collection_data.py)
- [source/isaaclab_ov/test/assets/test_articulation.py](source/isaaclab_ov/test/assets/test_articulation.py)
- [source/isaaclab_physx/isaaclab_physx/assets/articulation/articulation.py](source/isaaclab_physx/isaaclab_physx/assets/articulation/articulation.py)
- [source/isaaclab_physx/isaaclab_physx/assets/articulation/articulation_data.py](source/isaaclab_physx/isaaclab_physx/assets/articulation/articulation_data.py)
- [source/isaaclab_physx/isaaclab_physx/assets/articulation/kernels.py](source/isaaclab_physx/isaaclab_physx/assets/articulation/kernels.py)
- [source/isaaclab_physx/isaaclab_physx/assets/kernels.py](source/isaaclab_physx/isaaclab_physx/assets/kernels.py)
- [source/isaaclab_physx/isaaclab_physx/assets/rigid_object/rigid_object.py](source/isaaclab_physx/isaaclab_physx/assets/rigid_object/rigid_object.py)
- [source/isaaclab_physx/isaaclab_physx/assets/rigid_object/rigid_object_data.py](source/isaaclab_physx/isaaclab_physx/assets/rigid_object/rigid_object_data.py)
- [source/isaaclab_physx/isaaclab_physx/assets/rigid_object_collection/rigid_object_collection.py](source/isaaclab_physx/isaaclab_physx/assets/rigid_object_collection/rigid_object_collection.py)
- [source/isaaclab_physx/isaaclab_physx/assets/rigid_object_collection/rigid_object_collection_data.py](source/isaaclab_physx/isaaclab_physx/assets/rigid_object_collection/rigid_object_collection_data.py)
- [source/isaaclab_physx/test/assets/test_articulation.py](source/isaaclab_physx/test/assets/test_articulation.py)

</details>



## Purpose and Scope

This page provides a detailed technical overview of backend-neutral asset factories in Isaac Lab for physically simulated entities: **Articulation**, **RigidObject**, **RigidObjectCollection**, and deformables. It describes their configuration systems, key data classes, backend-specific implementations (primarily PhysX and Newton via `FactoryBase`), and interaction patterns with simulation backends.

---

## Backend-Neutral Asset Architecture and Factory Pattern

Isaac Lab separates core asset APIs from backend-specific implementations using a factory pattern. The base classes define standard interfaces, while backend-specific packages (`isaaclab_physx`, `isaaclab_newton`, `isaaclab_ov`) implement the concrete behavior.

Diagram: Factory Resolution to Code Entities

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserAsset["User Asset Request"]
        BackendNeutralFactory["Backend-Neutral Factory"]
        PhysXBackend["PhysX Backend Implementation"]
        NewtonBackend["Newton Backend Implementation"]
    end

    subgraph "Code Entity Space"
        FactoryBaseClass["isaaclab.assets.articulation.Articulation.__new__\n[source/isaaclab/isaaclab/assets/articulation/articulation.py:19-29]()"]
        PhysXImpl["isaaclab_physx.assets.articulation.Articulation\n[source/isaaclab_physx/isaaclab_physx/assets/articulation/articulation.py:51-116]()"]
        NewtonImpl["isaaclab_newton.assets.articulation.Articulation\n[source/isaaclab_newton/isaaclab_newton/assets/articulation/articulation.py:88-140]()"]
    end

    UserAsset --> BackendNeutralFactory
    BackendNeutralFactory --> FactoryBaseClass
    FactoryBaseClass -->|"backend='physx'"| PhysXImpl
    FactoryBaseClass -->|"backend='newton'"| NewtonImpl
```

Sources:  
[source/isaaclab/isaaclab/assets/articulation/articulation.py:19-29]()  
[source/isaaclab_physx/isaaclab_physx/assets/articulation/articulation.py:51-116]()  
[source/isaaclab_newton/isaaclab_newton/assets/articulation/articulation.py:88-140]()

---

## Asset Classes and Configuration System

Assets are configured using declarative configuration classes (`*Cfg`) specifying spawn parameters, initial states, and actuator configurations.

| Asset Type | Description | Configuration Class | Primary Implementation Classes |
|------------|-------------|---------------------|--------------------------------|
| **Articulation** | Multi-rigid-body systems connected by joints | `ArticulationCfg` | `isaaclab.assets.Articulation`, `isaaclab_physx.assets.articulation.Articulation`, `isaaclab_newton.assets.articulation.Articulation` |
| **RigidObject** | Single rigid bodies | `RigidObjectCfg` | `isaaclab.assets.RigidObject`, `isaaclab_physx.assets.rigid_object.RigidObject`, `isaaclab_newton.assets.rigid_object.RigidObject` |
| **RigidObjectCollection** | Batched multiple rigid objects | `RigidObjectCollectionCfg` | `isaaclab.assets.RigidObjectCollection`, `isaaclab_physx.assets.rigid_object_collection.RigidObjectCollection`, `isaaclab_newton.assets.rigid_object_collection.RigidObjectCollection` |

Sources:  
[source/isaaclab/isaaclab/assets/articulation/articulation.py:19-29]()  
[source/isaaclab/isaaclab/assets/rigid_object/rigid_object.py:29]()  
[source/isaaclab/isaaclab/assets/rigid_object_collection/rigid_object_collection.py:31]()

---

## Asset Lifecycle and Data Synchronization Flow

Diagram: Runtime Data Flow and State Synchronization

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        UserCode["User Application / Policy"]
        WriteCommand["Write Commands to Simulation"]
        SimStep["Simulation Context Step"]
        StateUpdate["Update Asset Data Buffers"]
    end

    subgraph "Code_Entity_Space"
        WriteMethod["Articulation.write_data_to_sim()\n[source/isaaclab_physx/isaaclab_physx/assets/articulation/articulation.py:80-90]()"]
        SimContextStep["SimulationContext.step()\n[source/isaaclab_newton/test/assets/test_articulation.py:126-128]()"]
        UpdateMethod["ArticulationData.update()\n[source/isaaclab_newton/isaaclab_newton/assets/articulation/articulation_data.py:150-158]()"]
        RootView["ArticulationView / RigidBodyView\n[source/isaaclab_newton/isaaclab_newton/assets/rigid_object/rigid_object.py:88-95]()"]
    end

    UserCode --> WriteCommand
    WriteCommand --> WriteMethod
    WriteMethod --> RootView
    UserCode --> SimStep
    SimStep --> SimContextStep
    SimContextStep --> StateUpdate
    StateUpdate --> UpdateMethod
    UpdateMethod --> RootView
```

Sources:  
[source/isaaclab_physx/isaaclab_physx/assets/articulation/articulation.py:80-90]()  
[source/isaaclab_newton/test/assets/test_articulation.py:126-128]()  
[source/isaaclab_newton/isaaclab_newton/assets/articulation/articulation_data.py:150-158]()  
[source/isaaclab_newton/isaaclab_newton/assets/rigid_object/rigid_object.py:88-95]()

---

## Per-Backend Implementations

### PhysX Backend (`isaaclab_physx`)
- Interacts with Isaac Sim's native tensor API (`omni.physics.tensors`).
- Implements a pull-to-refresh model where property getters fetch fresh data from the PhysX tensor API on first access per timestamp and cache results.
- Supports Fabric synchronization for GPU-accelerated pipelines.

Sources:  
[source/isaaclab_physx/isaaclab_physx/assets/articulation/articulation.py:51-116]()  
[source/isaaclab_physx/isaaclab_physx/assets/articulation/articulation_data.py:38-75]()

### Newton Backend (`isaaclab_newton`)
- Integrates with NVIDIA Warp and the `newton` physics library.
- Manages states via `ArticulationView` from `newton.selection`.
- Supports advanced solvers (VBD, XPBD, MJWarp) with integrated rigid and compliant dynamics.

Sources:  
[source/isaaclab_newton/isaaclab_newton/assets/articulation/articulation.py:88-152]()  
[source/isaaclab_newton/isaaclab_newton/assets/articulation/articulation_data.py:68-127]()  
[source/isaaclab_newton/isaaclab_newton/assets/rigid_object/rigid_object.py:34-95]()

---

## Force and Wrench Application

Assets utilize `WrenchComposer` instances to apply external forces and torques:
- **Instantaneous Wrench Composer:** Resets automatically at the end of each simulation step (`_instantaneous_wrench_composer`).
- **Permanent Wrench Composer:** Persists across simulation steps until explicitly modified or reset (`_permanent_wrench_composer`).

Sources:  
[source/isaaclab_newton/isaaclab_newton/assets/rigid_object/rigid_object.py:97-116]()  
[source/isaaclab_newton/isaaclab_newton/assets/rigid_object/rigid_object.py:135-164]()

---

# Page: Actuators and Controllers

# Actuators and Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/actuator-group/dc_motor_clipping.jpg](docs/source/_static/actuator-group/dc_motor_clipping.jpg)
- [docs/source/api/lab/isaaclab.actuators.rst](docs/source/api/lab/isaaclab.actuators.rst)
- [docs/source/api/lab/isaaclab.terrains.rst](docs/source/api/lab/isaaclab.terrains.rst)
- [docs/source/concepts/actuators.rst](docs/source/concepts/actuators.rst)
- [docs/source/how-to/train_microduck.rst](docs/source/how-to/train_microduck.rst)
- [scripts/benchmarks/test/test_benchmark_smoke.py](scripts/benchmarks/test/test_benchmark_smoke.py)
- [scripts/benchmarks/test/test_training_adapters.py](scripts/benchmarks/test/test_training_adapters.py)
- [source/isaaclab/isaaclab/actuators/actuator_base.py](source/isaaclab/isaaclab/actuators/actuator_base.py)
- [source/isaaclab/isaaclab/actuators/actuator_base_cfg.py](source/isaaclab/isaaclab/actuators/actuator_base_cfg.py)
- [source/isaaclab/isaaclab/actuators/actuator_cfg.py](source/isaaclab/isaaclab/actuators/actuator_cfg.py)
- [source/isaaclab/isaaclab/actuators/actuator_net.py](source/isaaclab/isaaclab/actuators/actuator_net.py)
- [source/isaaclab/isaaclab/actuators/actuator_pd.py](source/isaaclab/isaaclab/actuators/actuator_pd.py)
- [source/isaaclab/isaaclab/assets/articulation/articulation_data.py](source/isaaclab/isaaclab/assets/articulation/articulation_data.py)
- [source/isaaclab/isaaclab/assets/deformable_object/base_deformable_object_data.py](source/isaaclab/isaaclab/assets/deformable_object/base_deformable_object_data.py)
- [source/isaaclab/isaaclab/assets/rigid_object/rigid_object_data.py](source/isaaclab/isaaclab/assets/rigid_object/rigid_object_data.py)
- [source/isaaclab/isaaclab/assets/rigid_object_collection/rigid_object_collection_data.py](source/isaaclab/isaaclab/assets/rigid_object_collection/rigid_object_collection_data.py)
- [source/isaaclab/isaaclab/controllers/rmp_flow.py](source/isaaclab/isaaclab/controllers/rmp_flow.py)
- [source/isaaclab/isaaclab/controllers/utils.py](source/isaaclab/isaaclab/controllers/utils.py)
- [source/isaaclab/isaaclab/envs/mdp/actions/pink_task_space_actions.py](source/isaaclab/isaaclab/envs/mdp/actions/pink_task_space_actions.py)
- [source/isaaclab/isaaclab/envs/mdp/actions/rmpflow_actions_cfg.py](source/isaaclab/isaaclab/envs/mdp/actions/rmpflow_actions_cfg.py)
- [source/isaaclab/isaaclab/envs/mdp/actions/rmpflow_task_space_actions.py](source/isaaclab/isaaclab/envs/mdp/actions/rmpflow_task_space_actions.py)
- [source/isaaclab/isaaclab/envs/mdp/actions/task_space_actions.py](source/isaaclab/isaaclab/envs/mdp/actions/task_space_actions.py)
- [source/isaaclab/isaaclab/terrains/__init__.pyi](source/isaaclab/isaaclab/terrains/__init__.pyi)
- [source/isaaclab/isaaclab/terrains/trimesh/__init__.pyi](source/isaaclab/isaaclab/terrains/trimesh/__init__.pyi)
- [source/isaaclab/isaaclab/terrains/trimesh/mesh_terrains.py](source/isaaclab/isaaclab/terrains/trimesh/mesh_terrains.py)
- [source/isaaclab/isaaclab/terrains/trimesh/mesh_terrains_cfg.py](source/isaaclab/isaaclab/terrains/trimesh/mesh_terrains_cfg.py)
- [source/isaaclab/test/actuators/test_dc_motor.py](source/isaaclab/test/actuators/test_dc_motor.py)
- [source/isaaclab/test/actuators/test_ideal_pd_actuator.py](source/isaaclab/test/actuators/test_ideal_pd_actuator.py)
- [source/isaaclab/test/actuators/test_implicit_actuator.py](source/isaaclab/test/actuators/test_implicit_actuator.py)
- [source/isaaclab/test/controllers/test_operational_space.py](source/isaaclab/test/controllers/test_operational_space.py)
- [source/isaaclab/test/controllers/test_pink_ik_components.py](source/isaaclab/test/controllers/test_pink_ik_components.py)
- [source/isaaclab/test/envs/test_diffik_jacobian_aliasing.py](source/isaaclab/test/envs/test_diffik_jacobian_aliasing.py)
- [source/isaaclab/test/terrains/test_terrain_generator.py](source/isaaclab/test/terrains/test_terrain_generator.py)
- [source/isaaclab_ov/test/sensors/test_frame_transformer.py](source/isaaclab_ov/test/sensors/test_frame_transformer.py)
- [source/isaaclab_ov/test/sensors/test_imu.py](source/isaaclab_ov/test/sensors/test_imu.py)
- [source/isaaclab_ov/test/sensors/test_pva.py](source/isaaclab_ov/test/sensors/test_pva.py)
- [source/isaaclab_physx/isaaclab_physx/assets/deformable_object/deformable_object.py](source/isaaclab_physx/isaaclab_physx/assets/deformable_object/deformable_object.py)
- [source/isaaclab_physx/isaaclab_physx/assets/deformable_object/deformable_object_data.py](source/isaaclab_physx/isaaclab_physx/assets/deformable_object/deformable_object_data.py)
- [source/isaaclab_physx/isaaclab_physx/assets/surface_gripper/surface_gripper.py](source/isaaclab_physx/isaaclab_physx/assets/surface_gripper/surface_gripper.py)
- [source/isaaclab_physx/test/assets/test_surface_gripper.py](source/isaaclab_physx/test/assets/test_surface_gripper.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/microduck/agents/rsl_rl_ppo_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/microduck/agents/rsl_rl_ppo_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/microduck/flat_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/microduck/flat_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/microduck/mdp/__init__.pyi](source/isaaclab_tasks/isaaclab_tasks/contrib/microduck/mdp/__init__.pyi)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/microduck/mdp/commands.py](source/isaaclab_tasks/isaaclab_tasks/contrib/microduck/mdp/commands.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/microduck/mdp/curriculums.py](source/isaaclab_tasks/isaaclab_tasks/contrib/microduck/mdp/curriculums.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/microduck/mdp/rewards.py](source/isaaclab_tasks/isaaclab_tasks/contrib/microduck/mdp/rewards.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/microduck/rough_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/microduck/rough_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/place/config/agibot/place_toy2box_rmp_rel_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/place/config/agibot/place_toy2box_rmp_rel_env_cfg.py)
- [source/isaaclab_tasks/test/contrib/test_agibot_place_env_cfg.py](source/isaaclab_tasks/test/contrib/test_agibot_place_env_cfg.py)

</details>



This page documents the actuator models and controller interfaces in Isaac Lab that transform high-level action commands into joint-level control signals [docs/source/concepts/actuators.rst:1-10](). These components bridge the gap between reinforcement learning policies (which output abstract actions) and the physics simulation (which requires joint torques or positions) [source/isaaclab/isaaclab/actuators/actuator_base.py:88-105]().

---

## Actuators Architecture and Models

Isaac Lab provides a modular actuator system supporting both implicit physics-engine drives and explicit Python/Warp-modeled actuator dynamics [docs/source/concepts/actuators.rst:11-23]().

### Implicit vs. Explicit Actuators

- **Implicit Actuators (`ImplicitActuator`)**: Handled natively by the physics backend’s internal joint drive solver (e.g., PhysX). Stiffness, damping, and solver limits are passed directly to the simulation [source/isaaclab/isaaclab/actuators/actuator_pd.py:37-48]().
- **Explicit Actuators (`IdealPDActuator`, `DCMotor`, `DelayedPDActuator`, `RemotizedPDActuator`, `ActuatorNetMLP`, `ActuatorNetLSTM`)**: Modeled externally in Isaac Lab to compute joint efforts, enforce custom clipping, and handle delays, gearing, or learned behaviors [docs/source/concepts/actuators.rst:19-23]().

```mermaid
graph TD
    classDef default font-family:monospace;
    
    subgraph "CodeEntitySpace"
        A["ActuatorBase"] --> B["ImplicitActuator"]
        A --> C["ActuatorBase (Explicit)"]
        C --> D["IdealPDActuator"]
        C --> E["DCMotor"]
        C --> F["DelayedPDActuator"]
        C --> G["RemotizedPDActuator"]
        C --> H["ActuatorNetMLP"]
        C --> I["ActuatorNetLSTM"]
    end
```

**Diagram: Actuator Model Hierarchy**

Sources: [source/isaaclab/isaaclab/actuators/actuator_base.py:88-111](), [source/isaaclab/isaaclab/actuators/actuator_pd.py:37-50](), [docs/source/concepts/actuators.rst:35-85]()

### Key Actuator Implementations

| Actuator Model | Class Name | Description | Source File Range |
| :--- | :--- | :--- | :--- |
| Implicit | `ImplicitActuator` | Passes stiffness, damping, and solver effort limits to the physics backend [source/isaaclab/isaaclab/actuators/actuator_pd.py:37-48](). | [source/isaaclab/isaaclab/actuators/actuator_pd.py:37-160]() |
| Ideal PD | `IdealPDActuator` | Explicit PD controller computing $\tau = k_p (q_{des}-q) + k_d(\dot{q}_{des}-\dot{q}) + \tau_{ff}$ with model-side clipping [docs/source/concepts/actuators.rst:55-59](). | [docs/source/concepts/actuators.rst:55-59]() |
| DC Motor | `DCMotor` | Adds a linear four-quadrant torque-speed curve, velocity limits, and stall torque [docs/source/concepts/actuators.rst:60-64](). | [docs/source/concepts/actuators.rst:60-64]() |
| Delayed PD | `DelayedPDActuator` | Applies ideal PD to commands buffered across a circular delay queue [docs/source/concepts/actuators.rst:65-69](). | [docs/source/concepts/actuators.rst:65-69]() |
| Actuator Net | `ActuatorNetMLP` / `ActuatorNetLSTM` | Learned neural networks predicting joint torques from history [docs/source/concepts/actuators.rst:75-79](). | [docs/source/concepts/actuators.rst:75-79]() |

Sources: [source/isaaclab/isaaclab/actuators/actuator_base.py:88-156](), [source/isaaclab/isaaclab/actuators/actuator_pd.py:37-160](), [docs/source/concepts/actuators.rst:35-85]()

---

## Controllers

Controllers translate policy-level task-space or joint-space commands into targets accepted by actuator groups.

### 1. Differential Inverse Kinematics (IK) Controller (`DifferentialIKController`)
- Computes joint velocity commands from end-effector twist inputs using the robot Jacobian [source/isaaclab/isaaclab/envs/mdp/actions/task_space_actions.py:34-100]().
- Implements Damped Least Squares (DLS) and null-space joint limit avoidance [source/isaaclab/isaaclab/envs/mdp/actions/task_space_actions.py:90-96]().

### 2. Operational Space Controller (`OperationalSpaceController`)
- Operates in task space accounting for full robot dynamics and mass matrices [source/isaaclab/test/controllers/test_operational_space.py:24-31]().
- Computes joint torques for operational space tracking [source/isaaclab/test/controllers/test_operational_space.py:24-31]().

### 3. Pink IK Controller (`PinkIKController`)
- Uses the Pink differentiable IK formulation (backed by quadratic programming over tasks) [source/isaaclab/isaaclab/envs/mdp/actions/pink_task_space_actions.py:27-95]().
- Maps Isaac Lab joints to Pink frame tasks and postural objectives [source/isaaclab/isaaclab/envs/mdp/actions/pink_task_space_actions.py:65-96]().

### 4. RMPFlow Controller (`RmpFlowController`)
- Integrates NVIDIA's Lula library for Riemannian Motion Policy flow, providing reactive, collision-avoiding joint targets [docs/source/concepts/actuators.rst:1-10]().

```mermaid
graph TD
    classDef default font-family:monospace;

    subgraph "NaturalLanguageSpace_to_CodeSpace"
        Policy["Policy / Environment Action"] --> ActionTerm["ActionTerm subclasses<br/>(DifferentialInverseKinematicsAction,<br/>PinkInverseKinematicsAction,<br/>RMPFlowActionCfg)"]
        ActionTerm --> Controller["Controller classes<br/>(DifferentialIKController,<br/>PinkIKController,<br/>RmpFlowController)"]
        Controller --> Actuators["Actuator Collection<br/>(ImplicitActuator / IdealPDActuator)"]
        Actuators --> Sim["Physics Simulation Backend<br/>(PhysX / Newton)"]
    end
```

**Diagram: Control Pipeline Mapping**

Sources: [source/isaaclab/isaaclab/envs/mdp/actions/task_space_actions.py:34-100](), [source/isaaclab/isaaclab/envs/mdp/actions/pink_task_space_actions.py:27-96](), [docs/source/concepts/actuators.rst:11-28]()

---

## Summary

Isaac Lab provides a robust, modular framework bridging high-level policies with low-level simulation actuators and controllers [docs/source/concepts/actuators.rst:1-10](). Through configurable action terms, inverse kinematics solvers, and pluggable actuator models, users can accurately simulate both abstract control policies and complex physical robot dynamics [source/isaaclab/isaaclab/actuators/actuator_base.py:88-105]().

Sources: [source/isaaclab/isaaclab/actuators/actuator_base.py:88-105](), [docs/source/concepts/actuators.rst:1-10]()

---

# Page: Sensors

# Sensors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [docs/source/concepts/sensors/contact_sensor.rst](docs/source/concepts/sensors/contact_sensor.rst)
- [docs/source/concepts/sensors/joint_wrench_sensor.rst](docs/source/concepts/sensors/joint_wrench_sensor.rst)
- [source/isaaclab/isaaclab/assets/asset_base.py](source/isaaclab/isaaclab/assets/asset_base.py)
- [source/isaaclab/isaaclab/envs/mdp/curriculums.py](source/isaaclab/isaaclab/envs/mdp/curriculums.py)
- [source/isaaclab/isaaclab/envs/mdp/events.py](source/isaaclab/isaaclab/envs/mdp/events.py)
- [source/isaaclab/isaaclab/managers/event_manager.py](source/isaaclab/isaaclab/managers/event_manager.py)
- [source/isaaclab/isaaclab/renderers/render_context.py](source/isaaclab/isaaclab/renderers/render_context.py)
- [source/isaaclab/isaaclab/sensors/camera/camera.py](source/isaaclab/isaaclab/sensors/camera/camera.py)
- [source/isaaclab/isaaclab/sensors/camera/tiled_camera.py](source/isaaclab/isaaclab/sensors/camera/tiled_camera.py)
- [source/isaaclab/isaaclab/sensors/contact_sensor/base_contact_sensor.py](source/isaaclab/isaaclab/sensors/contact_sensor/base_contact_sensor.py)
- [source/isaaclab/isaaclab/sensors/contact_sensor/base_contact_sensor_data.py](source/isaaclab/isaaclab/sensors/contact_sensor/base_contact_sensor_data.py)
- [source/isaaclab/isaaclab/sensors/contact_sensor/contact_sensor.py](source/isaaclab/isaaclab/sensors/contact_sensor/contact_sensor.py)
- [source/isaaclab/isaaclab/sensors/contact_sensor/contact_sensor_cfg.py](source/isaaclab/isaaclab/sensors/contact_sensor/contact_sensor_cfg.py)
- [source/isaaclab/isaaclab/sensors/contact_sensor/contact_sensor_data.py](source/isaaclab/isaaclab/sensors/contact_sensor/contact_sensor_data.py)
- [source/isaaclab/isaaclab/sensors/imu/imu.py](source/isaaclab/isaaclab/sensors/imu/imu.py)
- [source/isaaclab/isaaclab/sensors/imu/imu_data.py](source/isaaclab/isaaclab/sensors/imu/imu_data.py)
- [source/isaaclab/isaaclab/sensors/kernels.py](source/isaaclab/isaaclab/sensors/kernels.py)
- [source/isaaclab/isaaclab/sensors/ray_caster/base_multi_mesh_ray_caster.py](source/isaaclab/isaaclab/sensors/ray_caster/base_multi_mesh_ray_caster.py)
- [source/isaaclab/isaaclab/sensors/ray_caster/base_ray_caster_camera.py](source/isaaclab/isaaclab/sensors/ray_caster/base_ray_caster_camera.py)
- [source/isaaclab/isaaclab/sensors/ray_caster/multi_mesh_ray_caster.py](source/isaaclab/isaaclab/sensors/ray_caster/multi_mesh_ray_caster.py)
- [source/isaaclab/isaaclab/sensors/ray_caster/multi_mesh_ray_caster_camera.py](source/isaaclab/isaaclab/sensors/ray_caster/multi_mesh_ray_caster_camera.py)
- [source/isaaclab/isaaclab/sensors/ray_caster/multi_mesh_ray_caster_camera_cfg.py](source/isaaclab/isaaclab/sensors/ray_caster/multi_mesh_ray_caster_camera_cfg.py)
- [source/isaaclab/isaaclab/sensors/ray_caster/multi_mesh_ray_caster_cfg.py](source/isaaclab/isaaclab/sensors/ray_caster/multi_mesh_ray_caster_cfg.py)
- [source/isaaclab/isaaclab/sensors/ray_caster/ray_caster.py](source/isaaclab/isaaclab/sensors/ray_caster/ray_caster.py)
- [source/isaaclab/isaaclab/sensors/ray_caster/ray_caster_camera.py](source/isaaclab/isaaclab/sensors/ray_caster/ray_caster_camera.py)
- [source/isaaclab/isaaclab/sensors/ray_caster/ray_caster_cfg.py](source/isaaclab/isaaclab/sensors/ray_caster/ray_caster_cfg.py)
- [source/isaaclab/isaaclab/sensors/sensor_base.py](source/isaaclab/isaaclab/sensors/sensor_base.py)
- [source/isaaclab/test/cli/test_test_file_collection.py](source/isaaclab/test/cli/test_test_file_collection.py)
- [source/isaaclab/test/renderers/test_simulation_render_context.py](source/isaaclab/test/renderers/test_simulation_render_context.py)
- [source/isaaclab/test/sensors/test_camera.py](source/isaaclab/test/sensors/test_camera.py)
- [source/isaaclab/test/sensors/test_multi_mesh_ray_caster_camera.py](source/isaaclab/test/sensors/test_multi_mesh_ray_caster_camera.py)
- [source/isaaclab/test/sensors/test_multi_tiled_camera.py](source/isaaclab/test/sensors/test_multi_tiled_camera.py)
- [source/isaaclab/test/sensors/test_ray_caster_camera.py](source/isaaclab/test/sensors/test_ray_caster_camera.py)
- [source/isaaclab/test/sensors/test_sensor_base.py](source/isaaclab/test/sensors/test_sensor_base.py)
- [source/isaaclab/test/sensors/test_sensor_update_schedule.py](source/isaaclab/test/sensors/test_sensor_update_schedule.py)
- [source/isaaclab/test/sensors/test_tiled_camera.py](source/isaaclab/test/sensors/test_tiled_camera.py)
- [source/isaaclab_newton/benchmark/sensors/benchmark_contact_sensor.py](source/isaaclab_newton/benchmark/sensors/benchmark_contact_sensor.py)
- [source/isaaclab_newton/isaaclab_newton/physics/mjwarp_tendon_control.py](source/isaaclab_newton/isaaclab_newton/physics/mjwarp_tendon_control.py)
- [source/isaaclab_newton/isaaclab_newton/sensors/__init__.py](source/isaaclab_newton/isaaclab_newton/sensors/__init__.py)
- [source/isaaclab_newton/isaaclab_newton/sensors/__init__.pyi](source/isaaclab_newton/isaaclab_newton/sensors/__init__.pyi)
- [source/isaaclab_newton/isaaclab_newton/sensors/contact_sensor/contact_sensor.py](source/isaaclab_newton/isaaclab_newton/sensors/contact_sensor/contact_sensor.py)
- [source/isaaclab_newton/isaaclab_newton/sensors/contact_sensor/contact_sensor_cfg.py](source/isaaclab_newton/isaaclab_newton/sensors/contact_sensor/contact_sensor_cfg.py)
- [source/isaaclab_newton/isaaclab_newton/sensors/contact_sensor/contact_sensor_data.py](source/isaaclab_newton/isaaclab_newton/sensors/contact_sensor/contact_sensor_data.py)
- [source/isaaclab_newton/isaaclab_newton/sensors/contact_sensor/contact_sensor_kernels.py](source/isaaclab_newton/isaaclab_newton/sensors/contact_sensor/contact_sensor_kernels.py)
- [source/isaaclab_newton/isaaclab_newton/sensors/frame_transformer/frame_transformer.py](source/isaaclab_newton/isaaclab_newton/sensors/frame_transformer/frame_transformer.py)
- [source/isaaclab_newton/isaaclab_newton/sensors/frame_transformer/frame_transformer_data.py](source/isaaclab_newton/isaaclab_newton/sensors/frame_transformer/frame_transformer_data.py)
- [source/isaaclab_newton/isaaclab_newton/sensors/frame_transformer/frame_transformer_kernels.py](source/isaaclab_newton/isaaclab_newton/sensors/frame_transformer/frame_transformer_kernels.py)
- [source/isaaclab_newton/isaaclab_newton/sensors/imu/imu.py](source/isaaclab_newton/isaaclab_newton/sensors/imu/imu.py)
- [source/isaaclab_newton/isaaclab_newton/sensors/imu/imu_data.py](source/isaaclab_newton/isaaclab_newton/sensors/imu/imu_data.py)
- [source/isaaclab_newton/isaaclab_newton/sensors/imu/kernels.py](source/isaaclab_newton/isaaclab_newton/sensors/imu/kernels.py)
- [source/isaaclab_newton/isaaclab_newton/sensors/pva/kernels.py](source/isaaclab_newton/isaaclab_newton/sensors/pva/kernels.py)
- [source/isaaclab_newton/isaaclab_newton/sensors/pva/pva.py](source/isaaclab_newton/isaaclab_newton/sensors/pva/pva.py)
- [source/isaaclab_newton/isaaclab_newton/sensors/pva/pva_data.py](source/isaaclab_newton/isaaclab_newton/sensors/pva/pva_data.py)
- [source/isaaclab_newton/isaaclab_newton/sensors/ray_caster/legacy_ray_caster.py](source/isaaclab_newton/isaaclab_newton/sensors/ray_caster/legacy_ray_caster.py)
- [source/isaaclab_newton/isaaclab_newton/sensors/ray_caster/newton_raycast_sensor.py](source/isaaclab_newton/isaaclab_newton/sensors/ray_caster/newton_raycast_sensor.py)
- [source/isaaclab_newton/test/sensors/test_contact_sensor.py](source/isaaclab_newton/test/sensors/test_contact_sensor.py)
- [source/isaaclab_newton/test/sensors/test_contact_sensor_history.py](source/isaaclab_newton/test/sensors/test_contact_sensor_history.py)
- [source/isaaclab_newton/test/sensors/test_frame_transformer.py](source/isaaclab_newton/test/sensors/test_frame_transformer.py)
- [source/isaaclab_newton/test/sensors/test_imu.py](source/isaaclab_newton/test/sensors/test_imu.py)
- [source/isaaclab_newton/test/sensors/test_joint_wrench_sensor.py](source/isaaclab_newton/test/sensors/test_joint_wrench_sensor.py)
- [source/isaaclab_newton/test/sensors/test_newton_raycast_sensor.py](source/isaaclab_newton/test/sensors/test_newton_raycast_sensor.py)
- [source/isaaclab_newton/test/sensors/test_pva.py](source/isaaclab_newton/test/sensors/test_pva.py)
- [source/isaaclab_newton/test/sensors/test_site_injection.py](source/isaaclab_newton/test/sensors/test_site_injection.py)
- [source/isaaclab_ov/benchmark/sensors/benchmark_contact_sensor.py](source/isaaclab_ov/benchmark/sensors/benchmark_contact_sensor.py)
- [source/isaaclab_ov/isaaclab_ov/sensors/contact_sensor/contact_sensor.py](source/isaaclab_ov/isaaclab_ov/sensors/contact_sensor/contact_sensor.py)
- [source/isaaclab_ov/isaaclab_ov/sensors/contact_sensor/contact_sensor_data.py](source/isaaclab_ov/isaaclab_ov/sensors/contact_sensor/contact_sensor_data.py)
- [source/isaaclab_ov/isaaclab_ov/sensors/contact_sensor/kernels.py](source/isaaclab_ov/isaaclab_ov/sensors/contact_sensor/kernels.py)
- [source/isaaclab_ov/isaaclab_ov/sensors/imu/imu.py](source/isaaclab_ov/isaaclab_ov/sensors/imu/imu.py)
- [source/isaaclab_ov/isaaclab_ov/sensors/imu/kernels.py](source/isaaclab_ov/isaaclab_ov/sensors/imu/kernels.py)
- [source/isaaclab_ov/isaaclab_ov/sensors/pva/kernels.py](source/isaaclab_ov/isaaclab_ov/sensors/pva/kernels.py)
- [source/isaaclab_ov/isaaclab_ov/sensors/pva/pva.py](source/isaaclab_ov/isaaclab_ov/sensors/pva/pva.py)
- [source/isaaclab_ov/test/sensors/test_contact_sensor.py](source/isaaclab_ov/test/sensors/test_contact_sensor.py)
- [source/isaaclab_ov/test/sensors/test_contact_sensor_kernels.py](source/isaaclab_ov/test/sensors/test_contact_sensor_kernels.py)
- [source/isaaclab_physx/benchmark/sensors/benchmark_contact_sensor.py](source/isaaclab_physx/benchmark/sensors/benchmark_contact_sensor.py)
- [source/isaaclab_physx/benchmark/sensors/benchmark_ray_caster.py](source/isaaclab_physx/benchmark/sensors/benchmark_ray_caster.py)
- [source/isaaclab_physx/isaaclab_physx/sensors/contact_sensor/contact_sensor.py](source/isaaclab_physx/isaaclab_physx/sensors/contact_sensor/contact_sensor.py)
- [source/isaaclab_physx/isaaclab_physx/sensors/contact_sensor/contact_sensor_data.py](source/isaaclab_physx/isaaclab_physx/sensors/contact_sensor/contact_sensor_data.py)
- [source/isaaclab_physx/isaaclab_physx/sensors/contact_sensor/kernels.py](source/isaaclab_physx/isaaclab_physx/sensors/contact_sensor/kernels.py)
- [source/isaaclab_physx/isaaclab_physx/sensors/imu/imu.py](source/isaaclab_physx/isaaclab_physx/sensors/imu/imu.py)
- [source/isaaclab_physx/isaaclab_physx/sensors/imu/kernels.py](source/isaaclab_physx/isaaclab_physx/sensors/imu/kernels.py)
- [source/isaaclab_physx/isaaclab_physx/sensors/pva/kernels.py](source/isaaclab_physx/isaaclab_physx/sensors/pva/kernels.py)
- [source/isaaclab_physx/isaaclab_physx/sensors/pva/pva.py](source/isaaclab_physx/isaaclab_physx/sensors/pva/pva.py)
- [source/isaaclab_physx/isaaclab_physx/sensors/ray_caster/ray_caster.py](source/isaaclab_physx/isaaclab_physx/sensors/ray_caster/ray_caster.py)
- [source/isaaclab_physx/test/sensors/test_contact_sensor.py](source/isaaclab_physx/test/sensors/test_contact_sensor.py)
- [source/isaaclab_physx/test/sensors/test_imu.py](source/isaaclab_physx/test/sensors/test_imu.py)
- [source/isaaclab_physx/test/sensors/test_imu_pva_recorded_launch.py](source/isaaclab_physx/test/sensors/test_imu_pva_recorded_launch.py)
- [source/isaaclab_physx/test/sensors/test_pva.py](source/isaaclab_physx/test/sensors/test_pva.py)
- [source/isaaclab_physx/test/sensors/test_ray_caster_graph.py](source/isaaclab_physx/test/sensors/test_ray_caster_graph.py)

</details>



This page documents Isaac Lab's sensor system, which provides abstractions for simulated sensors including vision (`Camera` / `TiledCamera`), contact force measurement (`ContactSensor`), distance queries (`RayCaster`), inertial measurement (`Imu`), frame transformation (`FrameTransformer`), Pose/Velocity/Acceleration (`PVA`), and joint wrench sensors. The sensor system is designed around a unified abstract base class `SensorBase` and supports multiple physics backends (PhysX, OVPhysX, Newton) through a factory pattern.

## Sensor System Architecture

Isaac Lab’s sensor API is built on a common base class `SensorBase` that manages sensor lifecycle, lazy updates, reset semantics, and debug visualization toggling. Specific sensors inherit this interface and implement backend-dependent methods for data acquisition.

```mermaid
graph TB
    SensorBase["SensorBase<br/>(Abstract Base Class)"]
    Camera["Camera<br/>(Single Instance)"]
    TiledCamera["TiledCamera<br/>(Batched Multi-Camera)"]
    ContactSensor["ContactSensor<br/>(Force/Contact Reporting)"]
    RayCaster["RayCaster<br/>(Mesh Raycasting)"]
    MultiMeshRayCaster["MultiMeshRayCaster<br/>(Dynamic/Multi-Mesh Raycasting)"]
    Imu["Imu<br/>(Inertial Measurement Unit)"]
    FrameTransformer["FrameTransformer<br/>(Relative Frame Pose)"]
    PVA["PVA Sensor<br/>(Pose, Velocity, Acceleration)"]
    JointWrenchSensor["JointWrenchSensor<br/>(Joint Wrench Measurement)"]

    SensorBase --> Camera
    SensorBase --> TiledCamera
    SensorBase --> ContactSensor
    SensorBase --> RayCaster
    SensorBase --> Imu
    SensorBase --> FrameTransformer
    SensorBase --> PVA
    SensorBase --> JointWrenchSensor
    RayCaster --> MultiMeshRayCaster
```

Sources: [source/isaaclab/isaaclab/sensors/sensor_base.py:40-187](), [source/isaaclab/isaaclab/sensors/ray_caster/multi_mesh_ray_caster.py:19]()

The `SensorBase` class enforces these key properties:

| Property              | Description                                                    | Config Attribute             |
|-----------------------|----------------------------------------------------------------|-----------------------------|
| `prim_path`           | USD stage path(s) where sensor(s) are spawned                  | `prim_path`                 |
| `update_period`       | Update interval in simulation steps (0 = every step)           | `update_period`             |
| `history_length`      | Number of past measurements to buffer                           | `history_length`            |
| `debug_vis`           | Toggle for debug visualization of sensor data                   | `debug_vis`                 |

The sensors implement **lazy evaluation**: data buffers are refreshed on-demand via the `.data` property or by calling `update()` with `force_recompute=True`. This avoids unnecessary buffer refreshes when the sensor data is unused.

Reset functionality resets timers and marks buffers outdated for the specified environments.

---

## Camera Sensors

Isaac Lab provides advanced simulated cameras leveraging Omniverse RTX rendering and Replicator extension integration, supporting realistic RGB-D and segmentation modalities.

### Camera and TiledCamera

- `Camera` wraps `UsdGeom.Camera`, enforcing ROS coordinate conventions and supporting various image types:
  - `rgb` / `rgba`: color and alpha color images
  - `depth` / `distance_to_image_plane`: distance along optical axis
  - `normals`: surface normal vectors
  - `semantic_segmentation` and fast instance segmentation
  - Simple shading modes (constant diffuse, MDL-based)

- `TiledCamera` is a deprecated alias that implemented optimized batched vectorized multi-camera rendering into tiled framebuffers. Its functionality is now unified into `Camera` directly.

```mermaid
graph TB
    CameraCfg["CameraCfg<br/>(Camera Configuration)"] 
    Camera["Camera<br/>(Single Camera Instance)"]
    TiledCamera["TiledCamera<br/>(Deprecated, inherits Camera)"]
    RenderBuffer["RenderBufferKind<br/>(Image Buffers)"]
    BaseRenderer["BaseRenderer<br/>(Rendering Abstraction)"]

    CameraCfg --> Camera
    CameraCfg --> TiledCamera
    Camera --> RenderBuffer
    Camera --> BaseRenderer
    TiledCamera --> Camera
```

Sources: [source/isaaclab/isaaclab/sensors/camera/camera.py:38-171](), [source/isaaclab/isaaclab/sensors/camera/tiled_camera.py:12-40](), [source/isaaclab/test/sensors/test_camera.py:94-187](), [source/isaaclab/test/sensors/test_tiled_camera.py:66-82]()

- Cameras can be configured with intrinsics and extrinsics, including pose offsets in ROS, OpenGL, or world conventions.
- Image data is provided as tensors with shape `(N, height, width, channels)`, where `N` is the batch size (number of environments × cameras).
- The camera supports runtime validated intrinsics with Warp kernels adapting the intrinsics matrix.

### Camera Data Flow

The camera sensor integrates tightly with the rendering system and replicator pipelines. Key processes:

- Camera pose and orientation updates from the USD stage are converted to multiple rotation conventions.
- Rendering requests issued through a base renderer abstraction, potentially batched for tiled rendering.
- Image buffers for different data types (e.g., RGB, depth) are retrieved asynchronously and cached.
- Data accessed on-demand in `.data` property.

---

## Contact Sensors

The `ContactSensor` captures contact forces on rigid bodies via backend-specific contact reporting systems.

### Backend Dispatching

`ContactSensor` is a factory class that selects the correct implementation for the runtime physics backend (`physx`, `newton`, `ovphysx`) transparently.

```mermaid
graph TB
    ContactSensor["ContactSensor (Factory)"]
    PhysXContactSensor["PhysX ContactSensor"]
    NewtonContactSensor["Newton ContactSensor"]

    ContactSensor --> PhysXContactSensor
    ContactSensor --> NewtonContactSensor
```

Sources: [source/isaaclab/isaaclab/sensors/contact_sensor/contact_sensor.py:20-31](), [source/isaaclab_physx/isaaclab_physx/sensors/contact_sensor/contact_sensor.py:40-163](), [source/isaaclab_newton/isaaclab_newton/sensors/contact_sensor/contact_sensor.py:42-182]()

### PhysX ContactSensor

- Uses the PhysX ContactReporter API.
- Activated by spawning assets configured with `activate_contact_sensors=True`.
- Supports filtering contact forces by matching prim path regex expressions.
- Reports normal and friction contact forces in world coordinates.
- Tracks timing metrics like air time and contact time.
- Wraps PhysX API buffers via Warp `ProxyArray` for efficient GPU operations.
- Provides debug visualization via contact force markers.

### Newton ContactSensor

- Wraps `newton.sensors.SensorContact`.
- Implements kernels for resetting, updating, and copying Newton internal contact data to Warp buffers.
- Supports filtered contact reporting with averages per filter object.
- Provides analogous fields and debug visualization.

### Common ContactSensor API Behavior

- Properties exposed: `num_sensors`, `sensor_names`, `data` (contact force matrices).
- Supports resetting sensor internals for specific environments or via masks.
- Maintains internal Warp arrays for accumulated forces, contact points, etc.

Sources: [source/isaaclab/isaaclab/sensors/contact_sensor/contact_sensor.py:20-31](), [source/isaaclab_physx/isaaclab_physx/sensors/contact_sensor/contact_sensor.py:40-163](), [source/isaaclab_newton/isaaclab_newton/sensors/contact_sensor/contact_sensor.py:42-182](), [source/isaaclab_newton/isaaclab_newton/sensors/contact_sensor/contact_sensor_kernels.py:27-50](), [source/isaaclab_newton/test/sensors/test_contact_sensor.py:5-182]()

---

## Ray-Based Sensors

### RayCaster

The `RayCaster` sensor performs batch raycasts against static meshes for sensing distance and collision.

- Converts USD meshes to Warp triangle meshes once during initialization.
- Optimized for static geometry.
- Implemented as a factory with backend-specific classes.

### MultiMeshRayCaster

- Extends `RayCaster` for dynamic scenes with multiple mesh components.
- Supports primitive shapes like spheres and cubes.
- Maintains backend-specific caches and accelerated queries.

Sources: [source/isaaclab/isaaclab/sensors/ray_caster/ray_caster.py:12-15](), [source/isaaclab/isaaclab/sensors/ray_caster/multi_mesh_ray_caster.py:19]()

---

## Inertial and Frame Sensors

### IMU (Inertial Measurement Unit)

The IMU sensor provides simulated inertial data:

- Measures linear acceleration and angular velocity in the body frame.
- Velocity derivatives are computed numerically via backward finite difference.
- If the IMU prim is not a rigid body, the sensor automatically attaches to the nearest rigid-body ancestor and calculates the fixed transform.
- Supports backend dispatch (PhysX, Newton).

### FrameTransformer

The FrameTransformer sensor tracks relative pose transformations:

- Computes the transform from a "source frame" to multiple "target frames."
- Reports position, orientation, linear and angular velocity, and acceleration of the target frames relative to the source.
- Uses Warp kernels for efficient batched updates.
- Useful for tracking end-effector poses and relative motions in articulated systems.

### PVA Sensor

- Abstracted pose, velocity, and acceleration sensor.
- Usually implemented atop FrameTransformer or IMU data.
- Provides a structured buffer for pose and differential quantities.

Sources: [source/isaaclab/isaaclab/sensors/imu/imu.py:20-28](), [source/isaaclab/isaaclab/sensors/frame_transformer/frame_transformer.py:30]()

---

## Joint Wrench Sensors

- Measure wrench (force and torque) applied at articulation joints.
- Backend-specific implementations track joint forces/torques reported by solver APIs.
- Used for sensing external forces and torques on robot joints during simulation.
- Data is accessed via dedicated `JointWrenchSensorData` structures.

---

## Sensor Data Flow and Integration

Isaac Lab’s sensors connect simulation data streams (physics states, render outputs) to user-accessible data buffers and observation systems inside reinforcement learning pipelines or control systems.

```mermaid
graph LR
    subgraph "Physics/Rendering Engines"
        PhysX["PhysX / Fabric"]
        RTX["RTX / Replicator"]
        Newton["Newton"]
    end

    subgraph "Sensor Components"
        ContactS["ContactSensor"]
        ImuS["Imu"]
        CameraS["Camera / TiledCamera"]
        RayS["RayCaster / MultiMeshRayCaster"]
        FrameT["FrameTransformer"]
        JointW["JointWrenchSensor"]
        PVA["PVA Sensor"]
    end

    subgraph "Sensor Data Buffers"
        ContactD["ContactSensorData"]
        ImuD["ImuData"]
        CameraD["CameraData"]
        RayD["RayCasterData"]
        FrameD["FrameTransformerData"]
        JointWD["JointWrenchSensorData"]
        PVAD["PVAData"]
    end

    PhysX --> ContactS
    PhysX --> ImuS
    PhysX --> JointW
    Newton --> ContactS
    Newton --> ImuS
    Newton --> JointW
    RTX --> CameraS
    RTX --> RayS

    ContactS --> ContactD
    ImuS --> ImuD
    CameraS --> CameraD
    RayS --> RayD
    FrameT --> FrameD
    JointW --> JointWD
    PVA --> PVAD

    ContactD --> ObsMgr["ObservationManager"]
    ImuD --> ObsMgr
    CameraD --> ObsMgr
    RayD --> ObsMgr
    FrameD --> ObsMgr
    JointWD --> ObsMgr
    PVAD --> ObsMgr
```

Sources: [source/isaaclab/isaaclab/sensors/sensor_base.py:90-136](), [source/isaaclab/isaaclab/sensors/camera/camera.py:144-171](), [source/isaaclab/isaaclab/sensors/imu/imu.py:20-28](), [source/isaaclab/isaaclab/sensors/contact_sensor/contact_sensor.py:31]()

- Sensors pull data from the physics or renderer backends, update internal buffers lazily or periodically based on `update_period`.
- The data buffers use GPU tensors (Torch, Warp) optimized for batch processing.
- Buffers are then consumed by environment observation managers for RL or control.

---

## Coordinate Transforms and Fabric Integration

Isaac Lab extensively uses batched transform views backed by USD primitives:

- `XformPrimView` abstracts synchronized transform queries for many primitives.
- Supports special Fabric-curated matrix attributes for GPU-accelerated transform updates.
- Sensors like `FrameTransformer` and cameras depend on these views for accurate pose reporting.
- Fabric support improves latency and throughput of transform updates compared to USD stage traversal.

```mermaid
graph LR
    UsdStage["USD Stage"]
    XformPrimView["XformPrimView<br/>(Batched Transform Queries)"]
    Fabric["Fabric (GPU-accelerated worldMatrix)"]
    SensorsSubgraph["Sensors (Camera, FrameTransformer, etc.)"]

    UsdStage --> XformPrimView
    Fabric --> XformPrimView
    XformPrimView --> SensorsSubgraph
```

Sources: [source/isaaclab/isaaclab/sim/views/xform_prim_view.py:10]()

- Primitives must have standardized transform ops (`translate`, `orient`, `scale`) for Fabric indexing.
- Sensor data updates call Warp kernels that use Fabric GPU matrices if enabled.

---

# Page: Spawners, Schemas and Asset Converters

# Spawners, Schemas and Asset Converters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/lab/isaaclab.sim.utils.rst](docs/source/api/lab/isaaclab.sim.utils.rst)
- [docs/source/how-to/import_new_asset.rst](docs/source/how-to/import_new_asset.rst)
- [docs/source/overview/core-concepts/physical-backends/newton/migrating-assets-from-physx-to-newton.rst](docs/source/overview/core-concepts/physical-backends/newton/migrating-assets-from-physx-to-newton.rst)
- [scripts/tools/convert_mjcf.py](scripts/tools/convert_mjcf.py)
- [scripts/tools/convert_urdf.py](scripts/tools/convert_urdf.py)
- [skills/user/prepare-assets-for-newton/SKILL.md](skills/user/prepare-assets-for-newton/SKILL.md)
- [skills/user/prepare-assets-for-newton/evaluations.md](skills/user/prepare-assets-for-newton/evaluations.md)
- [skills/user/prepare-assets-for-newton/examples.md](skills/user/prepare-assets-for-newton/examples.md)
- [skills/user/prepare-assets-for-newton/reference.md](skills/user/prepare-assets-for-newton/reference.md)
- [source/isaaclab/isaaclab/markers/visualization_markers.py](source/isaaclab/isaaclab/markers/visualization_markers.py)
- [source/isaaclab/isaaclab/sim/__init__.py](source/isaaclab/isaaclab/sim/__init__.py)
- [source/isaaclab/isaaclab/sim/__init__.pyi](source/isaaclab/isaaclab/sim/__init__.pyi)
- [source/isaaclab/isaaclab/sim/converters/asset_converter_base.py](source/isaaclab/isaaclab/sim/converters/asset_converter_base.py)
- [source/isaaclab/isaaclab/sim/converters/asset_converter_base_cfg.py](source/isaaclab/isaaclab/sim/converters/asset_converter_base_cfg.py)
- [source/isaaclab/isaaclab/sim/converters/mesh_converter.py](source/isaaclab/isaaclab/sim/converters/mesh_converter.py)
- [source/isaaclab/isaaclab/sim/converters/mjcf_converter.py](source/isaaclab/isaaclab/sim/converters/mjcf_converter.py)
- [source/isaaclab/isaaclab/sim/converters/mjcf_converter_cfg.py](source/isaaclab/isaaclab/sim/converters/mjcf_converter_cfg.py)
- [source/isaaclab/isaaclab/sim/converters/urdf_converter.py](source/isaaclab/isaaclab/sim/converters/urdf_converter.py)
- [source/isaaclab/isaaclab/sim/converters/urdf_converter_cfg.py](source/isaaclab/isaaclab/sim/converters/urdf_converter_cfg.py)
- [source/isaaclab/isaaclab/sim/schemas/__init__.py](source/isaaclab/isaaclab/sim/schemas/__init__.py)
- [source/isaaclab/isaaclab/sim/schemas/__init__.pyi](source/isaaclab/isaaclab/sim/schemas/__init__.pyi)
- [source/isaaclab/isaaclab/sim/schemas/schemas.py](source/isaaclab/isaaclab/sim/schemas/schemas.py)
- [source/isaaclab/isaaclab/sim/schemas/schemas_cfg.py](source/isaaclab/isaaclab/sim/schemas/schemas_cfg.py)
- [source/isaaclab/isaaclab/sim/spawners/from_files/__init__.py](source/isaaclab/isaaclab/sim/spawners/from_files/__init__.py)
- [source/isaaclab/isaaclab/sim/spawners/from_files/__init__.pyi](source/isaaclab/isaaclab/sim/spawners/from_files/__init__.pyi)
- [source/isaaclab/isaaclab/sim/spawners/from_files/from_files.py](source/isaaclab/isaaclab/sim/spawners/from_files/from_files.py)
- [source/isaaclab/isaaclab/sim/spawners/from_files/from_files_cfg.py](source/isaaclab/isaaclab/sim/spawners/from_files/from_files_cfg.py)
- [source/isaaclab/isaaclab/sim/spawners/lights/lights.py](source/isaaclab/isaaclab/sim/spawners/lights/lights.py)
- [source/isaaclab/isaaclab/sim/spawners/materials/visual_materials.py](source/isaaclab/isaaclab/sim/spawners/materials/visual_materials.py)
- [source/isaaclab/isaaclab/sim/spawners/materials/visual_materials_cfg.py](source/isaaclab/isaaclab/sim/spawners/materials/visual_materials_cfg.py)
- [source/isaaclab/isaaclab/sim/spawners/meshes/meshes.py](source/isaaclab/isaaclab/sim/spawners/meshes/meshes.py)
- [source/isaaclab/isaaclab/sim/spawners/sensors/sensors.py](source/isaaclab/isaaclab/sim/spawners/sensors/sensors.py)
- [source/isaaclab/isaaclab/sim/spawners/shapes/shapes.py](source/isaaclab/isaaclab/sim/spawners/shapes/shapes.py)
- [source/isaaclab/isaaclab/sim/spawners/spawner_cfg.py](source/isaaclab/isaaclab/sim/spawners/spawner_cfg.py)
- [source/isaaclab/isaaclab/sim/spawners/wrappers/wrappers.py](source/isaaclab/isaaclab/sim/spawners/wrappers/wrappers.py)
- [source/isaaclab/isaaclab/sim/utils/__init__.py](source/isaaclab/isaaclab/sim/utils/__init__.py)
- [source/isaaclab/test/sim/test_joint_drive_fragments.py](source/isaaclab/test/sim/test_joint_drive_fragments.py)
- [source/isaaclab/test/sim/test_mesh_converter.py](source/isaaclab/test/sim/test_mesh_converter.py)
- [source/isaaclab/test/sim/test_mjcf_converter.py](source/isaaclab/test/sim/test_mjcf_converter.py)
- [source/isaaclab/test/sim/test_schema_fragments.py](source/isaaclab/test/sim/test_schema_fragments.py)
- [source/isaaclab/test/sim/test_schemas.py](source/isaaclab/test/sim/test_schemas.py)
- [source/isaaclab/test/sim/test_schemas_shim.py](source/isaaclab/test/sim/test_schemas_shim.py)
- [source/isaaclab/test/sim/test_spawn_from_files.py](source/isaaclab/test/sim/test_spawn_from_files.py)
- [source/isaaclab/test/sim/test_urdf_converter.py](source/isaaclab/test/sim/test_urdf_converter.py)
- [source/isaaclab/test/sim/test_utils_queries.py](source/isaaclab/test/sim/test_utils_queries.py)
- [source/isaaclab/test/sim/test_visual_materials_kitless.py](source/isaaclab/test/sim/test_visual_materials_kitless.py)
- [source/isaaclab_newton/isaaclab_newton/sim/schemas/__init__.pyi](source/isaaclab_newton/isaaclab_newton/sim/schemas/__init__.pyi)
- [source/isaaclab_newton/isaaclab_newton/sim/schemas/schemas.py](source/isaaclab_newton/isaaclab_newton/sim/schemas/schemas.py)
- [source/isaaclab_newton/isaaclab_newton/sim/schemas/schemas_cfg.py](source/isaaclab_newton/isaaclab_newton/sim/schemas/schemas_cfg.py)
- [source/isaaclab_physx/isaaclab_physx/sim/schemas/__init__.pyi](source/isaaclab_physx/isaaclab_physx/sim/schemas/__init__.pyi)
- [source/isaaclab_physx/isaaclab_physx/sim/schemas/schemas_cfg.py](source/isaaclab_physx/isaaclab_physx/sim/schemas/schemas_cfg.py)
- [source/isaaclab_physx/isaaclab_physx/sim/spawners/materials/physics_materials_cfg.py](source/isaaclab_physx/isaaclab_physx/sim/spawners/materials/physics_materials_cfg.py)
- [source/isaaclab_visualizers/isaaclab_visualizers/kit/kit_visualization_markers.py](source/isaaclab_visualizers/isaaclab_visualizers/kit/kit_visualization_markers.py)

</details>



This page presents a comprehensive overview of the `sim.spawners` system in Isaac Lab, its compositional schema fragments for USD physics integration, and the asset conversion pipeline that supports importing non-USD formats such as URDF, MJCF, and general meshes. It discusses key implementation details, configuration flows, and compositional design patterns.

---

## Purpose and Scope

- **Spawners** centralize asset instantiation logic in simulation, spanning from loading from USD or asset files, procedural primitives, meshes, and materials, to sensor setups.
- **Schemas** provide reusable, composable "fragments" representing applied USD and physics schemas. They enable fine-grained and backend-neutral configuration of articulation roots, rigid bodies, collisions, tendons, and joint drives.
- **Asset Converters** facilitate importing external formats (URDF, MJCF, meshes) by converting them into USD dynamically when spawning assets, supporting multi-backend simulation setups with shared and backend-specific payloads.

Sources:
- `source/isaaclab/isaaclab/sim/spawners/from_files/from_files.py:1-94` [source/isaaclab/isaaclab/sim/spawners/from_files/from_files.py:1-94]()
- `source/isaaclab/isaaclab/sim/schemas/schemas_cfg.py:125-161` [source/isaaclab/isaaclab/sim/schemas/schemas_cfg.py:125-161]()

---

## spawners.from_files: File-Based Spawning System

The `sim.spawners.from_files` module implements spawning from asset files: USD, URDF, MJCF, and meshes. It comprises:

- **Cfg Classes**: `UsdFileCfg`, `UrdfFileCfg`, `MjcfFileCfg`, etc., defining configuration for the source file path, optional scale overrides, articulation/rigid/joint schema fragments, and physics/material parameters.
- **Spawner Functions**: Functions such as `spawn_from_usd`, `spawn_from_urdf`, and `spawn_from_mjcf` are registered in the config's `func` attribute; these spawn assets by converting when needed, then applying schema fragments.

Key behavior:
- If the source is non-USD (URDF/MJCF), a converter is invoked at spawn time to generate a USD asset lazily.
- After USD loading, the prim is created (via `sim.utils.create_prim`) at the specified path.
- Schemas (`sim.schemas`) are applied to the prim and its subprims based on the schema fragments configured.
- Physics materials and visual materials from the config are bound to the prims.
- The `@clone` decorator on spawners supports prim path regex expansions and multi-instance spawning.

### Data Flow in `spawn_from_usd`

```mermaid
flowchart TD
    A["UsdFileCfg Configuration"]
    B["spawn_from_usd(prim_path, cfg)"]
    C["spawn_from_usd_file(prim_path, usd_path, cfg, translation, orientation)"]
    D["get_current_stage()"]
    E["create_prim at prim_path"]
    F["select_usd_variants for physics/material choice"]
    G["Apply schemas: articulation_props, rigid_props, etc."]
    H["Bind visual and physics materials"]
    I["Output: USD Prim spawned & configured"]

    A --> B --> C --> D --> E --> F --> G --> H --> I
```

Sources:
- `source/isaaclab/isaaclab/sim/spawners/from_files/from_files.py:55-166` [source/isaaclab/isaaclab/sim/spawners/from_files/from_files.py:55-166]()
- `source/isaaclab/isaaclab/sim/spawners/from_files/from_files_cfg.py:30-118` [source/isaaclab/isaaclab/sim/spawners/from_files/from_files_cfg.py:30-118]()

---

## Composable Schema Fragments for USD Physics and Newton

The simulation uses *schema fragments* as encapsulated configuration bits representing portions of USD applied schemas for physics and articulation:

- Each schema fragment is a dataclass subclass of `SchemaFragment`, identified by `_usd_namespace` and `_usd_applied_schema` class variables.
- Fragments cover shared USD Physics schema (`UsdPhysicsRigidBodyCfg`), PhysX-specific configs (`PhysxRigidBodyCfg`), Newton-specific properties (`NewtonRigidBodyPropertiesCfg`), MuJoCo/Featherstone solver fields, and more.
- Schema fragments are composed inside spawner config slots like `articulation_props`, `rigid_props`, `collision_props`, `joint_drive_props`.
- Applied via the generic function `apply_namespaced_schemas` which writes fields under their namespaces and applies corresponding USD applied schemas automatically.

### Example Schema Fragment Class Hierarchy and Usage

```mermaid
classDiagram
    class SchemaFragment {
      <<configclass>>
      +func: Callable
      +_usd_namespace: str
      +_usd_applied_schema: str
    }
    class RigidBodyFragment {
      <<SchemaFragment>>
    }
    class UsdPhysicsRigidBodyCfg {
      <<RigidBodyFragment>>
      +rigid_body_enabled: bool
      +kinematic_enabled: bool
      +disable_gravity: bool
    }
    class PhysxRigidBodyPropertiesCfg {
      <<RigidBodyFragment>>
      +physx_specific_fields
    }
    class NewtonRigidBodyPropertiesCfg {
      <<RigidBodyFragment>>
      +newton_specific_fields
    }

    RigidBodyFragment <|-- UsdPhysicsRigidBodyCfg
    RigidBodyFragment <|-- PhysxRigidBodyPropertiesCfg
    RigidBodyFragment <|-- NewtonRigidBodyPropertiesCfg
```

Sources:
- `source/isaaclab/isaaclab/sim/schemas/schemas.py:126-175` [source/isaaclab/isaaclab/sim/schemas/schemas.py:126-175]()
- `source/isaaclab/isaaclab/sim/schemas/schemas_cfg.py:125-170` [source/isaaclab/isaaclab/sim/schemas/schemas_cfg.py:125-170]()
- `source/isaaclab_newton/isaaclab_newton/sim/schemas/schemas_cfg.py:32-58` [source/isaaclab_newton/isaaclab_newton/sim/schemas/schemas_cfg.py:32-58]()

---

## Asset Converters and Their Integration with Spawners

Isaac Lab leverages asset converter classes derived from `AssetConverterBase` to convert external asset formats to USD at spawn time:

### URDF Converter

- `UrdfConverter` uses Isaac Sim's native URDF importer extension (`isaacsim.asset.importer.urdf`) if available, falling back to standalone importers.
- Converts URDF to instanceable USD hierarchies with physics collision and articulation properties.
- Supports fixed joint merging, applying joint drive properties inline.
- Conversion is lazy: only triggered if no valid USD cache exists or configuration forces regeneration.

### MJCF Converter

- `MjcfConverter` wraps the corresponding MJCF importer to convert MuJoCo XML models to USD.
- Similar lazy conversion design.

### Mesh Converter

- Supports OBJ, FBX, STL input formats.
- Produces an instanceable USD asset with a root Xform and a `/geometry` subprim referencing the mesh.
- Adheres to Z-up convention for STL by default.
- Creates collision properties and mesh collision schemas as configured.

### Asset Conversion Workflow

```mermaid
flowchart TD
    AssetFile["URDF / MJCF / Mesh File"]
    Converter["AssetConverterBase subclass"]
    GeneratedUSD["Instanceable USD Asset"]
    Spawner["sim.spawners.from_files spawn function"]
    Stage["USD Stage"]

    AssetFile --> Converter --> GeneratedUSD
    GeneratedUSD --> Spawner --> Stage
```

Sources:
- `source/isaaclab/isaaclab/sim/converters/urdf_converter.py:20-120` [source/isaaclab/isaaclab/sim/converters/urdf_converter.py:20-120]()
- `docs/source/how-to/import_new_asset.rst:29-50` [docs/source/how-to/import_new_asset.rst:29-50]()

---

## Import-New-Asset Workflow and Multi-Backend Support

Isaac Lab utilizes USD's variant sets and layered payloads to support multi-backend physics:

- Converted assets expose physics variants such as `physics`, `physx`, `none`, and `mujoco`.
- The spawner configuration can select variants at spawn time, enabling backend-specific attributes alongside common shared USD properties.
- Backend-specific schema fragments (from PhysX, Newton) are applied per variant.
- This design allows validating an asset across different physics engines without replicating base geometry.

The import converters (`UrdfConverter`, `MjcfConverter`) follow Isaac Sim practices producing layered USD assets with physics variant sets.

Sources:
- `docs/source/how-to/import_new_asset.rst:51-86` [docs/source/how-to/import_new_asset.rst:51-86]()

---

## Summary Diagram: Spawner Configs, Schemas, and Asset Conversion

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["Robot Description File (URDF/MJCF)"]
        B["Mesh Files (OBJ/STL/FBX)"]
        C["USD Asset Files"]
        D["Spawner Configurations"]
        E["Schema Fragments"]
        F["USD Stage"]
    end

    subgraph CodeEntitySpace
        A1["UrdfFileCfg, MjcfFileCfg"]
        B1["MeshFileCfg"]
        C1["UsdFileCfg"]
        D1["spawn_from_urdf, spawn_from_mjcf, spawn_from_mesh, spawn_from_usd"]
        E1["SchemaFragment subclasses (Usd*Cfg, Physx*Cfg, Newton*Cfg)"]
        F1["Pxr USD Stage"]
        G1["UrdfConverter, MjcfConverter, MeshConverter"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1
    F --- F1
    A1 --> G1
    B1 --> G1
    G1 --> C1
    C1 --> D1
    D1 --> E1
    D1 --> F1
```

Sources:
- `source/isaaclab/isaaclab/sim/spawners/from_files/from_files.py:56-166` [source/isaaclab/isaaclab/sim/spawners/from_files/from_files.py:56-166]()
- `source/isaaclab/isaaclab/sim/schemas/schemas_cfg.py:125-161` [source/isaaclab/isaaclab/sim/schemas/schemas_cfg.py:125-161]()
- `source/isaaclab/isaaclab/sim/converters/urdf_converter.py:20-68` [source/isaaclab/isaaclab/sim/converters/urdf_converter.py:20-68]()

---

## Key Classes and Functions Overview

| Name                          | Role                                                                  | Location                                                 |
|-------------------------------|-----------------------------------------------------------------------|----------------------------------------------------------|
| `spawn_from_usd`               | Spawn an asset from a USD file applying schema overrides              | `sim.spawners.from_files.from_files.py:56-94` [source/isaaclab/isaaclab/sim/spawners/from_files/from_files.py:56-94]() |
| `spawn_from_urdf`              | Convert URDF using `UrdfConverter` and spawn resulting USD            | `sim.spawners.from_files.from_files.py:96-137` [source/isaaclab/isaaclab/sim/spawners/from_files/from_files.py:96-137]() |
| `spawn_from_mjcf`              | Convert MJCF using `MjcfConverter` and spawn resulting USD            | `sim.spawners.from_files.from_files.py:139-166` [source/isaaclab/isaaclab/sim/spawners/from_files/from_files.py:139-166]() |
| `UrdfConverter`                | Convert URDF to USD; lazy conversion, calls Isaac Sim importer        | `sim.converters.urdf_converter.py:20-121` [source/isaaclab/isaaclab/sim/converters/urdf_converter.py:20-121]() |
| `MjcfConverter`                | Convert MJCF to USD; similar to URDF converter                        | `sim.converters.mjcf_converter.py` () |
| `MeshConverter`                | Converts mesh files (OBJ/STL/FBX) to USD; builds instanceable prim setup | `sim.converters.mesh_converter.py` () |
| `SchemaFragment`               | Base class for composable config fragments mapping to USD schema namespaces | `sim.schemas.schemas_cfg.py:125-161` [source/isaaclab/isaaclab/sim/schemas/schemas_cfg.py:125-161]() |
| `apply_namespaced_schemas`    | Applies schema fragments via USD attribute setting based on namespace | `sim.schemas.schemas.py:141-178` [source/isaaclab/isaaclab/sim/schemas/schemas.py:141-178]() |

Sources:
- `source/isaaclab/isaaclab/sim/spawners/from_files/from_files.py:56-166` [source/isaaclab/isaaclab/sim/spawners/from_files/from_files.py:56-166]()
- `source/isaaclab/isaaclab/sim/converters/urdf_converter.py:20-121` [source/isaaclab/isaaclab/sim/converters/urdf_converter.py:20-121]()
- `source/isaaclab/isaaclab/sim/schemas/schemas.py:141-178` [source/isaaclab/isaaclab/sim/schemas/schemas.py:141-178]()
- `source/isaaclab/isaaclab/sim/schemas/schemas_cfg.py:125-161` [source/isaaclab/isaaclab/sim/schemas/schemas_cfg.py:125-161]()

---

## Additional Notes

- The `@clone` decorator applied on spawn functions enables regex-style spawning to multiple prim paths.
- Spawned assets can carry nested overrides such as articulation root properties, joint drive fragments, tendon configs, and material bindings.
- The multi-backend design leverages USD variants to cleanly separate physics backend-specific data while sharing a base asset.
- The modularity of schemas permits backend extensions (PhysX, Newton) to coexist in a unified spawn config and to author the stage selectively.

Sources:
- `source/isaaclab/isaaclab/sim/spawners/from_files/from_files.py:55-94` [source/isaaclab/isaaclab/sim/spawners/from_files/from_files.py:55-94]()
- `source/isaaclab/isaaclab/sim/schemas/schemas.py:141-178` [source/isaaclab/isaaclab/sim/schemas/schemas.py:141-178]()

---

## Sources

- `source/isaaclab/isaaclab/sim/spawners/from_files/from_files.py:1-166` [source/isaaclab/isaaclab/sim/spawners/from_files/from_files.py:1-166]()  
- `source/isaaclab/isaaclab/sim/spawners/from_files/from_files_cfg.py:1-118` [source/isaaclab/isaaclab/sim/spawners/from_files/from_files_cfg.py:1-118]()  
- `source/isaaclab/isaaclab/sim/converters/urdf_converter.py:1-121` [source/isaaclab/isaaclab/sim/converters/urdf_converter.py:1-121]()  
- `source/isaaclab/isaaclab/sim/schemas/schemas.py:1-178` [source/isaaclab/isaaclab/sim/schemas/schemas.py:1-178]()  
- `source/isaaclab/isaaclab/sim/schemas/schemas_cfg.py:125-170` [source/isaaclab/isaaclab/sim/schemas/schemas_cfg.py:125-170]()  
- `source/isaaclab_newton/isaaclab_newton/sim/schemas/schemas_cfg.py:32-58` [source/isaaclab_newton/isaaclab_newton/sim/schemas/schemas_cfg.py:32-58]()  
- `docs/source/how-to/import_new_asset.rst:1-86` [docs/source/how-to/import_new_asset.rst:1-86]()

---

# Page: Physics Backends

# Physics Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/concepts/backend-architecture-dark.svg](docs/source/_static/concepts/backend-architecture-dark.svg)
- [docs/source/_static/concepts/backend-architecture-light.svg](docs/source/_static/concepts/backend-architecture-light.svg)
- [docs/source/concepts/backends_and_presets.rst](docs/source/concepts/backends_and_presets.rst)
- [docs/source/overview/core-concepts/multi_backend_architecture.rst](docs/source/overview/core-concepts/multi_backend_architecture.rst)
- [skills/user/migrate-2x-to-3x/supplemental-checks.md](skills/user/migrate-2x-to-3x/supplemental-checks.md)
- [skills/user/migrate-from-isaac-gym/SKILL.md](skills/user/migrate-from-isaac-gym/SKILL.md)
- [skills/user/select-backends/SKILL.md](skills/user/select-backends/SKILL.md)

</details>



This page provides an overview of the pluggable physics backends supported in Isaac Lab, how backend selections are resolved via configuration presets, and how backend-agnostic scene APIs map to underlying simulation engines. For detailed technical information, configuration references, and solver-specific guides, refer to the child pages linked below.

## Selecting a Physics Backend

Isaac Lab uses a decoupled, pluggable architecture where environment definitions, assets, and sensors interact through unified base classes while simulation execution is delegated to a selected backend engine [docs/source/concepts/backends_and_presets.rst:12-42](). Users select physics backends at configuration or runtime via command-line arguments like `physics=newton_mjwarp` or `physics=isaacsim_physx` [docs/source/concepts/backends_and_presets.rst:20-24]().

The following diagram maps natural language backend names to concrete code entities responsible for instantiation and lifecycle management:

```mermaid
graph TD
    sub5["Code Entity Space"]
    sub6["Natural Language Space"]
    
    NL1["Isaac Sim PhysX Preset"] --> CE1["isaaclab_physx.sim.schemas.PhysxCfg"]
    NL2["Newton MJWarp Preset"] --> CE2["isaaclab_newton.sim.schemas.NewtonCfg"]
    NL3["OVPhysX Preset"] --> CE3["isaaclab_ov.sim.schemas.OvPhysxCfg"]
    
    CE1 --> CE4["SimulationContext.get_or_create_backend('PhysxManager')"]
    CE2 --> CE5["SimulationContext.get_or_create_backend('NewtonManager')"]
    CE3 --> CE6["SimulationContext.get_or_create_backend('OVPhysxManager')"]
    
    CE4 --> CE7["isaaclab_physx.backend.PhysxManager"]
    CE5 --> CE8["isaaclab_newton.backend.NewtonManager"]
    CE6 --> CE9["isaaclab_ov.backend.OVPhysxManager"]
```
*Figure 1: Mapping physics presets to backend manager code entities.*

Sources: [docs/source/concepts/backends_and_presets.rst:20-42](), [skills/user/select-backends/SKILL.md:10-34]()

## PhysX and OVPhysX Backends

The PhysX backend integrates NVIDIA PhysX via Isaac Sim, providing robust rigid-body dynamics, GPU-accelerated collision detection, and tight synchronization with Omniverse Fabric [docs/source/overview/core-concepts/physical-backends/physx/supported-features.rst](). The `isaaclab_ov` extension provides an alternative `OVPhysX` manager for fully kit-less or specialized headless workflows.

For details on `PhysxManager` and `OVPhysXManager` lifecycles, Fabric synchronization, configuration parameters, and direct API access, see [PhysX and OVPhysX Backends](#4.1).

The following diagram illustrates how abstract asset factories resolve to backend-specific implementations:

```mermaid
graph TD
    sub7["Code Entity Space"]
    sub8["Natural Language Space"]
    
    NL4["User Articulation Config"] --> CE10["isaaclab.assets.Articulation"]
    CE10 --> CE11["FactoryBase.__new__()"]
    CE11 -- "physics='physx'" --> CE12["isaaclab_physx.assets.articulation.PhysxArticulation"]
    CE11 -- "physics='newton'" --> CE13["isaaclab_newton.assets.articulation.NewtonArticulation"]
    CE11 -- "physics='ovphysx'" --> CE14["isaaclab_ov.assets.articulation.OVPhysxArticulation"]
    
    CE12 --> CE15["PhysxSceneDataBackend"]
    CE13 --> CE16["NewtonSceneDataBackend"]
    CE14 --> CE17["OVPhysxSceneDataBackend"]
```
*Figure 2: Asset factory resolution across physical backends.*

Sources: [docs/source/_static/concepts/backend-architecture-dark.svg:1-83](), [skills/user/select-backends/SKILL.md:10-34]()

## Newton Physics Backend

The Newton physics backend (`isaaclab_newton`) offers a modular suite of high-performance solvers including MJWarp (MuJoCo Warp), XPBD, VBD, Featherstone, Kamino, and MPM [docs/source/concepts/physics-backends/newton.rst](). It supports CUDA graph capture, rigid and articulated joint formulations, and strict determinism.

For a comprehensive breakdown of `NewtonManager`, solver configurations, collision pipelines, and asset preparation requirements for Newton, see [Newton Physics Backend](#4.2).

Sources: [docs/source/concepts/physics-backends/newton.rst](), [skills/user/select-backends/SKILL.md:10-34]()

## Deformables, MPM and Coupled Solvers

Isaac Lab supports soft bodies, cloth, cables, and implicit Material Point Method (MPM) simulations across supported backends. Additionally, the `isaaclab_contrib` extension implements multi-solver coupling systems (such as proxy and ADMM couplers) for complex multi-physics interaction tasks.

For detailed documentation on deformable assets, implicit MPM solvers, and solver coupling frameworks, see [Deformables, MPM and Coupled Solvers](#4.3).

Sources: [docs/source/api/lab_contrib/isaaclab_contrib.coupling.rst]()

## Sim-to-Sim Policy Transfer and Solver Differences

Policies trained in one physics backend (such as PhysX) can be deployed or fine-tuned in another backend (such as Newton). Achieving successful transfer requires accounting for joint ordering conventions, constraint solver tolerances, contact model dynamics, and inertia representation differences.

For guidance on policy transfer strategies, joint mapping conventions, and behavioral mitigation techniques, see [Sim-to-Sim Policy Transfer and Solver Differences](#4.4).

Sources: [docs/source/how-to/transfer_policies_between_physx_and_newton.rst:21-111]()

---

# Page: PhysX and OVPhysX Backends

# PhysX and OVPhysX Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/isaaclab/isaaclab/physics/physics_manager.py](source/isaaclab/isaaclab/physics/physics_manager.py)
- [source/isaaclab/test/sim/test_simulation_context.py](source/isaaclab/test/sim/test_simulation_context.py)
- [source/isaaclab_ov/isaaclab_ov/physics/ovphysx_compat.py](source/isaaclab_ov/isaaclab_ov/physics/ovphysx_compat.py)
- [source/isaaclab_ov/isaaclab_ov/physics/ovphysx_manager.py](source/isaaclab_ov/isaaclab_ov/physics/ovphysx_manager.py)
- [source/isaaclab_ov/isaaclab_ov/physics/ovphysx_manager_cfg.py](source/isaaclab_ov/isaaclab_ov/physics/ovphysx_manager_cfg.py)
- [source/isaaclab_ov/test/physics/test_ovphysx_compat.py](source/isaaclab_ov/test/physics/test_ovphysx_compat.py)
- [source/isaaclab_ov/test/physics/test_ovphysx_manager_lifecycle.py](source/isaaclab_ov/test/physics/test_ovphysx_manager_lifecycle.py)
- [source/isaaclab_ov/test/physics/test_ovphysx_scene_data_backend.py](source/isaaclab_ov/test/physics/test_ovphysx_scene_data_backend.py)
- [source/isaaclab_physx/isaaclab_physx/physics/physx_manager.py](source/isaaclab_physx/isaaclab_physx/physics/physx_manager.py)
- [source/isaaclab_physx/test/assets/test_rigid_object.py](source/isaaclab_physx/test/assets/test_rigid_object.py)
- [source/isaaclab_physx/test/sim/test_physx_scene_data_backend.py](source/isaaclab_physx/test/sim/test_physx_scene_data_backend.py)
- [source/isaaclab_physx/test/sim/test_simulation_context_kit.py](source/isaaclab_physx/test/sim/test_simulation_context_kit.py)

</details>



## Purpose and Scope
This page details the implementation, architecture, lifecycles, and configuration of the `isaaclab_physx` and `isaaclab_ov` physics backend modules. It covers `PhysxManager` [source/isaaclab_physx/isaaclab_physx/physics/physx_manager.py:6-186]() and `OVPhysxManager` [source/isaaclab_ov/isaaclab_ov/physics/ovphysx_manager.py:6-48](), Fabric synchronization workflows, supported physical features, configuration options via dataclasses, and direct backend API access.

---

## 1. Overview

Isaac Lab supports multi-backend physics simulation, with PhysX and OVPhysX serving as GPU-accelerated physics engines for detailed rigid body and articulation dynamics.

- **PhysX Backend (`isaaclab_physx`):** Integrates directly with Isaac Sim's `omni.physx` Kit plugin and custom extensions. It provides a full-featured GPU solver and tensor-based APIs for joint/rigid body states, accelerations, and wrenches [source/isaaclab_physx/isaaclab_physx/physics/physx_manager.py:6-186]().
- **OVPhysX Backend (`isaaclab_ov`):** A standalone implementation/extension of PhysX through Omniverse Physics (`ovphysx` and `ovstage`), optimized for containerized or kit-less workflows. It uses `OVPhysxManager` for lifecycle control and exposes aligned tensor abstractions [source/isaaclab_ov/isaaclab_ov/physics/ovphysx_manager.py:6-48]().

Both backends integrate with Fabric-accelerated Scene Data Providers (SDP), enabling zero-copy data exchange between physics solvers, rendering pipelines, and learning frameworks.

Sources:
- `source/isaaclab_physx/isaaclab_physx/physics/physx_manager.py:6-186`()
- `source/isaaclab_ov/isaaclab_ov/physics/ovphysx_manager.py:6-48`()

---

## 2. Manager Lifecycles and Core Classes

### 2.1. PhysxManager (`isaaclab_physx.physics.physx_manager.PhysxManager`)
`PhysxManager` manages the PhysX simulation lifecycle:
- Instantiates and owns the PhysX simulation view via `omni.physics.tensors.create_simulation_view` [source/isaaclab_physx/isaaclab_physx/physics/physx_manager.py:183-183]().
- Handles initialization, reset, and physics callback registration (`PRE_PHYSICS_STEP`, `POST_PHYSICS_STEP`) [source/isaaclab_physx/isaaclab_physx/physics/physx_manager.py:82-83]().
- Manages Fabric synchronization to copy states between simulation tensors and USD stage prims.
- Embeds `AnimationRecorder` for PhysX PVD (PhysX Visual Debugger) recording [source/isaaclab_physx/isaaclab_physx/physics/physx_manager.py:97-123]().

### 2.2. OVPhysXManager (`isaaclab_ov.isaaclab_ov.physics.ovphysx_manager.OVPhysxManager`)
`OVPhysxManager` controls the kit-less or standalone OVPhysX lifecycle:
- Manages runtime version compatibility and lifecycle entry points via `ovphysx_compat` [source/isaaclab_ov/isaaclab_ov/physics/ovphysx_compat.py:35-114]().
- Attaches stages using `ovstage` and steps the simulation using the `ovphysx` C/Python API [source/isaaclab_ov/isaaclab_ov/physics/ovphysx_manager.py:6-11]().

### 2.3. Lifecycle Flow Diagram

```mermaid
flowchart TD
    A["SimulationContext"] -->|create_backend| B["PhysxManager / OVPhysxManager"]
    B --> C["InitializeSimulationView"]
    C --> D["RegisterPhysicsStepCallbacks"]
    D --> E["WaitForSimulationStep"]
    E --> F["AdvancePhysicsSimulation"]
    F --> G["SynchronizeFabricAndSDP"]
    G --> H["DispatchPostPhysicsEvents"]
    H --> E
    B -->|reset| I["ResetPhysicsState"]
    B -->|close| J["ReleaseSimulationView"]
```

Sources:
- `source/isaaclab_physx/isaaclab_physx/physics/physx_manager.py:6-186`()
- `source/isaaclab_ov/isaaclab_ov/physics/ovphysx_manager.py:6-48`()
- `source/isaaclab/isaaclab/physics/physics_manager.py:31-55`()

---

## 3. Fabric Synchronization and Scene Data Provider (SDP)

Fabric manages structured GPU memory buffers for physics states:
- During each step, physics managers invoke Fabric synchronization to update transforms, velocities, and link states between the GPU solver and runtime caches [source/isaaclab_physx/isaaclab_physx/physics/physx_manager.py:176-185]().
- Scene Data Providers (SDP) expose lazy-evaluated tensors, preventing redundant data duplication across consumers.

Sources:
- `source/isaaclab_physx/isaaclab_physx/physics/physx_manager.py:179-185`()
- `source/isaaclab_ov/isaaclab_ov/physics/ovphysx_manager.py:119-148`()

---

## 4. Supported Features and API Coverage

Both backends provide support for:
- GPU-accelerated batched multi-environment simulation [source/isaaclab_physx/isaaclab_physx/physics/physx_manager.py:183-183]().
- Articulations with implicit and ideal PD actuator models [source/isaaclab_physx/isaaclab_physx/physics/physx_manager.py:183-184]().
- Rigid objects, rigid object collections, and colliders [source/isaaclab_physx/test/assets/test_rigid_object.py:33-42]().
- Scene cloning via replication contexts [source/isaaclab_physx/isaaclab_physx/cloner/README.md]() (PhysX) and `CloneRecipe` [source/isaaclab_ov/isaaclab_ov/_clone.py]() (OVPhysX).
- Direct tensor access to positions, velocities, forces, and wrenches.

Sources:
- `source/isaaclab_physx/isaaclab_physx/physics/physx_manager.py:179-186`()
- `source/isaaclab_ov/isaaclab_ov/physics/ovphysx_manager.py:119-136`()

---

## 5. Configuration

Physics backends are configured using dataclasses:
- `PhysxBackendCfg` and `PhysxCfg` control simulation views, device selectors, and solver parameters [source/isaaclab_physx/isaaclab_physx/physics/physx_manager_cfg.py]().
- `OvPhysxBackendCfg` and `OvPhysxCfg` manage standalone runtime settings, cooked collider cache directories, and solver tolerances [source/isaaclab_ov/isaaclab_ov/physics/ovphysx_manager_cfg.py:30-108]().

Sources:
- `source/isaaclab_ov/isaaclab_ov/physics/ovphysx_manager_cfg.py:30-109`()

---

## 6. Direct API Access and Extensions

Advanced users can interface directly with native backend APIs:
- Access the native tensor views via `PhysxManager.simulation_view` [source/isaaclab_physx/isaaclab_physx/physics/physx_manager.py:183-184]() or `OvPhysxView`.
- Utilize custom Warp kernels for specialized actuator dynamics and force calculations.

Sources:
- `source/isaaclab_physx/isaaclab_physx/physics/physx_manager.py:179-185`()
- `source/isaaclab_ov/isaaclab_ov/physics/ovphysx_manager.py:119-145`()

---

## 7. Concept to Code Entity Mapping — PhysX Backend

```mermaid
graph LR
    subgraph NaturalLanguageSpace
    NL_SimContext["SimulationContext"]
    NL_PhysicsManager["Physics Manager"]
    NL_PhysX["PhysX Backend"]
    NL_Articulations["Articulation Assets"]
    NL_RigidObjects["RigidObject Assets"]
    NL_Fabric["Fabric Sync"]
    end

    subgraph CodeEntitySpace
    CE_SimContext["isaaclab.sim.SimulationContext"]
    CE_PhysxManager["isaaclab_physx.physics.physx_manager.PhysxManager"]
    CE_PhysxBackend["isaaclab_physx.physics.physx_manager.PhysxBackend"]
    CE_Articulation["isaaclab_physx.assets.articulation.articulation.Articulation"]
    CE_RigidObject["isaaclab_physx.assets.rigid_object.rigid_object.RigidObject"]
    CE_FabricSync["isaaclab_physx.renderers.fabric"]
    end

    NL_SimContext --> CE_SimContext
    NL_PhysicsManager --> CE_PhysxManager
    NL_PhysX --> CE_PhysxBackend
    NL_Articulations --> CE_Articulation
    NL_RigidObjects --> CE_RigidObject
    NL_Fabric --> CE_FabricSync

    CE_SimContext --> CE_PhysxManager
    CE_PhysxManager --> CE_PhysxBackend
    CE_PhysxManager --> CE_FabricSync
```

Sources:
- `source/isaaclab_physx/isaaclab_physx/physics/physx_manager.py:6-186`()
- `source/isaaclab_physx/isaaclab_physx/assets/articulation/articulation.py`()
- `source/isaaclab_physx/isaaclab_physx/assets/rigid_object/rigid_object.py`()

---

## 8. Concept to Code Entity Mapping — OVPhysX Backend

```mermaid
graph LR
    subgraph NaturalLanguageSpace
    NL_SimContext["SimulationContext"]
    NL_OVPhysxMgr["OVPhysxManager"]
    NL_OVBackend["OVPhysX Backend"]
    NL_FabricSync["Fabric Sync"]
    end

    subgraph CodeEntitySpace
    CE_SimContext["isaaclab.sim.SimulationContext"]
    CE_OVPhysxManager["isaaclab_ov.isaaclab_ov.physics.ovphysx_manager.OvPhysxManager"]
    CE_OVPhysxBackend["isaaclab_ov.isaaclab_ov.physics.ovphysx_manager.OvPhysxBackend"]
    CE_FabricSync["isaaclab_ov.isaaclab_ov.physics.ovphysx_manager.OvPhysxSceneDataBackend"]
    end

    NL_SimContext --> CE_SimContext
    NL_OVPhysxMgr --> CE_OVPhysxManager
    NL_OVBackend --> CE_OVPhysxBackend
    NL_FabricSync --> CE_FabricSync

    CE_SimContext --> CE_OVPhysxManager
    CE_OVPhysxManager --> CE_OVPhysxBackend
    CE_OVPhysxManager --> CE_FabricSync
```

Sources:
- `source/isaaclab_ov/isaaclab_ov/physics/ovphysx_manager.py:6-48`()
- `source/isaaclab_ov/isaaclab_ov/physics/ovphysx_manager.py:119-148`()

---

# Page: Newton Physics Backend

# Newton Physics Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/lab_newton/isaaclab_newton.physics.rst](docs/source/api/lab_newton/isaaclab_newton.physics.rst)
- [docs/source/overview/core-concepts/physical-backends/newton/migrating-assets-from-physx-to-newton.rst](docs/source/overview/core-concepts/physical-backends/newton/migrating-assets-from-physx-to-newton.rst)
- [pyproject.toml](pyproject.toml)
- [skills/user/prepare-assets-for-newton/SKILL.md](skills/user/prepare-assets-for-newton/SKILL.md)
- [skills/user/prepare-assets-for-newton/evaluations.md](skills/user/prepare-assets-for-newton/evaluations.md)
- [skills/user/prepare-assets-for-newton/examples.md](skills/user/prepare-assets-for-newton/examples.md)
- [skills/user/prepare-assets-for-newton/reference.md](skills/user/prepare-assets-for-newton/reference.md)
- [source/isaaclab/isaaclab/actuators/newton/adapter.py](source/isaaclab/isaaclab/actuators/newton/adapter.py)
- [source/isaaclab/isaaclab/assets/articulation/ordering_resolvers.py](source/isaaclab/isaaclab/assets/articulation/ordering_resolvers.py)
- [source/isaaclab/test/cli/test_uv_run_pyproject.py](source/isaaclab/test/cli/test_uv_run_pyproject.py)
- [source/isaaclab/test/sim/test_joint_drive_fragments.py](source/isaaclab/test/sim/test_joint_drive_fragments.py)
- [source/isaaclab/test/sim/test_newton_manager_visualization_state.py](source/isaaclab/test/sim/test_newton_manager_visualization_state.py)
- [source/isaaclab/test/sim/test_schema_fragments.py](source/isaaclab/test/sim/test_schema_fragments.py)
- [source/isaaclab_contrib/test/custom_coupling/test_manager.py](source/isaaclab_contrib/test/custom_coupling/test_manager.py)
- [source/isaaclab_newton/isaaclab_newton/cloner/newton_clone_utils.py](source/isaaclab_newton/isaaclab_newton/cloner/newton_clone_utils.py)
- [source/isaaclab_newton/isaaclab_newton/cloner/replicate.py](source/isaaclab_newton/isaaclab_newton/cloner/replicate.py)
- [source/isaaclab_newton/isaaclab_newton/physics/__init__.pyi](source/isaaclab_newton/isaaclab_newton/physics/__init__.pyi)
- [source/isaaclab_newton/isaaclab_newton/physics/newton_manager.py](source/isaaclab_newton/isaaclab_newton/physics/newton_manager.py)
- [source/isaaclab_newton/isaaclab_newton/physics/newton_manager_cfg.py](source/isaaclab_newton/isaaclab_newton/physics/newton_manager_cfg.py)
- [source/isaaclab_newton/isaaclab_newton/sim/schemas/schemas.py](source/isaaclab_newton/isaaclab_newton/sim/schemas/schemas.py)
- [source/isaaclab_newton/test/cloner/test_newton_builder_world_hook.py](source/isaaclab_newton/test/cloner/test_newton_builder_world_hook.py)
- [source/isaaclab_newton/test/cloner/test_rename_builder_labels.py](source/isaaclab_newton/test/cloner/test_rename_builder_labels.py)
- [source/isaaclab_newton/test/physics/test_newton_manager_abstraction.py](source/isaaclab_newton/test/physics/test_newton_manager_abstraction.py)
- [tools/wheel_builder/uv-overrides.txt](tools/wheel_builder/uv-overrides.txt)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page documents the Newton Physics Backend integration in Isaac Lab, covering the core `NewtonManager` and `NewtonCfg` components [source/isaaclab_newton/isaaclab_newton/physics/newton_manager.py:167-186](), [source/isaaclab_newton/isaaclab_newton/physics/newton_manager_cfg.py:115-179](), supported solver variants (MJWarp, XPBD, VBD, Featherstone, Kamino, and MPM), CUDA graph capture mechanisms, determinism guarantees, collision pipeline design, and asset preparation workflows.

Sources:
- `source/isaaclab_newton/isaaclab_newton/physics/newton_manager.py:167-186`
- `source/isaaclab_newton/isaaclab_newton/physics/newton_manager_cfg.py:115-179`

---

## NewtonManager and NewtonCfg Configuration

`NewtonManager` is the primary physics manager class [source/isaaclab_newton/isaaclab_newton/physics/newton_manager.py:167-186]() that interfaces Isaac Lab with Newton's native simulation constructs, including models, native state and control buffers, solver implementations, and collision pipelines. 

- The core simulation state resides in `NewtonBackend`, which acts as a container for a finalized Newton model and its associated Warp arrays [source/isaaclab_newton/isaaclab_newton/physics/newton_manager.py:45-47]().
- `NewtonCfg` inherits from Isaac Lab's base `PhysicsCfg` class [source/isaaclab_newton/isaaclab_newton/physics/newton_manager_cfg.py:115-122]() and controls parameters such as `num_substeps`, `collision_decimation`, `use_cuda_graph`, and `deterministic_mode` [source/isaaclab_newton/isaaclab_newton/physics/newton_manager_cfg.py:127-165]().
- The `solver_cfg` attribute delegates configuration to specific solver builders (`NewtonSolverCfg`) [source/isaaclab_newton/isaaclab_newton/physics/newton_manager_cfg.py:25-46]().

### Diagram: Newton Manager and Solver Architecture Bridge

```mermaid
graph TD
    NC[NewtonCfg] -->|selects| NM[NewtonManager]
    NC -->|contains| NSC[NewtonSolverCfg]
    NSC -->|instantiates| SC[SolverMuJoCo / SolverXPBD / SolverVBD]
    NM -->|owns| NB[NewtonBackend]
    NB -->|holds| M[Model]
    NB -->|holds| S[State]
    NM -->|uses| CP[CollisionPipeline]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources:
- `source/isaaclab_newton/isaaclab_newton/physics/newton_manager.py:167-186`
- `source/isaaclab_newton/isaaclab_newton/physics/newton_manager_cfg.py:25-46`
- `source/isaaclab_newton/isaaclab_newton/physics/newton_manager_cfg.py:115-179`

---

## Solver Variants Supported

Newton exposes several distinct solver architectures, configured via specialized solver config classes and mapped to native solvers [source/isaaclab_newton/test/physics/test_newton_manager_abstraction.py:83-93]():

- **MJWarp (`SolverMuJoCo`)**: Implements MuJoCo-compatible articulated rigid-body dynamics via Warp kernels, supporting internal MuJoCo contact solvers or Newton's collision pipeline [source/isaaclab_newton/test/physics/test_newton_manager_abstraction.py:84-85]().
- **XPBD (`SolverXPBD`)**: Extended Position-Based Dynamics solver designed for stable rigid and particle interactions, requiring the Newton collision pipeline [source/isaaclab_newton/test/physics/test_newton_manager_abstraction.py:86]().
- **VBD (`SolverVBD`)**: Variational-Based Dynamics solver optimized for cloth, cables, and soft-body mechanics [source/isaaclab_newton/test/physics/test_newton_manager_abstraction.py:87]().
- **Featherstone (`SolverFeatherstone`)**: Articulated rigid-body solver using explicit Featherstone algorithms [source/isaaclab_newton/test/physics/test_newton_manager_abstraction.py:88]().
- **Kamino (`SolverKamino`)**: Differentiable PD and ADMM solver variants supporting flexible collision pipeline toggles [source/isaaclab_newton/test/physics/test_newton_manager_abstraction.py:89-90]().
- **MPM (`SolverImplicitMPM`)**: Implicit Material Point Method solver specialized for volume deformables and particle-based bulk materials [source/isaaclab_newton/test/physics/test_newton_manager_abstraction.py:91]().

Sources:
- `source/isaaclab_newton/test/physics/test_newton_manager_abstraction.py:83-93`

---

## CUDA Graph Capture

Newton utilizes **CUDA graph capture** via `NewtonQueries.capture_graph()` and `NewtonQueries.run_query()` to pre-record GPU execution sequences and bypass CPU launch overhead during stepping [source/isaaclab_newton/isaaclab_newton/physics/newton_manager.py:131-174]().

- Graphs are captured immediately after the first eager physics step following initialization or resets [source/isaaclab_newton/isaaclab_newton/physics/newton_manager_cfg.py:136-144]().
- When rendering through Kit/RTX, nonblocking streams with relaxed capture modes are employed [source/isaaclab_newton/isaaclab_newton/physics/newton_manager.py:156-160](), [source/isaaclab_newton/isaaclab_newton/physics/newton_manager_cfg.py:136-144]().
- Controlled via `NewtonCfg.use_cuda_graph` [source/isaaclab_newton/isaaclab_newton/physics/newton_manager_cfg.py:136-144]().

Sources:
- `source/isaaclab_newton/isaaclab_newton/physics/newton_manager.py:131-174`
- `source/isaaclab_newton/isaaclab_newton/physics/newton_manager_cfg.py:136-144`

---

## Determinism Guarantees

Determinism in Newton is governed by `NewtonManager._resolve_deterministic_mode` and mapped to Warp's `wp.DeterministicMode` (e.g., `run_to_run` or `gpu_to_gpu`) [source/isaaclab_newton/test/physics/test_newton_manager_abstraction.py:75-134]().

- Ensures strict evaluation ordering across bodies, joints, and collision detectors.
- Supported explicitly on MJWarp (GPU-only with sensors disabled), XPBD, and Featherstone solvers [source/isaaclab_newton/isaaclab_newton/physics/newton_manager_cfg.py:146-164](). Unsupported solvers raise initialization errors rather than running non-deterministically [source/isaaclab_newton/test/physics/test_newton_manager_abstraction.py:147-154]().

Sources:
- `source/isaaclab_newton/test/physics/test_newton_manager_abstraction.py:75-134`
- `source/isaaclab_newton/isaaclab_newton/physics/newton_manager_cfg.py:146-164`

---

## Collision Pipeline Design

The collision pipeline is configured via `NewtonCollisionPipelineCfg` [source/isaaclab_newton/isaaclab_newton/physics/newton_manager_cfg.py:175-185]() and coordinates broadphase and narrowphase contact generation when internal solver contacts are disabled.

- `NewtonShapeCfg` defines default per-shape properties including collision margins (`margin = 0.01` recommended for triangle-mesh terrain), gaps, stiffness (`ke`), damping (`kd`), and friction coefficients (`mu`) [source/isaaclab_newton/isaaclab_newton/physics/newton_manager_cfg.py:70-113]().
- `collision_decimation` allows re-colliding every $N$ substeps to ensure stability [source/isaaclab_newton/isaaclab_newton/physics/newton_manager_cfg.py:130-131]().

Sources:
- `source/isaaclab_newton/isaaclab_newton/physics/newton_manager_cfg.py:70-113`
- `source/isaaclab_newton/isaaclab_newton/physics/newton_manager_cfg.py:130-131`
- `source/isaaclab_newton/isaaclab_newton/physics/newton_manager_cfg.py:175-185`

---

## Asset Preparation for Newton

Assets are prepared for Newton through USD ingestion, schema resolution, and multi-environment replication [source/isaaclab_newton/isaaclab_newton/cloner/replicate.py:101-160](), [source/isaaclab_newton/isaaclab_newton/cloner/newton_clone_utils.py:94-138]().

- **USD Import & Schema Resolution**: `build_source_builders` parses USD stages via `ModelBuilder.add_usd()`, applying schema resolvers (`schema_resolvers`) and handling mesh approximations [source/isaaclab_newton/isaaclab_newton/cloner/newton_clone_utils.py:94-138]().
- **Multi-Environment Replication**: `_replicate_newton` and `replicate_builder_mapping` instantiate clone plans across parallel environment worlds [source/isaaclab_newton/isaaclab_newton/cloner/replicate.py:101-160](), [source/isaaclab_newton/test/cloner/test_rename_builder_labels.py:32-58]().
- **Deformables**: Surface and volume deformables are added via `add_deformable_from_usd` or `add_visual_deformables_to_sources`, mapping material parameters such as density, particle radius, and elasticity [source/isaaclab_newton/isaaclab_newton/cloner/newton_clone_utils.py:30-92]().

### Diagram: Asset Import and Replication Pipeline

```mermaid
graph TD
    US[Usd.Stage] -->|parsed by| BSB[build_source_builders]
    BSB -->|invokes| MB[ModelBuilder.add_usd]
    MB -->|populates| SRC[SourceBuilders]
    SRC -->|replicated via| RN[_replicate_newton]
    RN -->|generates| W[ModelBuilder Worlds]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources:
- `source/isaaclab_newton/isaaclab_newton/cloner/replicate.py:101-160`
- `source/isaaclab_newton/isaaclab_newton/cloner/newton_clone_utils.py:30-138`
- `source/isaaclab_newton/test/cloner/test_rename_builder_labels.py:32-58`

---

# Page: Deformables, MPM and Coupled Solvers

# Deformables, MPM and Coupled Solvers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/newton/proxy-coupling.jpg](docs/source/_static/newton/proxy-coupling.jpg)
- [docs/source/api/lab_contrib/isaaclab_contrib.coupling.rst](docs/source/api/lab_contrib/isaaclab_contrib.coupling.rst)
- [docs/source/concepts/coupled_solvers.rst](docs/source/concepts/coupled_solvers.rst)
- [docs/source/concepts/using_mpm.rst](docs/source/concepts/using_mpm.rst)
- [docs/source/how-to/mpm_tutorials.rst](docs/source/how-to/mpm_tutorials.rst)
- [docs/source/how-to/run_state_machines.rst](docs/source/how-to/run_state_machines.rst)
- [docs/source/overview/core-concepts/physical-backends/newton/extending-newton-solvers.rst](docs/source/overview/core-concepts/physical-backends/newton/extending-newton-solvers.rst)
- [docs/source/overview/core-concepts/physical-backends/newton/index.rst](docs/source/overview/core-concepts/physical-backends/newton/index.rst)
- [docs/source/overview/core-concepts/physical-backends/newton/mjwarp-solver.rst](docs/source/overview/core-concepts/physical-backends/newton/mjwarp-solver.rst)
- [docs/source/overview/core-concepts/physical-backends/newton/newton-manager-abstraction.rst](docs/source/overview/core-concepts/physical-backends/newton/newton-manager-abstraction.rst)
- [docs/source/overview/core-concepts/physical-backends/newton/supported-features.rst](docs/source/overview/core-concepts/physical-backends/newton/supported-features.rst)
- [docs/source/overview/core-concepts/physical-backends/newton/using-vbd-solver.rst](docs/source/overview/core-concepts/physical-backends/newton/using-vbd-solver.rst)
- [examples/_rizon_sharpa_teapot_coupler.py](examples/_rizon_sharpa_teapot_coupler.py)
- [examples/demos/teapot_fill.py](examples/demos/teapot_fill.py)
- [examples/rizon_sharpa_teapot.py](examples/rizon_sharpa_teapot.py)
- [source/isaaclab/isaaclab/app/loading_screen.py](source/isaaclab/isaaclab/app/loading_screen.py)
- [source/isaaclab/test/app/test_loading_screen.py](source/isaaclab/test/app/test_loading_screen.py)
- [source/isaaclab_contrib/isaaclab_contrib/coupling/__init__.pyi](source/isaaclab_contrib/isaaclab_contrib/coupling/__init__.pyi)
- [source/isaaclab_contrib/isaaclab_contrib/coupling/coupler.py](source/isaaclab_contrib/isaaclab_contrib/coupling/coupler.py)
- [source/isaaclab_contrib/isaaclab_contrib/coupling/coupler_cfg.py](source/isaaclab_contrib/isaaclab_contrib/coupling/coupler_cfg.py)
- [source/isaaclab_contrib/test/coupling/test_coupler.py](source/isaaclab_contrib/test/coupling/test_coupler.py)
- [source/isaaclab_contrib/test/coupling/test_coupler_runtime.py](source/isaaclab_contrib/test/coupling/test_coupler_runtime.py)
- [source/isaaclab_newton/test/physics/test_vbd_core.py](source/isaaclab_newton/test/physics/test_vbd_core.py)
- [source/isaaclab_ov/isaaclab_ov/sensors/frame_transformer/frame_transformer.py](source/isaaclab_ov/isaaclab_ov/sensors/frame_transformer/frame_transformer.py)
- [source/isaaclab_ov/test/physics/test_ovphysx_gravity.py](source/isaaclab_ov/test/physics/test_ovphysx_gravity.py)
- [source/isaaclab_physx/isaaclab_physx/sensors/frame_transformer/frame_transformer.py](source/isaaclab_physx/isaaclab_physx/sensors/frame_transformer/frame_transformer.py)
- [source/isaaclab_physx/test/sensors/test_frame_transformer.py](source/isaaclab_physx/test/sensors/test_frame_transformer.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/franka_pour/pour_env.py](source/isaaclab_tasks/isaaclab_tasks/contrib/franka_pour/pour_env.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/g1_terrain/granular.py](source/isaaclab_tasks/isaaclab_tasks/contrib/g1_terrain/granular.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/gb300_sharpa_insertion/hydroelastic.py](source/isaaclab_tasks/isaaclab_tasks/contrib/gb300_sharpa_insertion/hydroelastic.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/rizon_sharpa_coffee/demo_env.py](source/isaaclab_tasks/isaaclab_tasks/contrib/rizon_sharpa_coffee/demo_env.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/lift/config/franka_soft/franka_cable_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/core/lift/config/franka_soft/franka_cable_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/lift/config/franka_soft/franka_cloth_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/core/lift/config/franka_soft/franka_cloth_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/lift/config/franka_soft/franka_soft_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/core/lift/config/franka_soft/franka_soft_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/lift/config/kuka_allegro/kuka_allegro_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/core/lift/config/kuka_allegro/kuka_allegro_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/lift/lift_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/core/lift/lift_env_cfg.py)
- [source/isaaclab_tasks/test/core/test_ovphysx_camera_presets.py](source/isaaclab_tasks/test/core/test_ovphysx_camera_presets.py)
- [source/isaaclab_visualizers/isaaclab_visualizers/newton/particle_surface.py](source/isaaclab_visualizers/isaaclab_visualizers/newton/particle_surface.py)

</details>



This section covers the handling of deformable objects such as cloth, cables, and soft bodies in Isaac Lab, describes the implicit Material Point Method (MPM) solver integration, and explains the coupled solver system implemented via `isaaclab_contrib`. We provide detailed insights into the implementation of deformable physics, the MPM solver architecture, and the proxy and ADMM coupling mechanisms for multi-solver simulations. Example tasks illustrate practical usage for deformable manipulation and soft body interaction scenarios.

---

## 4.3.1 Deformable Objects in Isaac Lab

Isaac Lab supports the simulation of deformable objects including cloth-like surface deformables, cable-like linear deformables, and volumetric soft bodies. These deformables are integrated primarily via the Newton backend, which leverages specialized solvers such as VBD (Volume/Surface-Based Deformables) and MPM (Material Point Method).

### Types of Deformables
- **Surface deformables (cloth):** Modeled as mesh surfaces with elastic and bending properties. Data is represented by triangular meshes with parameters such as edge stiffnesses (`tri_ke`, `edge_ke`) and bending stiffness.
- **Cable deformables:** Represented as chains of connected linear elements with stretch and bend stiffness.
- **Volumetric soft bodies:** Modeled as tetrahedral or cuboid meshes with elastic deformation, supported via the MPM solver or VBD backend configurations.

### Configuration and Scene Integration

Deformables are defined through `DeformableObjectCfg` and integrated into scenes via configuration presets that specify properties like material parameters, physics backend specifics, collision properties, and visual materials. For Newton backend deformables, configurations use specialized schemas such as `NewtonDeformableBodyPropertiesCfg` and `NewtonSurfaceDeformableBodyMaterialCfg` [source/isaaclab_tasks/isaaclab_tasks/core/lift/config/franka_soft/franka_soft_env_cfg.py:84-126](), `[source/isaaclab_tasks/isaaclab_tasks/core/lift/config/franka_soft/franka_cloth_env_cfg.py:116-164]().`

Sources:  
- `[source/isaaclab_tasks/isaaclab_tasks/core/lift/config/franka_soft/franka_soft_env_cfg.py:84-126]()`  
- `[source/isaaclab_tasks/isaaclab_tasks/core/lift/config/franka_soft/franka_cloth_env_cfg.py:116-164]()`  
- `[docs/source/concepts/deformables.rst]()`

---

## 4.3.2 The Implicit MPM Solver (`NewtonMPMManager`)

### Overview

Newton backend includes the implicit Material Point Method (MPM) solver, which models volumetric deformable materials using particles discretizing the volume and an underlying grid for implicit updates. The solver is implicit and offers enhanced stability for stiff materials like sand, snow, and granular media.

### Data Model and Spawners

MPM objects are configured using `MPMObjectCfg` which extends the deformable-object configuration and incorporates particle spawners:
- `MPMGridCfg` fills an axis-aligned local box with a particle lattice based on `voxel_size` and `particles_per_cell`.
- `MPMPointsCfg` places particles at explicit local positions with optional velocities, masses, and radii.

Per-particle material values are authored with `MPMParticleMaterialCfg` (`NewtonMPMMaterialAPI`), while solver-wide settings like `critical_fraction` live on `MPMSolverCfg` (`NewtonMPMSceneAPI`) [docs/source/concepts/using_mpm.rst:142-165]().

### Example: Teapot Fill Demo

The implicit MPM solver powers granular simulation demos such as `teapot_fill.py`, where water/fluid is seeded inside an enclosed air cavity using cavity sampling (`sample_particles_in_cavity`) and interacts with rigid colliders [examples/demos/teapot_fill.py:6-146]().

Sources:  
- `[docs/source/concepts/using_mpm.rst:1-173]()`  
- `[examples/demos/teapot_fill.py:6-146]()`  

---

## 4.3.3 Coupled Solvers with `isaaclab_contrib`

Isaac Lab supports coupled physics solvers that partition a shared Newton model across multiple solver instances, allowing simulation of heterogeneous physics (e.g., rigid bodies + deformable materials or MPM fluids) with state and force exchange.

### Coupling Paradigm and Algorithms

- **Proxy Coupler (`SolverCoupledProxy`):** A source-owned body or particle appears as a virtual endpoint in a destination solver. The destination returns feedback on a later pass or iteration. This is the established path for Isaac Lab's coupled MJWarp--VBD and rigid--MPM tasks [docs/source/concepts/coupled_solvers.rst:79-86]().
- **ADMM Coupler (`SolverCoupledADMM`):** The coupler creates interface constraints between entries, iterates the sub-solvers, and applies equal and opposite interface forces through an iterative optimization scheme (Alternating Direction Method of Multipliers) [docs/source/concepts/coupled_solvers.rst:87-94]().

### Configuration Classes

Coupling is configured using `CouplerEntryCfg` for individual solver domains, and either `CouplerProxyCfg` or `CouplerAdmmCfg` as the solver configuration parameter in `NewtonCfg`. Proxy mappings (`CouplerProxyMappingCfg`) define the interacting bodies and collision pipelines [source/isaaclab_tasks/isaaclab_tasks/core/lift/config/franka_soft/franka_soft_env_cfg.py:133-174]().

### Implementation: `CouplerSolver`

The coupler manager resolves ownership selectors, validates configurations, and builds the coupled solver (`SolverCoupled` sub-classes) from the entry configurations and model views [source/isaaclab_contrib/isaaclab_contrib/coupling/coupler.py:42-136](), `[source/isaaclab_contrib/test/coupling/test_coupler.py:147-199]()`.

### Diagram: Solver Coupling Configuration and Data Flow

```mermaid
graph TD
    Model["Model(Model)"] -->|Resolved via CouplerEntryCfg| EntryRigid["SolverCoupled.Entry: rigid(MJWarpSolverCfg)"]
    Model -->|Resolved via CouplerEntryCfg| EntrySoft["SolverCoupled.Entry: soft(VBDSolverCfg)"]
    EntryRigid --> ProxyMap["CouplerProxyMappingCfg"]
    EntrySoft --> ProxyMap
    ProxyMap --> CouplerConfig["CouplerProxyCfg"]
    CouplerConfig --> CouplerBuilder["_build_proxy_coupled_solver()"]
    CouplerBuilder --> CoupledSolver["SolverCoupledProxy"]
    CoupledSolver -->|Iterative Exchange| EntryRigid & EntrySoft
```
Sources:  
- `[source/isaaclab_contrib/isaaclab_contrib/coupling/coupler.py:42-136]()`  
- `[source/isaaclab_contrib/test/coupling/test_coupler.py:147-199]()`  
- `[docs/source/concepts/coupled_solvers.rst:26-116]()`

---

## 4.3.4 Example Lift and Soft Body Tasks

Isaac Lab includes several task environment definitions demonstrating deformables, MPM, and coupled solvers in action within `isaaclab_tasks`:
- **Franka Soft Beam Lift (`franka_soft_env_cfg.py`)**: Uses `NewtonCfg` with a `CouplerProxyCfg` combining an `MJWarpSolverCfg` for the Franka robot and a `VBDSolverCfg` for the soft beam [source/isaaclab_tasks/isaaclab_tasks/core/lift/config/franka_soft/franka_soft_env_cfg.py:133-174]().
- **Franka Cloth Lift (`franka_cloth_env_cfg.py`)**: Surface deformable cloth lifting draped over support geometry, using proxy coupling between the robot/supports and cloth particles [source/isaaclab_tasks/isaaclab_tasks/core/lift/config/franka_soft/franka_cloth_env_cfg.py:49-91]().

### Diagram: Franka Soft Lift Task Architecture

```mermaid
graph LR
    Task["IsaacContrib-Franka-Soft-Lift"] --> Scene["InteractiveSceneCfg"]
    Scene --> Robot["ArticulationCfg: FRANKA_PANDA_CFG"]
    Scene --> Deformable["DeformableObjectCfg: MeshCuboidCfg"]
    Task --> PhysCfg["PhysicsCfg: newton_mjwarp_vbd_proxy"]
    PhysCfg --> NewtonCfg["NewtonCfg"]
    NewtonCfg --> Coupler["CouplerProxyCfg"]
    Coupler --> Entry1["CouplerEntryCfg: MJWarpSolverCfg"]
    Coupler --> Entry2["CouplerEntryCfg: VBDSolverCfg"]
    Coupler --> Proxy["CouplerProxyMappingCfg"]
    Proxy --> Solver["SolverCoupledProxy"]
```
Sources:  
- `[source/isaaclab_tasks/isaaclab_tasks/core/lift/config/franka_soft/franka_soft_env_cfg.py:1-176]()`  
- `[source/isaaclab_tasks/isaaclab_tasks/core/lift/config/franka_soft/franka_cloth_env_cfg.py:1-184]()`

---

## Technical References

| Description | Location (File: Lines) |
| --- | --- |
| Franka soft environment config and solver presets | `[source/isaaclab_tasks/isaaclab_tasks/core/lift/config/franka_soft/franka_soft_env_cfg.py:1-176]()` |
| Franka cloth environment config and proxy setup | `[source/isaaclab_tasks/isaaclab_tasks/core/lift/config/franka_soft/franka_cloth_env_cfg.py:1-184]()` |
| Newton coupler implementation (`CouplerSolver`) | `[source/isaaclab_contrib/isaaclab_contrib/coupling/coupler.py:42-136]()` |
| Pure-Python coupler configuration tests | `[source/isaaclab_contrib/test/coupling/test_coupler.py:147-199]()` |
| Coupled solvers conceptual documentation | `[docs/source/concepts/coupled_solvers.rst:1-159]()` |
| Implicit MPM tutorial and guide | `[docs/source/concepts/using_mpm.rst:1-173]()` |
| Teapot fill demo script | `[examples/demos/teapot_fill.py:6-146]()` |

---

# Page: Sim-to-Sim Policy Transfer and Solver Differences

# Sim-to-Sim Policy Transfer and Solver Differences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/concepts/solver_differences.rst](docs/source/concepts/solver_differences.rst)
- [docs/source/how-to/transfer_policies_between_physx_and_newton.rst](docs/source/how-to/transfer_policies_between_physx_and_newton.rst)
- [skills/user/isaaclab-transferring-policies-sim-to-sim/SKILL.md](skills/user/isaaclab-transferring-policies-sim-to-sim/SKILL.md)
- [skills/user/isaaclab-transferring-policies-sim-to-sim/evaluations.md](skills/user/isaaclab-transferring-policies-sim-to-sim/evaluations.md)
- [skills/user/isaaclab-transferring-policies-sim-to-sim/examples.md](skills/user/isaaclab-transferring-policies-sim-to-sim/examples.md)
- [skills/user/isaaclab-transferring-policies-sim-to-sim/reference.md](skills/user/isaaclab-transferring-policies-sim-to-sim/reference.md)
- [source/isaaclab/isaaclab/assets/articulation/ordering.py](source/isaaclab/isaaclab/assets/articulation/ordering.py)
- [source/isaaclab/test/assets/test_articulation_ordering.py](source/isaaclab/test/assets/test_articulation_ordering.py)

</details>



This page describes the process, technical considerations, and implementation details for transferring Reinforcement Learning (RL) policies between the **PhysX** and **Newton** physics backends in Isaac Lab. It covers joint and body ordering conventions via `isaaclab.assets.articulation.ordering`, solver behavioral differences among PhysX and Newton solvers, control nuances like mimic-joint drive graphs, and the evaluation matrix used for cross-physics validation.

---

## Purpose and Scope

Sim-to-sim policy transfer evaluates or deploys a policy checkpoint trained in one physics backend (e.g., PhysX) in a different physics backend (e.g., Newton MJWarp), and vice versa. The scope includes:
- Ensuring MDP contract parity via `PresetCfg` resolution [docs/source/how-to/transfer_policies_between_physx_and_newton.rst:28-34]().
- Correcting cross-backend joint and body axis permutations using `isaaclab.assets.articulation.ordering` [source/isaaclab/isaaclab/assets/articulation/ordering.py:10-16]().
- Reconciling actuator models and mimic joint drive graphs [docs/source/how-to/transfer_policies_between_physx_and_newton.rst:69-95]().
- Validating the full training/deployment matrix (PP, PN, NN, NP) [skills/user/isaaclab-transferring-policies-sim-to-sim/reference.md:98-106]().

Sources: [docs/source/how-to/transfer_policies_between_physx_and_newton.rst:15-22](), [source/isaaclab/isaaclab/assets/articulation/ordering.py:6-17]()

---

## Task Readiness and Checkpoint Compatibility

The same registered task must describe a single Markov decision process (MDP) across both engines [docs/source/how-to/transfer_policies_between_physx_and_newton.rst:28-29](). Selecting `physics=isaacsim_physx` or `physics=newton_mjwarp` resolves backend alternatives through `PresetCfg` [docs/source/how-to/transfer_policies_between_physx_and_newton.rst:29-31](). 

Before transfer, the policy interface contracts must match exactly:

| Policy Interface | Required Equality |
| --- | --- |
| Actions | Term order, ordered joint or body names, width, target type, scale, offset, and clipping [docs/source/how-to/transfer_policies_between_physx_and_newton.rst:48-49](). |
| Observations | Group and term order, tensor width, history length, units, frames, clipping, and corruption behavior [docs/source/how-to/transfer_policies_between_physx_and_newton.rst:50-52](). |
| Policy State | Normalization statistics, recurrent-state shape and reset, commands, and privileged inputs [docs/source/how-to/transfer_policies_between_physx_and_newton.rst:53-55](). |
| Timing | Physics `dt`, decimation, policy period, and action-hold behavior (Newton substeps may differ internally) [docs/source/how-to/transfer_policies_between_physx_and_newton.rst:56-58](). |
| Mechanism | Ordered bodies and joints, active degrees of freedom, and mimic or equality coupling [docs/source/how-to/transfer_policies_between_physx_and_newton.rst:59-60](). |
| Episode | Reset and command distributions, reward and termination meanings, horizon, and success definition [docs/source/how-to/transfer_policies_between_physx_and_newton.rst:61-63](). |

### Diagram: Checkpoint and MDP Contract Verification Pipeline
```mermaid
graph TD
  SourceConfig["PresetCfg Resolution"] --> MDPCheck["MDP Contract Validation"]
  MDPCheck --> ActionCheck["Action Terms & Ordering"]
  MDPCheck --> ObsCheck["Observation Groups & Tensors"]
  MDPCheck --> StateCheck["Normalization & Recurrent State"]
  ActionCheck --> Match["Exact Equality Required"]
  ObsCheck --> Match
  StateCheck --> Match
  Match --> TransferReady["Ready for Sim-to-Sim Evaluation"]
```
Sources: [docs/source/how-to/transfer_policies_between_physx_and_newton.rst:25-64](), [skills/user/isaaclab-transferring-policies-sim-to-sim/reference.md:14-29]()

---

## Joint and Body Ordering Conventions and Implementation

PhysX and Newton MJWarp traverse USD articulations differently, meaning branched robots yield joint and body tensor axes that are permutations of each other [skills/user/isaaclab-transferring-policies-sim-to-sim/reference.md:41-43](). The module `isaaclab.assets.articulation.ordering` provides the public ordering surface [source/isaaclab/isaaclab/assets/articulation/ordering.py:6-13]().

### Key Classes and Functions in `ordering.py`
- `ArticulationOrderingConvention`: Enum containing `"physx"`, `"mjwarp"`, and `"robot_schema"` [source/isaaclab/isaaclab/assets/articulation/ordering.py:50-65]().
- `ArticulationNameMap`: Frozen dataclass storing CPU index tuples and read-only Warp `wp.int32` arrays (`user_to_backend` and `backend_to_user`) on the articulation device [source/isaaclab/isaaclab/assets/articulation/ordering.py:68-100]().
- `parse_articulation_ordering_convention()`: Parses symbolic convention aliases [source/isaaclab/isaaclab/assets/articulation/ordering.py:103-139]().
- `apply_articulation_ordering_preset()`: Applies an ordering convention preset to an `ArticulationCfg` object [source/isaaclab/isaaclab/assets/articulation/ordering.py:142-167]().

Set both `joint_ordering` and `body_ordering` to one convention for training and every replay [docs/source/how-to/transfer_policies_between_physx_and_newton.rst:104-106](). A scrambled axis causes immediate policy collapse within a few dozen steps [docs/source/how-to/transfer_policies_between_physx_and_newton.rst:114-116]().

### Diagram: Articulation Ordering Code Entity Mapping
```mermaid
graph TD
  ConfigInput["ArticulationCfg"] --> ApplyPreset["apply_articulation_ordering_preset()"]
  ApplyPreset --> ParseConv["parse_articulation_ordering_convention()"]
  ParseConv --> EnumCheck["ArticulationOrderingConvention (PHYSX, MJWARP, ROBOT_SCHEMA)"]
  EnumCheck --> BuildMap["build_articulation_name_map()"]
  BuildMap --> NameMapObj["ArticulationNameMap (user_to_backend, backend_to_user)"]
  NameMapObj --> WarpArray["wp.array (wp.int32 device maps)"]
```
Sources: [source/isaaclab/isaaclab/assets/articulation/ordering.py:6-167](), [source/isaaclab/test/assets/test_articulation_ordering.py:78-158]()

---

## Solver Behavioral Differences

Different solvers handle contacts, constraints, and state propagation using distinct mathematical models [docs/source/concepts/solver_differences.rst:11-139]().

| Capability / Feature | PhysX (`PhysxCfg`) | Newton MJWarp (`MJWarpSolverCfg`) | Newton Kamino (PADMM / DVI) | Newton VBD | Newton MPM |
|-------------------|---|---|---|---|---|
| Main Workload | Rigid robots, mesh deformables | Rigid articulated robots | Rigid mechanisms with loops | Cloth, soft bodies, cables | Fluids, granular media, snow |
| Articulation Formulation | Reduced coordinates [docs/source/concepts/solver_differences.rst:70-70]() | Generalized coordinates [docs/source/concepts/solver_differences.rst:71-71]() | Maximal coordinates [docs/source/concepts/solver_differences.rst:72-72]() | Limited maximal-coordinate joints [docs/source/concepts/solver_differences.rst:73-73]() | No joint dynamics [docs/source/concepts/solver_differences.rst:74-74]() |
| Friction Model | Patch-based Coulomb friction [docs/source/concepts/solver_differences.rst:150-152]() | MuJoCo contact model (elliptic/pyramidal cones) [docs/source/concepts/solver_differences.rst:152-154]() | Maximal-coordinate constrained dynamics solve [docs/source/concepts/solver_differences.rst:154-156]() | Material and contact stiffness [docs/source/concepts/solver_differences.rst:103-104]() | Rheology convergence [docs/source/concepts/solver_differences.rst:104-105]() |

### Diagram: Solver Architecture and Execution Flow
```mermaid
graph LR
  SimContext["SimulationContext"] --> BackendSelector["Backend Resolver (physics=)"]
  BackendSelector --> PhysXBackend["isaaclab_physx: PhysxManager"]
  BackendSelector --> NewtonBackend["isaaclab_newton: NewtonManager"]
  
  PhysXBackend --> PhysXEngine["PhysX Solver (Reduced Coords + TGS/PGS)"]
  NewtonBackend --> MJWarpEngine["MJWarp Solver (MuJoCo Warp)"]
  NewtonBackend --> KaminoEngine["Kamino Solver (P-ADMM / DVI)"]
  NewtonBackend --> VBDEngine["VBD Solver (Deformables)"]
```
Sources: [docs/source/concepts/solver_differences.rst:44-118]()

---

## Mimic-Joint Action Nuance and Control Behavior

PhysX and Newton MJWarp differ in how they construct drive graphs for mimic joints [docs/source/how-to/transfer_policies_between_physx_and_newton.rst:69-75](). 
- Newton imports mimic relations as constraints and lowers them to MuJoCo `mjEQ_JOINT` equality constraints, driving only `panda_finger_joint1` while moving `panda_finger_joint2` through the equality [docs/source/how-to/transfer_policies_between_physx_and_newton.rst:70-73]().
- PhysX creates a native two-way articulation mimic constraint where the follower remains driveable, meaning a wildcard actuator expression assigning stiffness and damping to both fingers applies double the PD effort relative to MJWarp [docs/source/how-to/transfer_policies_between_physx_and_newton.rst:73-80]().

To reconcile this, configure the follower joint with zero stiffness and damping [docs/source/how-to/transfer_policies_between_physx_and_newton.rst:81-98]():
```python
"panda_hand": ImplicitActuatorCfg(
    joint_names_expr=["panda_finger_joint1"],
    # physical limits, gains, and armature
),
"panda_finger2_passive": ImplicitActuatorCfg(
    joint_names_expr=["panda_finger_joint2"],
    stiffness=0.0,
    damping=0.0,
    # retain follower limits and armature
),
```

Sources: [docs/source/how-to/transfer_policies_between_physx_and_newton.rst:66-100]()

---

## Validation Matrix and Execution Workflows

To rigorously test sim-to-sim policy transfer, evaluate the full four-quadrant training and deployment matrix [skills/user/isaaclab-transferring-policies-sim-to-sim/reference.md:98-106]():

| Training Backend | Deployment Backend | Label |
| --- | --- | --- |
| PhysX | PhysX | PP [skills/user/isaaclab-transferring-policies-sim-to-sim/reference.md:102-102]() |
| PhysX | Newton MJWarp | PN [skills/user/isaaclab-transferring-policies-sim-to-sim/reference.md:103-103]() |
| Newton MJWarp | Newton MJWarp | NN [skills/user/isaaclab-transferring-policies-sim-to-sim/reference.md:104-104]() |
| Newton MJWarp | PhysX | NP [skills/user/isaaclab-transferring-policies-sim-to-sim/reference.md:105-105]() |

Command pattern for replaying a PhysX-trained checkpoint in Newton (PN) with explicit ordering overrides:
```bash
uv run isaaclab play --rl_library rsl_rl --task PLAY_TASK \
  --checkpoint /absolute/path/to/physx_checkpoint.pt physics=newton_mjwarp \
  env.scene.robot.joint_ordering=physx env.scene.robot.body_ordering=physx
```

Sources: [skills/user/isaaclab-transferring-policies-sim-to-sim/reference.md:47-57,98-116]()

---

## References and Further Reading
- [Transfer Policies Between PhysX and Newton Guide](docs/source/how-to/transfer_policies_between_physx_and_newton.rst)
- [Solver Differences Concept Page](docs/source/concepts/solver_differences.rst)
- [Public Articulation Ordering Module](source/isaaclab/isaaclab/assets/articulation/ordering.py)
- [Isaac Lab Sim-to-Sim Policy Transfer Skill](skills/user/isaaclab-transferring-policies-sim-to-sim/SKILL.md)

Sources: [docs/source/how-to/transfer_policies_between_physx_and_newton.rst:1-143](), [docs/source/concepts/solver_differences.rst:1-158](), [source/isaaclab/isaaclab/assets/articulation/ordering.py:1-169](), [skills/user/isaaclab-transferring-policies-sim-to-sim/SKILL.md:1-40]()

---

# Page: Rendering and Visualization

# Rendering and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/isaaclab/isaaclab/renderers/base_renderer.py](source/isaaclab/isaaclab/renderers/base_renderer.py)
- [source/isaaclab/isaaclab/renderers/renderer_cfg.py](source/isaaclab/isaaclab/renderers/renderer_cfg.py)
- [source/isaaclab/test/renderers/test_camera_output_contract.py](source/isaaclab/test/renderers/test_camera_output_contract.py)
- [source/isaaclab/test/sensors/test_first_frame_textured_rendering.py](source/isaaclab/test/sensors/test_first_frame_textured_rendering.py)
- [source/isaaclab_newton/isaaclab_newton/renderers/newton_warp_renderer.py](source/isaaclab_newton/isaaclab_newton/renderers/newton_warp_renderer.py)
- [source/isaaclab_newton/isaaclab_newton/renderers/newton_warp_renderer_cfg.py](source/isaaclab_newton/isaaclab_newton/renderers/newton_warp_renderer_cfg.py)
- [source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer.py](source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer.py)
- [source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer_cfg.py](source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer_cfg.py)
- [source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer_utils.py](source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer_utils.py)
- [source/isaaclab_physx/test/renderers/test_isaac_rtx_renderer_contract.py](source/isaaclab_physx/test/renderers/test_isaac_rtx_renderer_contract.py)
- [source/isaaclab_physx/test/renderers/test_isaac_rtx_renderer_utils.py](source/isaaclab_physx/test/renderers/test_isaac_rtx_renderer_utils.py)

</details>



This section provides a high-level overview of the rendering and visualization subsystem within Isaac Lab. The system is designed with pluggable renderer and visualizer components that integrate closely with cameras and scene data. This modular architecture supports multiple rendering backends and diverse visualization approaches to suit the varied needs of robotics simulation and benchmarking.

## Purpose and Scope

Rendering and visualization in Isaac Lab form the output layer of simulation, enabling both real-time scene viewing and media capture for analysis and reporting. The design decouples rendering from the core physics and simulation steps through a **RenderContext** that orchestrates registered renderers responsible for generating image data from camera sensors bound to scene objects.

A complementary **visualizer** system manages how rendered data is configured, displayed, and streamed, including support for Kit-based views and alternative render windows or visualization frameworks.

This page introduces key concepts, how renderers and visualizers relate to cameras and scene data, and points to detailed child pages for expansive coverage and implementation specifics.

For details on concrete implementations, see [Renderers (OVRTX, Isaac RTX, Newton Warp)](#5.1), [Visualizers (Kit, Newton GL/RTX, Rerun, Viser)](#5.2), and [Video Recording and Media Capture](#5.3).

Sources: `source/isaaclab/isaaclab/renderers/base_renderer.py:40-115`()

---

## Pluggable Renderer System

Isaac Lab supports multiple renderer backends selectable via configuration. Each renderer extends `BaseRenderer` (`source/isaaclab/isaaclab/renderers/base_renderer.py:40-40`()) and is registered through the simulation's `RenderContext`, which tracks active renderer instances, manages lifecycle initialization, and oversees visual material management.

### RenderContext and BaseRenderer

- The `BaseRenderer` class (`source/isaaclab/isaaclab/renderers/base_renderer.py:40-40`()) defines the abstract interface for all backend renderers, requiring methods for stage preparation (`BaseRenderer.prepare_stage`), render data creation (`BaseRenderer.create_render_data`), output buffer binding (`BaseRenderer.set_outputs`), and transform updates (`BaseRenderer.update_transforms`).
- Renderers support diverse output layouts via `RenderBufferKind` and `RenderBufferSpec` (`source/isaaclab/isaaclab/renderers/base_renderer.py:67-75`()).

### Renderer Types Supported

- **OVRTX Renderer**: A USD-based renderer forming a render-product pipeline supporting various shading models and configurations.
- **Isaac RTX Renderer**: Implemented in `IsaacRtxRenderer` (`source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer.py:168-173`()), leveraging NVIDIA's Isaac RTX and Omniverse Replicator for GPU path-tracing rendering, configurable via global settings (`IsaacRtxRendererCfg` in `source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer_cfg.py:121-127`()).
- **Newton Warp Renderer**: Implemented in `NewtonWarpRenderer` (`source/isaaclab_newton/isaaclab_newton/renderers/newton_warp_renderer.py:6-6`()), specialized for the Newton physics backend with warp-based accelerated tiled camera rendering (`NewtonWarpRendererCfg` in `source/isaaclab_newton/isaaclab_newton/renderers/newton_warp_renderer_cfg.py:23-30`()).

For detailed insights on renderer implementations, material handling, render contexts, and benchmark tests, see [Renderers (OVRTX, Isaac RTX, Newton Warp)](#5.1).

Sources: `source/isaaclab/isaaclab/renderers/base_renderer.py:40-115`(), `source/isaac_physx/isaaclab_physx/renderers/isaac_rtx_renderer.py:168-173`(), `source/isaaclab_newton/isaaclab_newton/renderers/newton_warp_renderer.py:6-35`()

---

## Visualizer System

The visualization subsystem processes rendered frames and provides various display and streaming options for inspecting simulation scenes in real time or in saved media.

### BaseVisualizer and Visualizer Selection

- Visualizers extend from a base interface (`BaseVisualizer`), configuring pipeline behaviors such as updating views, managing windows, composing overlays, or integrating with external tools.
- Visualizers are selectable via command-line options (`--viz`) or configuration files, enabling the user to choose from Kit Visualizers, Newton GL/RTX viewers, Rerun, and Viser platforms.

For comprehensive details on visualizer architecture, configuration nuances, and streaming capabilities, see [Visualizers (Kit, Newton GL/RTX, Rerun, Viser)](#5.2).

Sources: `source/isaaclab/isaaclab/renderers/base_renderer.py:40-52`()

---

## Video Recording and Media Capture

Isaac Lab incorporates a video recorder wrapper integrated with the renderer and visualizer pipelines to capture sequences of frames into common video formats.

- Recording is configurable to capture from multiple camera views within the simulation scene.
- Media generation tooling supports the creation of documentation materials and visualization artifacts directly from benchmark or demo runs.

See the child page [Video Recording and Media Capture](#5.3) for in-depth coverage of video recorder APIs and media management workflows.

Sources: `source/isaaclab/isaaclab/renderers/base_renderer.py:116-128`()

---

## Relationship between Renderers, Visualizers, and Cameras

To clarify the relationship between these components in Isaac Lab, the following diagram bridges natural language concepts to key code entities:

```mermaid
graph LR
    A["SimulationContext"] --> B["RenderContext"]
    B --> C["BaseRenderer"]
    C --> D["IsaacRtxRenderer"]
    C --> E["NewtonWarpRenderer"]

    A --> F["Camera"]
    F -->|supplies data to| C
    C -->|writes outputs| G["ProxyArray"]
    G --> H["BaseVisualizer"]
    
    H --> I["KitVisualizer"]
    H --> J["NewtonVisualizer"]
    H --> K["RerunVisualizer"]

    H -->|stream/record| L["VideoRecorder"]
    L --> M["Media files"]

    style A stroke-width:2px,stroke:#000000
```

- The **RenderContext** orchestrates renderer lifecycle and manages visual materials.
- Cameras supply pose and projection info to renderers via `CameraData`.
- Renderers produce image frames consumed by visualizers through `ProxyArray` bindings.
- Visualizers deliver real-time displays and streaming media.

Sources: `source/isaaclab/isaaclab/renderers/base_renderer.py:40-135`(), `source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer.py:168-173`()

---

## Rendering and Benchmarking in Isaac Lab

Isaac Lab provides specialized environments and scripts for benchmarking renderers against each other and physics backends.

- The benchmark environments animate articulated robot joints to stress-test renderers in a deterministic and reproducible manner.
- The `benchmark_renderer.py` script profiles renderer performance, coordinating physics stepping and rendering timing across multiple backend renderers (OVRTX, Newton Warp, Isaac RTX).

```mermaid
graph TB
    A["RenderBenchmarkEnv"] --> B["DirectRLEnv"]
    A --> C["AnimatingArticulations"]
    B --> D["RenderContext"]
    C --> D
    D --> E["benchmark_renderer.py"]
    E --> F["OVRTX / IsaacRtxRenderer / NewtonWarpRenderer"]
```

Sources: `source/isaaclab/isaaclab/renderers/base_renderer.py:40-75`()

---

## Summary and Child Pages

Rendering and visualization in Isaac Lab are modular, backend-agnostic, and tightly integrated with cameras and the scene graph. The **RenderContext** enables pluggable renderers with runtime orchestrated materials and clone contexts, while the visualizer system presents the rendered images through flexible viewers and streaming endpoints.

For detailed technical coverage, see the following child pages:

- **[Renderers (OVRTX, Isaac RTX, Newton Warp)](#5.1)** — In-depth explanation of the `BaseRenderer`, render context integration, and specifics for the OVRTX, Isaac RTX, and Newton Warp renderers. Includes tiled framebuffers and golden-image rendering tests.

- **[Visualizers (Kit, Newton GL/RTX, Rerun, Viser)](#5.2)** — Detailed coverage of the `BaseVisualizer`, configuration patterns, selection via the CLI, visualization markers, and streaming camera view implementations.

- **[Video Recording and Media Capture](#5.3)** — Explanation of video recorder wrappers, configuration options, camera view capture, renderer gallery tools, and media generation for documentation.

---

# Sources

- `source/isaaclab/isaaclab/renderers/base_renderer.py:40-135`()
- `source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer.py:168-173`()
- `source/isaaclab_newton/isaaclab_newton/renderers/newton_warp_renderer.py:6-35`()

---

# Page: Renderers (OVRTX, Isaac RTX, Newton Warp)

# Renderers (OVRTX, Isaac RTX, Newton Warp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/isaaclab/isaaclab/renderers/base_renderer.py](source/isaaclab/isaaclab/renderers/base_renderer.py)
- [source/isaaclab/isaaclab/renderers/renderer_cfg.py](source/isaaclab/isaaclab/renderers/renderer_cfg.py)
- [source/isaaclab/test/renderers/test_camera_output_contract.py](source/isaaclab/test/renderers/test_camera_output_contract.py)
- [source/isaaclab/test/sensors/test_first_frame_textured_rendering.py](source/isaaclab/test/sensors/test_first_frame_textured_rendering.py)
- [source/isaaclab_newton/isaaclab_newton/renderers/newton_warp_renderer.py](source/isaaclab_newton/isaaclab_newton/renderers/newton_warp_renderer.py)
- [source/isaaclab_newton/isaaclab_newton/renderers/newton_warp_renderer_cfg.py](source/isaaclab_newton/isaaclab_newton/renderers/newton_warp_renderer_cfg.py)
- [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer.py](source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer.py)
- [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer_cfg.py](source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer_cfg.py)
- [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer_kernels.py](source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer_kernels.py)
- [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_usd.py](source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_usd.py)
- [source/isaaclab_ov/isaaclab_ov/renderers/visual_materials.py](source/isaaclab_ov/isaaclab_ov/renderers/visual_materials.py)
- [source/isaaclab_ov/isaaclab_ov/stage.py](source/isaaclab_ov/isaaclab_ov/stage.py)
- [source/isaaclab_ov/test/test_ovrtx_clone_plan.py](source/isaaclab_ov/test/test_ovrtx_clone_plan.py)
- [source/isaaclab_ov/test/test_ovrtx_deformable_bindings.py](source/isaaclab_ov/test/test_ovrtx_deformable_bindings.py)
- [source/isaaclab_ov/test/test_ovrtx_renderer_contract.py](source/isaaclab_ov/test/test_ovrtx_renderer_contract.py)
- [source/isaaclab_ov/test/test_ovrtx_renderer_kernels.py](source/isaaclab_ov/test/test_ovrtx_renderer_kernels.py)
- [source/isaaclab_ov/test/test_ovrtx_usd.py](source/isaaclab_ov/test/test_ovrtx_usd.py)
- [source/isaaclab_ov/test/test_ovrtx_visual_material_sync.py](source/isaaclab_ov/test/test_ovrtx_visual_material_sync.py)
- [source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer.py](source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer.py)
- [source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer_cfg.py](source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer_cfg.py)
- [source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer_utils.py](source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer_utils.py)
- [source/isaaclab_physx/test/renderers/test_isaac_rtx_renderer_contract.py](source/isaaclab_physx/test/renderers/test_isaac_rtx_renderer_contract.py)
- [source/isaaclab_physx/test/renderers/test_isaac_rtx_renderer_utils.py](source/isaaclab_physx/test/renderers/test_isaac_rtx_renderer_utils.py)

</details>



This section details the three primary renderers integrated into Isaac Lab: the OVRTX renderer (`ovrtx_renderer.py`), the Isaac RTX renderer (`isaac_rtx_renderer.py`), and the Newton Warp renderer (`newton_warp_renderer.py`). These renderers serve diverse physics backends and utilize tiled camera framebuffers for efficient multi-environment rendering. We cover their core implementations, data flow linking physical simulation data to rendered outputs, configuration systems, USD render-product pipelines, and rendering tests.

---

## 1. BaseRenderer and RenderContext

The renderers in Isaac Lab inherit or relate conceptually to `BaseRenderer` [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer.py:70](), which offers a common interface and abstractions around rendering operations. They operate over instances of `RenderContext` [source/isaaclab_ov/test/test_ovrtx_renderer_contract.py:104]() that manage per-frame simulation state, camera specifications, and rendering outputs.

- `BaseRenderer`: Abstract renderer interface supporting creation of per-camera render data, managing camera binding, frame stepping, and output extraction.
- `RenderContext`: Supports multi-camera tiled rendering, maintaining information about camera configurations, outputs, and simulation linkage.

These base classes form a consistent API on which backends build their specific rendering pipelines, isolating simulation data formats (scene geometry, sensor poses) from rendering implementation details.

### Renderer to Code Entities Mapping

```mermaid
graph LR
    RendererSystem["IsaacLabRendererSystem"] --> OVRTX["OVRTXRenderer (ovrtx_renderer.py)"]
    RendererSystem --> IsaacRTX["IsaacRtxRenderer (isaac_rtx_renderer.py)"]
    RendererSystem --> NewtonWarp["NewtonWarpRenderer (newton_warp_renderer.py)"]
    
    OVRTX --> OVBackend["OVRTXBackend"]
    OVRTX --> OVCamData["OVRTXCameraRenderData"]
    OVRTX --> OVKernels["create_camera_transforms_kernel / extract_all_tiles_kernel (ovrtx_renderer_kernels.py)"]
    OVRTX --> OVUsd["build_render_product_as_string (ovrtx_usd.py)"]
    
    IsaacRTX --> IRTXData["IsaacRtxRenderData"]
    IsaacRTX --> IRTXUtils["isaac_rtx_renderer_utils.py"]
    IsaacRTX --> IRTXCfg["IsaacRtxRendererCfg (isaac_rtx_renderer_cfg.py)"]
    
    NewtonWarp --> NData["RenderData (newton_warp_renderer.py)"]
    NewtonWarp --> NCfg["NewtonWarpRendererCfg (newton_warp_renderer_cfg.py)"]
    NewtonWarp --> NSeg["NewtonSegmentationMapper"]
```

Sources:  
[source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer.py:70-116]()  
[source/isaaclab_ov/test/test_ovrtx_renderer_contract.py:100-115]()  
[source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer.py:112-168]()  
[source/isaaclab_newton/isaaclab_newton/renderers/newton_warp_renderer.py:71-125]()

---

## 2. OVRTX Renderer

### Overview

The OVRTX renderer is implemented in `ovrtx_renderer.py` [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer.py:6-20]() and is central to the `isaaclab_ov` backend. It leverages NVIDIA RTX hardware to produce high-fidelity ray-traced imagery for one or multiple environments tiled into shared framebuffers.

It integrates tightly with USD stages for scene description and employs a USD-based render product pipeline through render scopes and render vars. The renderer uses Warp GPU kernels for real-time GPU-side camera transform computation and extraction of tiled framebuffer contents.

### Data Flow

The OVRTX renderer receives scene data (camera poses, geometry points) through a backend-independent `SceneDataProvider` [source/isaaclab_ov/test/test_ovrtx_deformable_bindings.py:87]() and encodes this using bindings to native `ovrtx` renderer resources [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer.py:10-15](). Each frame:

1. Camera transforms are updated from Warp buffers using kernels (`create_camera_transforms_kernel`) [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer_kernels.py:38-47]().
2. The renderer steps, asynchronously or synchronously (depending on config) [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer_cfg.py:68-76]().
3. Render output tiles are extracted from the tiled framebuffer via GPU kernels (`extract_all_tiles_kernel`) [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer_kernels.py:50-87]().
4. The corresponding data types (e.g., RGB, depth, semantic maps) are decoded and optionally colorized (semantic and instance segmentation) [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer_cfg.py:105-131]().
5. Instance and semantic maps are decoded using utility functions, supporting ID-to-label mappings essential for annotated data generation [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_annotator_utils.py:77-83]().

### OVRTX Camera Rendering Pipeline

```mermaid
flowchart TB
    Input["SceneDataProvider"] -->|PointsAndTransforms| Renderer["OVRTXRenderer"]
    Renderer -->|WarpKernel| K1["create_camera_transforms_kernel"]
    Renderer -->|StepRender| Native["Renderer (ovrtx)"]
    Native -->|TiledFramebuffer| K2["extract_all_tiles_kernel (ovrtx_renderer_kernels.py)"]
    K2 -->|PerCameraTiles| CamData["OVRTXCameraRenderData"]
    CamData -->|ExtractAndColorize| Outputs["RenderBufferKind Outputs"]
```

### Key Classes and Functions

- `OVRTXRenderer` (`ovrtx_renderer.py`): Main renderer class managing USD render product, native renderer setup, geometry and transform bindings, and the GPU render pipeline.
- `OVRTXBackend` (`ovrtx_renderer.py`): Native rendering engine owner; manages the USD stage and maintains resources.
- `OVRTXCameraRenderData` (`ovrtx_renderer.py`): Holds per-camera render buffers and manages output extraction from tiled buffers [source/isaaclab_ov/test/test_ovrtx_renderer_contract.py:45-48]().
- `create_camera_transforms_kernel` (`ovrtx_renderer_kernels.py`): Warp kernel to convert camera position/quaternion data into transformation matrices [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer_kernels.py:38-47]().
- `extract_all_tiles_kernel` (`ovrtx_renderer_kernels.py`): Warp kernel to extract per-camera tiles from a shared tiled buffer [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer_kernels.py:50-87]().
- `build_render_product_as_string` (`ovrtx_usd.py`): Builds a full USD render product specification string for OVRTX rendering, including partition attributes and render var bindings [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_usd.py:143-158]().

### USD Render-Product Pipeline

OVRTX relies on USD to author render products that encapsulate a tiled render pipeline [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_usd.py:6-7]():

- Each camera corresponds to a render product with associated render vars representing outputs (color, depth, segmentation) [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_usd.py:27-47]().
- Render vars are keyed by source names and configured per the output types requested from the Isaac Lab camera configurations [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_usd.py:70-117]().
- Stage manipulation utilities create camera and render var prims, set attributes such as focal length and aperture, and build hierarchical partitions to isolate environment replicas and resources.

Sources:  
[source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer.py:1-183]()  
[source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer_kernels.py:38-115]()  
[source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_usd.py:1-158]()  
[source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer_cfg.py:46-147]()

---

## 3. Isaac RTX Renderer

### Overview

The Isaac RTX renderer (`isaac_rtx_renderer.py`) builds upon Omniverse Replicator's tiled camera capabilities to provide RTX path-tracing rendering integrated with the PhysX backend [source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer.py:6-7](). It features:

- Configurable "minimal" render modes in RTX that enable simple shading levels and shadows toggling [source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer.py:54-73]().
- Integration of ISP (image signal processing) pipelines via `isaaclab_ppisp` when configured [source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer.py:124-125]().
- Utilization of Hydra render products, representing tiled cameras in Omniverse [source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer.py:117]().

### Data Flow and Key Features

- Cameras and outputs are defined via `CameraRenderSpec` and tiled render products [source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer.py:118]().
- Rendering outputs include standard color images, albedo, normals, depth, and semantic segmentation, with support for high dynamic range (HDR) color [source/isaaclab_physx/test/renderers/test_isaac_rtx_renderer_contract.py:52-75]().
- Render product creation involves generating USD composition layers with the replicator API, injecting camera intrinsics, and configuring annotators for segmentation [source/isaaclab_physx/test/renderers/test_isaac_rtx_renderer_contract.py:118-126]().
- Warp kernels are used to update camera intrinsics and perform depth value clamping/replacement [source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer.py:19-32]().

### Key Classes and Methods

- `IsaacRtxRenderer` (`isaac_rtx_renderer.py`): Main rendering class controlling replicator tiled camera render products and outputs [source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer.py:168-173]().
- `IsaacRtxRenderData`: Represents data per camera render product including replicator outputs, annotators, and PPISP pipelines [source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer.py:113-129]().
- Utility functions for determinism and RTX engine setup (`isaac_rtx_renderer_utils.py`) [source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer.py:34-39]().
- Kernel `_write_camera_intrinsics` encodes camera intrinsic parameters into Fabric arrays consumed by render products [source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer.py:84-100]().

Sources:  
[source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer.py:1-173]()  
[source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer_utils.py:1-40]()  
[source/isaaclab_physx/isaaclab_physx/renderers/isaac_rtx_renderer_cfg.py:1-50]()  

---

## 4. Newton Warp Renderer

### Overview

The Newton Warp renderer (`newton_warp_renderer.py`) provides tiled rendering integration for the Newton physics backend using Warp to launch kernels and consume a native tiled camera sensor [source/isaaclab_newton/isaaclab_newton/renderers/newton_warp_renderer.py:6-7]().

### Data Flow

- Each Newton sensor produces tiled camera outputs for multiple environment instances [source/isaaclab_newton/isaaclab_newton/renderers/newton_warp_renderer.py:120-125]().
- Output buffers map raw Newton sensor outputs to Isaac Lab internal render buffer kinds [source/isaaclab_newton/isaaclab_newton/renderers/newton_warp_renderer.py:86-91]().
- Depth buffers are post-processed to replace background depth values and clamp infinite values [source/isaaclab_newton/isaaclab_newton/renderers/newton_warp_renderer.py:23]().
- Segmentation outputs are remapped from shape-index buffers to semantic and instance segmentation maps using a segmentation mapper class [source/isaaclab_newton/isaaclab_newton/renderers/newton_warp_renderer.py:82-85]().
- Warp kernels verify camera intrinsic consistency across tiled views and update camera rays from intrinsic matrices [source/isaaclab_newton/isaaclab_newton/renderers/newton_warp_renderer.py:50-70]().

### Key Classes and Structures

- `RenderData` (`newton_warp_renderer.py`): Encapsulates all outputs for a Newton Warp camera sensor, including images, depth, normals, shape indices, and segmentation maps [source/isaaclab_newton/isaaclab_newton/renderers/newton_warp_renderer.py:71-117]().
- `NewtonWarpRendererCfg`: Configuration class controlling Newton Warp rendering parameters [source/isaaclab_newton/isaaclab_newton/renderers/newton_warp_renderer.py:123]().
- Warp kernels:
  - `_check_shared_intrinsics`: Ensures all camera views share matching intrinsics [source/isaaclab_newton/isaaclab_newton/renderers/newton_warp_renderer.py:50-56]().
  - `_update_camera_rays`: Updates ray directions used for tiled rendering [source/isaaclab_newton/isaaclab_newton/renderers/newton_warp_renderer.py:59-70]().
- `NewtonSegmentationMapper` manages the mapping from Newton-generated shape indices to ID segmentation results [source/isaaclab_newton/isaaclab_newton/renderers/newton_warp_renderer.py:27]().

Sources:  
[source/isaaclab_newton/isaaclab_newton/renderers/newton_warp_renderer.py:1-152]()  
[source/isaaclab_newton/isaaclab_newton/renderers/newton_warp_renderer_cfg.py:1-20]()

---

## 5. Tiled Framebuffers and Multi-Environment Rendering

All three renderers exploit tiled framebuffers to efficiently render multiple environment instances using a single large output buffer subdivided into tiles. This design conserves GPU resources and maximizes throughput.

- The tiled framebuffer arranges camera images in a grid.
- Warp kernels (`extract_all_tiles_kernel` in OVRTX) extract per-camera image tiles to individual CPU or GPU buffers for consumption [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer_kernels.py:50-87]().
- Semantic and instance segmentation buffers are colorized via shared kernels (`generate_random_colors_from_ids_kernel`) to produce consistent color labels across renderers [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer_kernels.py:134-146]().
- This approach removes the overhead of creating separate render targets per environment, allowing batched rendering and consistent output formatting.

Sources:  
[source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer_kernels.py:50-146]()

---

## 6. Golden-Image Rendering Tests

Isaac Lab contains rendering tests housed in test suites across `isaaclab_ov` and `isaaclab_physx` [source/isaaclab_ov/test/test_ovrtx_renderer_contract.py:6-7](). These tests verify rendering correctness and consistency across renderers and backends.

### Test Features

- Tests capture baseline images ("golden images") for various environments, renderer combinations (OVRTX, Isaac RTX, Newton Warp), and output types (RGB, segmentation, depth) [source/isaaclab_ov/test/test_ovrtx_renderer_contract.py:141-171]().
- Comparisons use pixel-level thresholds and structural similarity index (SSIM) to detect regressions, accounting for renderer noise and platform differences.
- Different tolerance levels are applied per environment and data type; some outputs have specialized thresholds to handle anti-aliasing or shadow artifacts.
- Scaling-sensitive data types (like depth) use looser SSIM thresholds or are exempted.

### Summary Table: Renderers and Their Features

| Renderer       | Backend        | Scene Description         | Rendering API       | Tile Output Support | Supported Outputs                                           |
|----------------|----------------|---------------------------|---------------------|---------------------|-------------------------------------------------------------|
| OVRTX          | OV physics     | USD with OVStage (optional) | ovrtx C++ API & USD render products | Yes                 | RGB, RGBA, HDR, Albedo, Depth, Semantic, Instance Segmentation, Motion Vectors, Simple Shading |
| Isaac RTX      | PhysX Fabric   | USD with Omniverse Replicator | Replicator Hydra Texture | Yes                 | RGB, HDR, Albedo, Depth, Normals, Semantic, Simple Shading (varies with Isaac Sim version)     |
| Newton Warp    | Newton solver  | Newton Native Scene       | Newton native TiledCamera | Yes                 | RGB, HDR, Albedo, Depth, Semantic, Instance Segmentation, Normals                              |

Sources:  
[source/isaaclab_ov/test/test_ovrtx_renderer_contract.py:1-171]()  
[source/isaaclab_physx/test/renderers/test_isaac_rtx_renderer_contract.py:1-76]()

---

# Page: Visualizers (Kit, Newton GL/RTX, Rerun, Viser)

# Visualizers (Kit, Newton GL/RTX, Rerun, Viser)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/lab/isaaclab.sim.utils.rst](docs/source/api/lab/isaaclab.sim.utils.rst)
- [source/isaaclab/isaaclab/markers/visualization_markers.py](source/isaaclab/isaaclab/markers/visualization_markers.py)
- [source/isaaclab/isaaclab/scene_data/scene_data_provider.py](source/isaaclab/isaaclab/scene_data/scene_data_provider.py)
- [source/isaaclab/isaaclab/sim/spawners/lights/lights.py](source/isaaclab/isaaclab/sim/spawners/lights/lights.py)
- [source/isaaclab/isaaclab/sim/spawners/materials/visual_materials.py](source/isaaclab/isaaclab/sim/spawners/materials/visual_materials.py)
- [source/isaaclab/isaaclab/sim/spawners/materials/visual_materials_cfg.py](source/isaaclab/isaaclab/sim/spawners/materials/visual_materials_cfg.py)
- [source/isaaclab/isaaclab/sim/spawners/sensors/sensors.py](source/isaaclab/isaaclab/sim/spawners/sensors/sensors.py)
- [source/isaaclab/isaaclab/sim/spawners/wrappers/wrappers.py](source/isaaclab/isaaclab/sim/spawners/wrappers/wrappers.py)
- [source/isaaclab/isaaclab/sim/utils/__init__.py](source/isaaclab/isaaclab/sim/utils/__init__.py)
- [source/isaaclab/isaaclab/visualizers/base_visualizer.py](source/isaaclab/isaaclab/visualizers/base_visualizer.py)
- [source/isaaclab/isaaclab/visualizers/visualizer_cfg.py](source/isaaclab/isaaclab/visualizers/visualizer_cfg.py)
- [source/isaaclab/test/markers/test_visualization_markers.py](source/isaaclab/test/markers/test_visualization_markers.py)
- [source/isaaclab/test/scene_data/test_scene_data_transforms.py](source/isaaclab/test/scene_data/test_scene_data_transforms.py)
- [source/isaaclab/test/sim/test_simulation_context_visualizers.py](source/isaaclab/test/sim/test_simulation_context_visualizers.py)
- [source/isaaclab/test/sim/test_visual_materials_kitless.py](source/isaaclab/test/sim/test_visual_materials_kitless.py)
- [source/isaaclab/test/visualizers/test_visualizer.py](source/isaaclab/test/visualizers/test_visualizer.py)
- [source/isaaclab_visualizers/isaaclab_visualizers/kit/kit_visualization_markers.py](source/isaaclab_visualizers/isaaclab_visualizers/kit/kit_visualization_markers.py)
- [source/isaaclab_visualizers/isaaclab_visualizers/kit/kit_visualizer.py](source/isaaclab_visualizers/isaaclab_visualizers/kit/kit_visualizer.py)
- [source/isaaclab_visualizers/isaaclab_visualizers/newton/newton_visualization_markers.py](source/isaaclab_visualizers/isaaclab_visualizers/newton/newton_visualization_markers.py)
- [source/isaaclab_visualizers/isaaclab_visualizers/newton/newton_visualizer.py](source/isaaclab_visualizers/isaaclab_visualizers/newton/newton_visualizer.py)
- [source/isaaclab_visualizers/isaaclab_visualizers/newton/newton_visualizer_cfg.py](source/isaaclab_visualizers/isaaclab_visualizers/newton/newton_visualizer_cfg.py)
- [source/isaaclab_visualizers/isaaclab_visualizers/rerun/rerun_visualizer.py](source/isaaclab_visualizers/isaaclab_visualizers/rerun/rerun_visualizer.py)
- [source/isaaclab_visualizers/isaaclab_visualizers/rerun/rerun_visualizer_cfg.py](source/isaaclab_visualizers/isaaclab_visualizers/rerun/rerun_visualizer_cfg.py)
- [source/isaaclab_visualizers/isaaclab_visualizers/viser/viser_visualizer.py](source/isaaclab_visualizers/isaaclab_visualizers/viser/viser_visualizer.py)
- [source/isaaclab_visualizers/isaaclab_visualizers/viser/viser_visualizer_cfg.py](source/isaaclab_visualizers/isaaclab_visualizers/viser/viser_visualizer_cfg.py)
- [source/isaaclab_visualizers/test/test_kit_visualizer_scene_partitioning.py](source/isaaclab_visualizers/test/test_kit_visualizer_scene_partitioning.py)
- [source/isaaclab_visualizers/test/test_newton_adapter.py](source/isaaclab_visualizers/test/test_newton_adapter.py)
- [source/isaaclab_visualizers/test/test_newton_gl_dynamic_mesh.py](source/isaaclab_visualizers/test/test_newton_gl_dynamic_mesh.py)
- [source/isaaclab_visualizers/test/test_newton_visualizer_viewer_release.py](source/isaaclab_visualizers/test/test_newton_visualizer_viewer_release.py)

</details>



This page explains the visualization subsystem within Isaac Lab, focusing on the architecture and implementation of the pluggable visualizer backends: Kit, Newton GL, Newton RTX, Rerun, and Viser. We cover the base visualizer abstraction, configuration patterns, command-line selection via `--viz`, visualization markers across backends, and the streaming of camera views for real-time scene observation.

---

## 1. Overview and Base Visualizer (`BaseVisualizer`)

All visualizers inherit from the abstract base class `BaseVisualizer`, which defines the standard lifecycle and core integration hooks for rendering and scene interaction `[source/isaaclab/isaaclab/visualizers/base_visualizer.py:47-51]()`. 

The lifecycle follows a strict sequence:
1. `__init__(cfg)`: Validates configuration inputs and initializes internal state buffers `[source/isaaclab/isaaclab/visualizers/base_visualizer.py:53-76]()`.
2. `initialize(sim, cameras)`: Binds the simulation context, resolves visible environment subsets (`_env_ids`), and registers image views or sensor streams `[source/isaaclab/isaaclab/visualizers/base_visualizer.py:86-141]().`
3. `step(dt)`: Abstract method called every simulation tick to update graphics, read framebuffers, or flush network logs `[source/isaaclab/isaaclab/visualizers/base_visualizer.py:154-161]()`.
4. `close()`: Releases borrowed scene references, unhooks event sources, and destroys native or network window resources `[source/isaaclab/isaaclab/visualizers/base_visualizer.py:163-166]()`.

Sources: `[source/isaaclab/isaaclab/visualizers/base_visualizer.py:47-166]()`

---

## 2. Visualizer Configuration and Selection (`--viz`)

Visualizers are configured using data classes defined in `visualizer_cfg.py`. The primary configuration class `VisualizerCfg` aggregates window settings, headless modes, camera lists, and backend specifications `[source/isaaclab/isaaclab/visualizers/visualizer_cfg.py:145-167]()`.

Built-in visualizer identifiers recognized by the framework are defined in `VISUALIZER_TYPES` (`kit`, `newton_gl`, `newton_rtx`, `rerun`, `viser`), with legacy aliases mapped via `VISUALIZER_ALIASES` (`newton` mapping to `newton_gl`) `[source/isaaclab/isaaclab/visualizers/visualizer_cfg.py:22-28]()`.

Users specify active visualizers at runtime using the `--viz` or `--visualizer` CLI argument (e.g., `--viz kit,newton_gl`). These inputs are parsed and normalized to instantiate the corresponding backend configuration objects.

```mermaid
graph TD
    A["CLIArgument--viz"] --> B["parse_visualizer_csv"]
    B --> C["resolve_visualizer_cfgs"]
    C --> D["KitBackendCfg"]
    C --> E["NewtonGLBackendCfg"]
    C --> F["NewtonRTXBackendCfg"]
    C --> G["RerunBackendCfg"]
    C --> H["ViserBackendCfg"]

    D --> I["KitVisualizer"]
    E --> J["NewtonGLVisualizer"]
    F --> K["NewtonRTXVisualizer"]
    G --> L["RerunVisualizer"]
    H --> M["ViserVisualizer"]
```

Sources: `[source/isaaclab/isaaclab/visualizers/visualizer_cfg.py:22-167]()`

---

## 3. Visualizer Implementations and Data Flow

Isaac Lab provides dedicated backends tailored to different rendering and streaming targets:

### Kit Visualizer (`KitVisualizer`)
- Integrates with the NVIDIA Isaac Sim Kit viewport `[source/isaaclab_visualizers/isaaclab_visualizers/kit/kit_visualizer.py:47-49]()`.
- Utilizes `FabricVisualMaterialWriter` for direct material channel updates through Fabric `[source/isaaclab_visualizers/isaaclab_visualizers/kit/kit_visualizer.py:92-96]()`.
- Manages viewport cameras, environment visibility masking, and interactive scene origins `[source/isaaclab_visualizers/isaaclab_visualizers/kit/kit_visualizer.py:61-88]()`.

### Newton GL and RTX Visualizers (`NewtonGLVisualizer`, `NewtonRTXVisualizer`)
- Wraps Newton's OpenGL (`ViewerGL`) or RTX presentation wrappers `[source/isaaclab_visualizers/isaaclab_visualizers/newton/newton_visualizer.py:95-104]()`.
- Renders debug overlays for joints, contacts, collision meshes, springs, and center-of-mass axes `[source/isaaclab_visualizers/isaaclab_visualizers/newton/newton_visualizer_cfg.py:29-52]()`.
- Provides ImGui control panels for training control, playback pausing, and step debugging `[source/isaaclab_visualizers/isaaclab_visualizers/newton/newton_visualizer.py:134-166]()`.

### Rerun Visualizer (`RerunVisualizer`)
- Wraps Newton's `ViewerRerun` interface `[source/isaaclab_visualizers/isaaclab_visualizers/rerun/rerun_visualizer.py:49-51]()`.
- Streams scene geometry, transforms, and time-series plots to the Rerun web viewer `[source/isaaclab_visualizers/isaaclab_visualizers/rerun/rerun_visualizer.py:83-109]()`.
- Manages blueprint generation to combine 3D spatial views with time-series panels `[source/isaaclab_visualizers/isaaclab_visualizers/rerun/rerun_visualizer.py:83-108]()`.

### Viser Visualizer (`ViserVisualizer`)
- Delivers real-time web-based visualization using the Viser streaming architecture.
- Operates headlessly by default, avoiding automatic browser launching unless requested.

Sources: `[source/isaaclab_visualizers/isaaclab_visualizers/kit/kit_visualizer.py:47-166]()`, `[source/isaaclab_visualizers/isaaclab_visualizers/newton/newton_visualizer.py:95-170]()`, `[source/isaaclab_visualizers/isaaclab_visualizers/rerun/rerun_visualizer.py:49-109]()`

---

## 4. Visualization Markers

The `VisualizationMarkers` class serves as a backend-agnostic facade for coordinating geometric primitive groups (spheres, cuboids, arrows, frames) across all active visualizer backends `[source/isaaclab/isaaclab/markers/visualization_markers.py:6-30]().`

```mermaid
graph TD
    A["VisualizationMarkers"] --> B["NewtonVisualizationMarkers"]
    A --> C["Kit Visualization Prims"]
    A --> D["Rerun/Viser Loggers"]

    subgraph MarkerWorkflow
        E["visualize"] --> A
        A -->|updates tensors| B
        B -->|renders overlays| F["ViewerBase"]
    end
```

### Key Functions and Classes
- `VisualizationMarkers`: Parses `VisualizationMarkersCfg`, manages prototype indices, and broadcasts tensor updates for translations, orientations, scales, and marker choices `[source/isaaclab/isaaclab/markers/visualization_markers.py:98-150]()`.
- `NewtonVisualizationMarkers`: Implements Newton-family backend rendering by mapping batched environment tensors into viewer geometry logs or overlays `[source/isaaclab_visualizers/isaaclab_visualizers/newton/newton_visualization_markers.py:63-127]()`.

Sources: `[source/isaaclab/isaaclab/markers/visualization_markers.py:29-151]().`, `[source/isaaclab_visualizers/isaaclab_visualizers/newton/newton_visualization_markers.py:63-127]()`

---

## 5. Streaming Camera Views

Visualizers support streaming live camera frames from simulated environments to dedicated window panels, textures, or network streams:
- **ImageView Integration:** `ImageView` and `ImageViewCfg` manage image selections from scene sensors or perspective cameras `[source/isaaclab/isaaclab/visualizers/visualizer_cfg.py:59-79]()`.
- **Tiled Rendering:** `render_tiled_rgba_array()` and `render_tiled_rgb_array()` fetch shared GPU/CPU frame buffers for multi-environment grid observation `[source/isaaclab/isaaclab/visualizers/base_visualizer.py:142-153]()`.
- **Streaming View Config:** Configured via `streaming_view=True` and `streaming_gt_types`, allowing selection of depth, normals, segmentation, or RGB channels `[source/isaaclab/isaaclab/visualizers/base_visualizer.py:117-141]()`.

Sources: `[source/isaaclab/isaaclab/visualizers/base_visualizer.py:110-153]()`, `[source/isaaclab/isaaclab/visualizers/visualizer_cfg.py:59-79]()`

---

# Page: Video Recording and Media Capture

# Video Recording and Media Capture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/css/custom.css](docs/source/_static/css/custom.css)
- [docs/source/concepts/_renderer_gallery.rst](docs/source/concepts/_renderer_gallery.rst)
- [docs/source/concepts/renderers.rst](docs/source/concepts/renderers.rst)
- [docs/source/experimental-features/rlinf_vla_posttraining.rst](docs/source/experimental-features/rlinf_vla_posttraining.rst)
- [docs/source/how-to/record_video.rst](docs/source/how-to/record_video.rst)
- [docs/source/policy_deployment/03_compass_with_NuRec/compass_navigation_policy_with_NuRec.rst](docs/source/policy_deployment/03_compass_with_NuRec/compass_navigation_policy_with_NuRec.rst)
- [source/isaaclab/isaaclab/envs/ui/viewport_camera_controller.py](source/isaaclab/isaaclab/envs/ui/viewport_camera_controller.py)
- [source/isaaclab/isaaclab/envs/utils/video_recorder.py](source/isaaclab/isaaclab/envs/utils/video_recorder.py)
- [source/isaaclab/isaaclab/envs/utils/video_recorder_cfg.py](source/isaaclab/isaaclab/envs/utils/video_recorder_cfg.py)
- [source/isaaclab/test/envs/test_video_recorder.py](source/isaaclab/test/envs/test_video_recorder.py)
- [source/isaaclab_contrib/isaaclab_contrib/rl/rlinf/extension.py](source/isaaclab_contrib/isaaclab_contrib/rl/rlinf/extension.py)
- [source/isaaclab_contrib/test/rl/test_rlinf_extension.py](source/isaaclab_contrib/test/rl/test_rlinf_extension.py)
- [source/isaaclab_rl/test/test_apply_video_recording.py](source/isaaclab_rl/test/test_apply_video_recording.py)
- [source/isaaclab_tasks/test/core/test_franka_cable_partition_bounds.py](source/isaaclab_tasks/test/core/test_franka_cable_partition_bounds.py)
- [source/isaaclab_tasks/test/core/test_video_recording.py](source/isaaclab_tasks/test/core/test_video_recording.py)

</details>



## Purpose and Scope

This section details the video recording and media capture subsystems of Isaac Lab. These utilities enable step-driven video recording from visualizers or scene sensors, management of camera views for streaming and recording, tooling for capturing renderer gallery images, and automated generation of media assets for documentation. The implementation integrates tightly with the environment stepping lifecycle, the visualizer framework, and the rendering pipeline to provide flexible, configurable video capture suited for development, debugging, visualization, and presentation of simulation results.

Sources:
- `source/isaaclab/isaaclab/envs/utils/video_recorder.py:6-11` [source/isaaclab/isaaclab/envs/utils/video_recorder.py:6-11]()
- `source/isaaclab/isaaclab/envs/utils/video_recorder_cfg.py:6-6` [source/isaaclab/isaaclab/envs/utils/video_recorder_cfg.py:6-6]()

---

## 1. Video Recorder: Step-Driven Video Capture Wrapper

Isaac Lab employs a step-synchronized video recording system encapsulated in the `VideoRecorder` class. Unlike render-loop-driven capture, frames are recorded as part of environment `step()` calls. This design ensures recorded video aligns precisely with environment state updates, which is crucial for reproducibility and agent playback.

### Key Features and Implementation

- **Source abstraction:** Frames can be captured from a visualizer or a scene camera sensor defined by the `source` string or an `ImageViewCfg` object (e.g., `"viz:kit"`, `"sensor:wrist_camera:depth"`). Defined in `VideoRecorderCfg` [source/isaaclab/isaaclab/envs/utils/video_recorder_cfg.py:58-97]().
- **Frame capture control:** Capture starts after a configurable step offset (`step_offset`) and proceeds in clips of configurable frame count (`video_length`) and interval between clips (`video_interval`).
- **Frame stride:** Supports sub-sampling via `frame_stride` by capturing every Nth step to reduce data volume while keeping timeline metrics consistent [source/isaaclab/isaaclab/envs/utils/video_recorder_cfg.py:114-137]().
- **Automatic output directory and filename prefix management:** Manages distinct streams and clip rotations via `_clip_path()` and `_existing_clip_indices()` [source/isaaclab/isaaclab/envs/utils/video_recorder_cfg.py:139-140]().

The `VideoRecorder` binds its capture function during initialization based on whether the source is a scene sensor or an active visualizer [source/isaaclab/isaaclab/envs/utils/video_recorder.py:40-74](). On each environment step (`VideoRecorder.step()`), internal counters advance, skipping steps prior to `step_offset`, determining clip boundaries, capturing frames when aligned with `frame_stride`, and writing out finalized MP4 clips using `moviepy`'s `ImageSequenceClip` [source/isaaclab/isaaclab/envs/utils/video_recorder.py:82-148]().

### Mermaid Diagram: Video Recording System Components and Data Flow

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
    EnvStep["Environment Step Method"]
    VideoConfig["Video Recording Configuration"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    VR["VideoRecorder (video_recorder.py)"]
    Cfg["VideoRecorderCfg (video_recorder_cfg.py)"]
    Parser["parse_video_source (video_recorder_cfg.py)"]
    Buffer["Frame Buffer List"]
    Writer["MoviePy ImageSequenceClip"]
    end

    EnvStep --> VR
    VideoConfig --> Cfg
    VR -- "Calls" --> Parser
    Parser --> Cfg
    VR --> Buffer
    Buffer --> Writer
```

Sources:
- `source/isaaclab/isaaclab/envs/utils/video_recorder.py:28-164` [source/isaaclab/isaaclab/envs/utils/video_recorder.py:28-164]()
- `source/isaaclab/isaaclab/envs/utils/video_recorder_cfg.py:22-140` [source/isaaclab/isaaclab/envs/utils/video_recorder_cfg.py:22-140]()

---

## 2. Source Grammar and Configuration

The video recording configuration relies on a robust string grammar parsed by `parse_video_source` [source/isaaclab/isaaclab/envs/utils/video_recorder_cfg.py:22-55](). Fields are colon-separated following the format `"<kind>:<type>:<sub>"`.

### Source String Variants

| Source string grammar | Description / Target |
|-----------------------|----------------------|
| `"viz"` | First capture-capable visualizer selected by `--viz`, or a fallback headless Newton GL visualizer [source/isaaclab/isaaclab/envs/utils/video_recorder_cfg.py:71-72]() |
| `"viz:<type>"` | Specific visualizer (`kit`, `newton_gl`, or `newton_rtx`) [source/isaaclab/isaaclab/envs/utils/video_recorder_cfg.py:73-74]() |
| `"viz:<type>:streaming_view"` | Streaming camera panel of the visualizer (requires `streaming_view=True`) [source/isaaclab/isaaclab/envs/utils/video_recorder_cfg.py:75-76]() |
| `"sensor:<name>"` | Scene sensor RGB channel (default); no visualizer added [source/isaaclab/isaaclab/envs/utils/video_recorder_cfg.py:77-77]() |
| `"sensor:<name>:<channel>"` | Scene sensor channel (`rgb`, `depth`, `segmentation`, or `normals`) [source/isaaclab/isaaclab/envs/utils/video_recorder_cfg.py:78-79]() |

The visualizer types supporting capture (`CAPTURE_VISUALIZER_TYPES`) are limited to `kit`, `newton_gl`, and `newton_rtx`; streaming-only visualizers like `rerun` and `viser` cannot be direct capture sources [source/isaaclab/isaaclab/envs/utils/video_recorder_cfg.py:15-16]().

Sources:
- `source/isaaclab/isaaclab/envs/utils/video_recorder_cfg.py:15-80` [source/isaaclab/isaaclab/envs/utils/video_recorder_cfg.py:15-80]()

---

## 3. Renderer Gallery Capture Tooling

Isaac Lab supports capturing gallery images and media frames across pluggable rendering backends as part of media generation and documentation asset creation [docs/source/concepts/renderers.rst:1-10]() :

- **Newton Warp Renderer:** Lightweight ray tracer included in the base install, generating RGB, albedo, depth, normals, and semantic segmentation [docs/source/concepts/renderers.rst:88-91]().
- **OVRTX Renderer:** Kit-less RTX path-traced renderer providing high-fidelity visual outputs, motion vectors, and semantic labeling via the `isaaclab_ov` extension [docs/source/concepts/renderers.rst:95-103]().
- **Isaac RTX Renderer (Legacy):** Omniverse RTX rendering pipeline running inside Isaac Sim for workflows requiring an active Kit process [docs/source/concepts/renderers.rst:105-112]().

Renderers expose render products and framebuffer configurations that integrate directly with camera sensors and video recording wrappers to export frames [docs/source/concepts/renderers.rst:7-10]().

Sources:
- `docs/source/concepts/renderers.rst:1-112` [docs/source/concepts/renderers.rst:1-112]()

---

## 4. Documentation Media Generation and Testing

The video recording framework is thoroughly validated through unit and end-to-end integration test suites:
- **`test_video_recorder.py`:** Pure-Python unit tests utilizing mocks to verify configuration validation, clip schedules, file index parsing, and `parse_video_source` grammar parsing without requiring an active simulation context [source/isaaclab/test/test_video_recorder.py:6-25]().
- **`test_video_recording.py`:** Simulation integration tests that step environments (such as cartpole) with attached `VideoRecorderCfg` instances, writing actual MP4 files and asserting frame non-blackness and temporal motion variance [source/isaaclab_tasks/test/core/test_video_recording.py:6-10]() [source/isaaclab_tasks/test/core/test_video_recording.py:137-155]().

### Mermaid Diagram: Testing and Capture Validation Flow

```mermaid
flowchart TD
    subgraph NaturalLanguageSpaceTwo["Natural Language Space"]
    TestScenario["Simulation Test Scenario"]
    AssertionCheck["Frame Content and Motion Assertions"]
    end

    subgraph CodeEntitySpaceTwo["Code Entity Space"]
    SimLaunch["launch_test_simulation (test_video_recording.py)"]
    Recorder["VideoRecorder (video_recorder.py)"]
    MoviePyClip["VideoFileClip Reader"]
    end

    TestScenario --> SimLaunch
    SimLaunch --> Recorder
    Recorder --> MoviePyClip
    MoviePyClip --> AssertionCheck
```

Sources:
- `source/isaaclab/test/test_video_recorder.py:1-125` [source/isaaclab/test/test_video_recorder.py:1-125]()
- `source/isaaclab_tasks/test/core/test_video_recording.py:1-155` [source/isaaclab_tasks/test/core/test_video_recording.py:1-155]()

---

# Page: Environment System

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/isaaclab/isaaclab/envs/direct_marl_env.py](source/isaaclab/isaaclab/envs/direct_marl_env.py)
- [source/isaaclab/isaaclab/envs/direct_marl_env_cfg.py](source/isaaclab/isaaclab/envs/direct_marl_env_cfg.py)
- [source/isaaclab/isaaclab/envs/direct_rl_env.py](source/isaaclab/isaaclab/envs/direct_rl_env.py)
- [source/isaaclab/isaaclab/envs/direct_rl_env_cfg.py](source/isaaclab/isaaclab/envs/direct_rl_env_cfg.py)
- [source/isaaclab/isaaclab/envs/manager_based_env.py](source/isaaclab/isaaclab/envs/manager_based_env.py)
- [source/isaaclab/isaaclab/envs/manager_based_env_cfg.py](source/isaaclab/isaaclab/envs/manager_based_env_cfg.py)
- [source/isaaclab/isaaclab/envs/manager_based_rl_env.py](source/isaaclab/isaaclab/envs/manager_based_rl_env.py)
- [source/isaaclab/isaaclab/envs/manager_based_rl_env_cfg.py](source/isaaclab/isaaclab/envs/manager_based_rl_env_cfg.py)
- [source/isaaclab/isaaclab/envs/mdp/commands/pose_2d_command.py](source/isaaclab/isaaclab/envs/mdp/commands/pose_2d_command.py)
- [source/isaaclab/isaaclab/envs/mdp/commands/pose_command.py](source/isaaclab/isaaclab/envs/mdp/commands/pose_command.py)
- [source/isaaclab/isaaclab/envs/mdp/commands/velocity_command.py](source/isaaclab/isaaclab/envs/mdp/commands/velocity_command.py)

</details>



## Purpose and Scope

The Environment System is the primary interface for constructing robotics simulation tasks in Isaac Lab, abstracting over the complexities of physics simulation, rendering, and asset management. It organises the Markov Decision Process (MDP) components—observations, actions, rewards, terminations, events, and commands—into modular managers or direct environment implementations. This system supports both single-agent and multi-agent paradigms, with varying levels of complexity and performance trade-offs.

This page provides a high-level overview of the environment abstractions, the manager design pattern, and task configuration. For in-depth coverage of each topic, refer to the respective child pages.

---

## Environment Architecture Overview

Isaac Lab supports three primary environment workflows reflecting different design philosophies and use cases:

- **ManagerBasedRLEnv**: The primary, compositional MDP environment that employs a comprehensive manager system for modular control of observations, actions, rewards, terminations, events, commands, and recording [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:25-53]().

- **DirectRLEnv**: A streamlined, performance-optimized single-agent environment that implements MDP logic directly in the environment class, reducing overhead at the cost of manager flexibility [source/isaaclab/isaaclab/envs/direct_rl_env.py:37-60]().

- **DirectMARLEnv**: A multi-agent environment following the PettingZoo Parallel API style for handling multiple interacting agents in vectorized simulations [source/isaaclab/isaaclab/envs/direct_marl_env.py:36-56]().

Each of these environment types supports vectorized execution with multiple parallel sub-environments, catering to scalable training and evaluation.

### System and Code Entity Mapping

```mermaid
graph TB
    subgraph "Environment Base Classes"
        ManagerBasedRLEnv["ManagerBasedRLEnv<br/>(manager_based_rl_env.py:25-53)"]
        DirectRLEnv["DirectRLEnv<br/>(direct_rl_env.py:37-60)"]
        DirectMARLEnv["DirectMARLEnv<br/>(direct_marl_env.py:36-56)"]
    end
    
    subgraph "Configuration Layer (MDP Term Configs)"
        ManagerBasedRLEnvCfg["ManagerBasedRLEnvCfg<br/>(manager_based_rl_env_cfg.py:15-121)"]
        ActionsCfg["ActionsCfg"]
        ObservationsCfg["ObservationsCfg"]
        RewardsCfg["RewardsCfg"]
        TerminationsCfg["TerminationsCfg"]
        EventsCfg["EventsCfg"]
        CommandsCfg["CommandsCfg"]
        RecorderCfg["RecorderCfg"]
    end
    
    subgraph "Manager System (Runtime Controllers)"
        ActionManager["ActionManager"]
        ObservationManager["ObservationManager"]
        RewardManager["RewardManager"]
        TerminationManager["TerminationManager"]
        EventManager["EventManager"]
        CommandManager["CommandManager"]
        RecorderManager["RecorderManager"]
    end
    
    subgraph "Gymnasium Registration"
        GymRegistry["gym.register()"]
        TaskIDs["'Isaac-Stack-Cube-Franka-v0'<br/>'Isaac-Reach-UR10e-v0'"]
    end
    
    ManagerBasedRLEnvCfg --> ManagerBasedRLEnv
    ActionsCfg --> ActionManager
    ObservationsCfg --> ObservationManager
    RewardsCfg --> RewardManager
    TerminationsCfg --> TerminationManager
    EventsCfg --> EventManager
    CommandsCfg --> CommandManager
    RecorderCfg --> RecorderManager
    
    ActionManager --> ManagerBasedRLEnv
    ObservationManager --> ManagerBasedRLEnv
    RewardManager --> ManagerBasedRLEnv
    TerminationManager --> ManagerBasedRLEnv
    EventManager --> ManagerBasedRLEnv
    CommandManager --> ManagerBasedRLEnv
    RecorderManager --> ManagerBasedRLEnv
    
    ManagerBasedRLEnv --> GymRegistry
    DirectRLEnv --> GymRegistry
    DirectMARLEnv --> GymRegistry
    GymRegistry --> TaskIDs
```

**Sources:**
- [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:25-53]()
- [source/isaaclab/isaaclab/envs/direct_rl_env.py:37-60]()
- [source/isaaclab/isaaclab/envs/direct_marl_env.py:36-56]()
- [source/isaaclab/isaaclab/envs/manager_based_rl_env_cfg.py:15-120]()

---

## Environment Types and Design Patterns

### ManagerBasedRLEnv: Compositional MDP with Managers

The `ManagerBasedRLEnv` builds atop `ManagerBasedEnv` and integrates the Gymnasium `Env` interface. It leverages specialized managers for each MDP component, allowing modular extension and detailed control [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:25-53]():

| Manager             | Purpose                                                    | Implementation Reference                               |
|---------------------|------------------------------------------------------------|--------------------------------------------------------|
| **ActionManager**    | Converts raw policy actions into executable simulation commands | `ActionManager` [source/isaaclab/isaaclab/envs/manager_based_env.py:36-76]() |
| **ObservationManager**| Collects observations from sensors and state variables     | `ObservationManager` [source/isaaclab/isaaclab/envs/manager_based_env.py:36-76]() |
| **RewardManager**    | Computes scalar reward signals combining weighted terms     | `RewardManager` [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:111-131]() |
| **TerminationManager**| Determines episode end based on term conditions            | `TerminationManager` [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:111-131]() |
| **EventManager**     | Executes domain randomization and other event-triggered behaviors | `EventManager` [source/isaaclab/isaaclab/envs/manager_based_env.py:36-76]() |
| **CommandManager**   | Generates command goals (e.g., velocity or pose targets)    | `CommandManager` [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:111-131]() |
| **RecorderManager**  | Records episode data for off-policy learning or evaluation  | `RecorderManager` [source/isaaclab/isaaclab/envs/manager_based_env.py:36-76]() |

This design promotes flexibility, extensibility, and clear separation of concerns for complex robotic tasks.

For detailed design comparisons, see [Environment Types and Design Patterns](#6.1).

**Sources:**
- [source/isaaclab/isaaclab/envs/manager_based_env.py:36-76]()
- [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:25-53,111-131]()

### DirectRLEnv: Performance-Optimized Single Agent

`DirectRLEnv` eschews the manager system in favor of embedding MDP logic directly inside its class implementation [source/isaaclab/isaaclab/envs/direct_rl_env.py:37-60](). This reduces abstraction overhead and can improve performance for simpler or highly specialized tasks. It supports vectorized environments and integrates an `EventManager` for domain randomization and event handling when configured [source/isaaclab/isaaclab/envs/direct_rl_env.py:150-160]().

For more on this pattern, see [Environment Types and Design Patterns](#6.1).

**Sources:**
- [source/isaaclab/isaaclab/envs/direct_rl_env.py:37-60,150-160]()

### DirectMARLEnv: Multi-Agent RL Environments

`DirectMARLEnv` extends the direct workflow for multi-agent reinforcement learning, inspired by the PettingZoo Parallel API [source/isaaclab/isaaclab/envs/direct_marl_env.py:36-56](). It handles multiple agents in vectorized environments, with per-agent observation and action spaces and step semantics suitable for cooperative or competitive multi-agent tasks [source/isaaclab/isaaclab/envs/direct_marl_env.py:110-140]().

See [Environment Types and Design Patterns](#6.1) for detailed coverage.

**Sources:**
- [source/isaaclab/isaaclab/envs/direct_marl_env.py:36-56,110-140]()

---

## Manager System Architecture

The core idea behind the manager-based workflow is to represent each part of the MDP as a manager class, each of which handles a collection of "terms" that compute specific quantities. This approach allows for modular assembling of behaviors and easy customization.

### Manager Initialization and Configuration

`ManagerBasedRLEnv` invokes `load_managers()` during initialization to set up:
- `CommandManager` [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:114-116]()
- `ActionManager` and `ObservationManager` via parent setup [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:118-119]()
- `TerminationManager` [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:122-124]()
- `RewardManager` [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:125-127]()
- `CurriculumManager` [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:128-130]()
- `EventManager` [source/isaaclab/isaaclab/envs/manager_based_env.py:156-159]()

Each manager receives a configuration object describing which terms to load and how to parameterize them.

### Associating Config Classes to Managers

```mermaid
graph LR
    subgraph "MDP Term Configurations (isaaclab.managers)"
        ActionTermCfg["ActionTermCfg"]
        ObservationTermCfg["ObservationTermCfg"]
        RewardTermCfg["RewardTermCfg"]
        TerminationTermCfg["TerminationTermCfg"]
        EventTermCfg["EventTermCfg"]
        RecorderTermCfg["RecorderTermCfg"]
    end

    subgraph "Runtime Managers (isaaclab.managers)"
        ActionManager["ActionManager"]
        ObservationManager["ObservationManager"]
        RewardManager["RewardManager"]
        TerminationManager["TerminationManager"]
        EventManager["EventManager"]
        RecorderManager["RecorderManager"]
    end

    ActionTermCfg -.-> ActionManager
    ObservationTermCfg -.-> ObservationManager
    RewardTermCfg -.-> RewardManager
    TerminationTermCfg -.-> TerminationManager
    EventTermCfg -.-> EventManager
    RecorderTermCfg -.-> RecorderManager
```

This design enables multiple specialized terms (e.g., a reward term for distance penalty, a termination term for collision detection) to coexist under a single manager, enhancing modularity and reusability.

For in-depth details, see the [Manager System Architecture](#6.2) page.

**Sources:**
- [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:111-131]()
- [source/isaaclab/isaaclab/envs/manager_based_env.py:156-159]()

---

## Domain Randomization and Event Handling

The `EventManager` facilitates the application of environmental changes and perturbations triggered by events, such as:
- Resetting the scene at episode boundaries [source/isaaclab/isaaclab/envs/manager_based_env_cfg.py:32-40]().
- Introducing stochastic domain randomization like randomizing masses, friction, or visual properties.
- Applying random pushes or forces at intervals during simulation.

Events are organized into modes like `"prestartup"`, `"startup"`, `"reset"`, and `"interval"`, allowing fine-grained control over when randomization and other events occur [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:135-138]().

```mermaid
flowchart LR
    EventManager["EventManager"]
    Simulation["Simulation"]
    Modes["Event Modes"]
    
    Simulation -->|calls| EventManager
    EventManager -->|applies| Modes
    
    Modes -->|prestartup| USD_Scaling["USD Random Scaling"]
    Modes -->|startup| Initialization["Simulation Initialization"]
    Modes -->|reset| Environment_Reset["Environment Reset"]
    Modes -->|interval| Perturbations["Random Perturbations"]
```

This important feature supports robustness and generalization by exposing policies to a diverse range of environmental conditions.

See [Event Manager and Domain Randomization](#6.3) for full details.

**Sources:**
- [source/isaaclab/isaaclab/envs/manager_based_env_cfg.py:32-40]()
- [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:135-138]()

---

## Observation, Action, and Reward Configuration

The environment’s interaction with learning algorithms is mediated via the specification and management of:
- **Observation Terms and Groups**: Observations are grouped (e.g., policy observations, critic observations). Each group concatenates or structures its corresponding terms into gym-compatible spaces [source/isaaclab/isaaclab/envs/manager_based_env_cfg.py:94-98]().
- **Action Terms**: Actions can vary from low-level joint torques to high-level task space commands, all managed by the `ActionManager` which translates policy outputs into simulation commands [source/isaaclab/isaaclab/envs/manager_based_env_cfg.py:100-104]().
- **Reward and Termination Terms**: Various terms define rewards and conditions for episode termination combined within their managers [source/isaaclab/isaaclab/envs/manager_based_rl_env_cfg.py:77-87]().
- **Goal Commands**: The `CommandManager` generates control commands or goals, such as velocity commands in `UniformVelocityCommand` [source/isaaclab/isaaclab/envs/mdp/commands/velocity_command.py:29-45]() or pose commands in `UniformPoseCommand` [source/isaaclab/isaaclab/envs/mdp/commands/pose_command.py:27-44]().

These components are central to defining task semantics for reinforcement learning.

See [Observations, Actions and Rewards](#6.4) for a thorough walkthrough.

**Sources:**
- [source/isaaclab/isaaclab/envs/manager_based_env_cfg.py:94-104]()
- [source/isaaclab/isaaclab/envs/manager_based_rl_env_cfg.py:77-87]()
- [source/isaaclab/isaaclab/envs/mdp/commands/velocity_command.py:29-45]()
- [source/isaaclab/isaaclab/envs/mdp/commands/pose_command.py:27-44]()

---

## Task Creation and Terrain Generation

### Task Configuration

Tasks are constructed by writing config classes inheriting from environment base configs like `ManagerBasedRLEnvCfg` or `DirectRLEnvCfg` [source/isaaclab/isaaclab/envs/manager_based_rl_env_cfg.py:15-20](), [source/isaaclab/isaaclab/envs/direct_rl_env_cfg.py:21-26](). Such configs specify scenes, asset loading, simulation parameters, and the manager terms to create the desired MDP. Registered with Gymnasium’s API using `gym.register()`, these allow seamless integration into RL pipelines.

### Terrain Generation

Locomotion and manipulation tasks leverage the `TerrainImporter` utility that supports procedural heightfields, mesh terrains, and subterrain composition. Terrain randomization and curriculum strategies integrate tightly with environment reset and event management.

Further details are found in the [Terrain Generation](#6.7) page.

**Sources:**
- [source/isaaclab/isaaclab/envs/manager_based_rl_env_cfg.py:15-20]()
- [source/isaaclab/isaaclab/envs/direct_rl_env_cfg.py:21-26]()

---

## Pre-built Task Environments

Isaac Lab provides a rich ecosystem of pre-built tasks across multiple domains:
- Classic control: cartpole, ant, humanoid.
- Robotics manipulation: pushing, picking, stacking, reorienting, cabinet opening.
- Locomotion: velocity commands, quadrupeds, multi-contact locomotion.
- Multi-agent and imitation learning tasks: handover, locomanipulation.

These tasks reside primarily in the `isaaclab_tasks` core and contrib packages and are integrated with Isaac Lab's environment system and Gymnasium registry.

For a comprehensive survey, see [Pre-built Task Environments](#6.5).

---

## Further Documentation and Child Pages

This page provides a high-level overview of the Environment System in Isaac Lab. The following child pages delve into each topic with implementation details, design rationale, and usage examples:

- [Environment Types and Design Patterns](#6.1) — Detailed comparison of ManagerBasedRLEnv, DirectRLEnv, and DirectMARLEnv including Gymnasium registration and stepping logic.
- [Manager System Architecture](#6.2) — Explanation of the ManagerBase super-class, configuration of manager terms, and the interplay among all specialized managers.
- [Event Manager and Domain Randomization](#6.3) — How event modes coordinate domain randomization of physical properties across Isaac Lab’s backends.
- [Observations, Actions and Rewards](#6.4) — Deep dive into the structure of observation groups, action terms, reward and termination terms, and sensor noise modeling.
- [Pre-built Task Environments](#6.5) — Survey and categorization of core and contributed task suites with example tasks.
- [Creating Custom Environments](#6.6) — A guide for writing config classes, task registration, Hydra overriding, and leveraging project templates.
- [Terrain Generation](#6.7) — Comprehensive documentation on terrain creation via TerrainImporter and procedural approaches.

---

# End of Environment System

---

# Page: Environment Types and Design Patterns

# Environment Types and Design Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/isaaclab/isaaclab/envs/direct_marl_env.py](source/isaaclab/isaaclab/envs/direct_marl_env.py)
- [source/isaaclab/isaaclab/envs/direct_marl_env_cfg.py](source/isaaclab/isaaclab/envs/direct_marl_env_cfg.py)
- [source/isaaclab/isaaclab/envs/direct_rl_env.py](source/isaaclab/isaaclab/envs/direct_rl_env.py)
- [source/isaaclab/isaaclab/envs/direct_rl_env_cfg.py](source/isaaclab/isaaclab/envs/direct_rl_env_cfg.py)
- [source/isaaclab/isaaclab/envs/manager_based_env.py](source/isaaclab/isaaclab/envs/manager_based_env.py)
- [source/isaaclab/isaaclab/envs/manager_based_env_cfg.py](source/isaaclab/isaaclab/envs/manager_based_env_cfg.py)
- [source/isaaclab/isaaclab/envs/manager_based_rl_env.py](source/isaaclab/isaaclab/envs/manager_based_rl_env.py)
- [source/isaaclab/isaaclab/envs/manager_based_rl_env_cfg.py](source/isaaclab/isaaclab/envs/manager_based_rl_env_cfg.py)
- [source/isaaclab/isaaclab/envs/mdp/commands/pose_2d_command.py](source/isaaclab/isaaclab/envs/mdp/commands/pose_2d_command.py)
- [source/isaaclab/isaaclab/envs/mdp/commands/pose_command.py](source/isaaclab/isaaclab/envs/mdp/commands/pose_command.py)
- [source/isaaclab/isaaclab/envs/mdp/commands/velocity_command.py](source/isaaclab/isaaclab/envs/mdp/commands/velocity_command.py)
- [source/isaaclab/isaaclab/utils/noise/noise_cfg.py](source/isaaclab/isaaclab/utils/noise/noise_cfg.py)
- [source/isaaclab/isaaclab/utils/noise/noise_model.py](source/isaaclab/isaaclab/utils/noise/noise_model.py)
- [source/isaaclab/test/envs/test_direct_marl_env.py](source/isaaclab/test/envs/test_direct_marl_env.py)
- [source/isaaclab/test/envs/test_direct_marl_env_unit.py](source/isaaclab/test/envs/test_direct_marl_env_unit.py)
- [source/isaaclab/test/envs/test_direct_rl_env_unit.py](source/isaaclab/test/envs/test_direct_rl_env_unit.py)
- [source/isaaclab/test/envs/test_env_rendering_logic.py](source/isaaclab/test/envs/test_env_rendering_logic.py)

</details>



This page documents the three primary environment types in Isaac Lab: `ManagerBasedRLEnv`, `DirectRLEnv`, and `DirectMARLEnv`. These classes represent different design philosophies for implementing robotic learning environments, each with distinct workflow patterns and use cases.

The **manager-based workflow** provides a declarative, modular approach where observations, actions, rewards, and terminations are defined through configuration objects. The **direct workflow** provides an imperative, low-level approach where these components are explicitly implemented as Python methods in the environment class.

---

## Environment Class Hierarchy

Isaac Lab provides three main environment classes implementing different design patterns. All classes ultimately interface with the simulation via the `SimulationContext` singleton, which manages the core simulation state and device context [source/isaaclab/isaaclab/envs/manager_based_env.py:104-112]().

**Diagram: Environment Class Hierarchy**

```mermaid
graph TB
    subgraph "Base Environment Layer"
        ManagerBasedEnv["ManagerBasedEnv<br/>source/isaaclab/isaaclab/envs/manager_based_env.py<br/>Manages Scene, EventManager, ObservationManager, ActionManager"]
    end
    
    subgraph "RL Environment Layer"
        ManagerBasedRLEnv["ManagerBasedRLEnv<br/>source/isaaclab/isaaclab/envs/manager_based_rl_env.py<br/>Extends with: RewardManager, TerminationManager,<br/>CommandManager, CurriculumManager"]
        DirectRLEnv["DirectRLEnv<br/>source/isaaclab/isaaclab/envs/direct_rl_env.py<br/>Requires: _get_observations(), _get_rewards(),<br/>_get_dones(), _apply_action()"]
        DirectMARLEnv["DirectMARLEnv<br/>source/isaaclab/isaaclab/envs/direct_marl_env.py<br/>Multi-agent extensions with per-agent methods"]
    end
    
    subgraph "Task Implementations"
        MBTask["FrankaCubeStackEnv<br/>Inherits ManagerBasedRLEnv<br/>Defines managers in config"]
        DirectTask["QuadcopterEnv<br/>Inherits DirectRLEnv<br/>Implements core methods directly"]
        MARLTask["MultiAgentEnv<br/>Inherits DirectMARLEnv<br/>Implements per-agent methods"]
    end
    
    ManagerBasedEnv --> ManagerBasedRLEnv
    ManagerBasedRLEnv --> MBTask
    DirectRLEnv --> DirectTask
    DirectMARLEnv --> MARLTask
```

Sources: [source/isaaclab/isaaclab/envs/manager_based_env.py:35-75](), [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:25-53](), [source/isaaclab/isaaclab/envs/direct_rl_env.py:45-68](), [source/isaaclab/isaaclab/envs/direct_marl_env.py:43-63]()

---

## Design Philosophy Comparison

The three environment types implement fundamentally different design patterns optimized for distinct use cases:

| Aspect               | ManagerBasedRLEnv                                                      | DirectRLEnv                                                         | DirectMARLEnv                                                     |
|----------------------|----------------------------------------------------------------------|--------------------------------------------------------------------|------------------------------------------------------------------|
| **Design Pattern**   | Declarative, term-based configuration                                | Imperative, method-based implementation                            | Imperative, per-agent methods following PettingZoo Parallel API  |
| **Implementation**   | Define WHAT via manager terms and configs                            | Define HOW via explicit Python functions                           | Define HOW per-agent in dict interfaces                          |
| **Observations**     | Generated by `ObservationManager` from `ObservationTermCfg`s        | Implement `_get_observations()` method returning dict              | Implement `_get_observations()` returning dict from each agent  |
| **Actions**          | Handled by `ActionManager` + `ActionTermCfg`s                       | Apply actions using `_apply_action(action)`method                  | Apply actions with dict-of-agent actions in `_apply_action()`   |
| **Rewards**          | Computed by `RewardManager` configured via `RewardTermCfg`s         | Implement `_get_rewards()` method returning rewards tensor         | Implement `_get_rewards()` returning dict of rewards per agent  |
| **Terminations**     | Computed by `TerminationManager` combining `TerminationTermCfg`s    | Implement `_get_dones()` returning termination flags tuple         | Implement `_get_dones()` returning dicts of termination signals |
| **Code Reusability** | High: reuse configurable terms across tasks                         | Low: task-specific direct implementation                           | Low: task-specific direct per-agent implementations             |
| **Performance**      | Moderate overhead due to manager indirection                         | High performance with direct tensor computation                    | High performance with direct tensor computation                  |
| **Use Case**         | Complex MDP definitions, composable tasks                           | Simple or performance-critical single-agent tasks                  | Multi-agent scenarios, cooperative/competitive tasks            |

Sources: [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:25-53](), [source/isaaclab/isaaclab/envs/direct_rl_env.py:45-68](), [source/isaaclab/isaaclab/envs/direct_marl_env.py:43-63]()

---

## ManagerBasedRLEnv: Declarative Design Pattern

`ManagerBasedRLEnv` extends `ManagerBasedEnv` and Gymnasium's `Env`. It uses a suite of managers to modularly handle observations, actions, rewards, terminations, commands, curriculum, and recording. This architecture follows a declarative, term-based design where the environment logic is largely defined via configuration objects.

### Core Components

- **Scene:** Managed by `InteractiveScene` which loads assets and constructs the virtual world.
- **ObservationManager:** Computes observations by aggregating configured observation terms.
- **ActionManager:** Processes raw input actions, dispatching low-level commands.
- **RewardManager:** Computes scalar rewards from configured reward terms.
- **TerminationManager:** Computes termination signals from multiple termination terms.
- **CommandManager:** Handles environment-level commands and controls.
- **CurriculumManager:** Manages curriculum progression and environment parameter scheduling.
- **RecorderManager:** Collects and exports episode data.

### Manager Loading and Setup

During environment initialization, `load_managers()` creates the above managers according to the loaded configuration `ManagerBasedRLEnvCfg`, which composes scene, sim, and all manager configs [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:111-139]().

The environment's action and observation spaces are automatically assembled from manager specifications, exposing them for Gym compatibility [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:132-144]().

### Environment Stepping Flow

1. **Step inputs:** The agent(s) provide batched actions.
2. **Process Actions:** The `ActionManager` converts raw RL actions to simulation commands.
3. **Simulation Steps:** The physics simulation advances in internal discrete steps according to the configured decimation.
4. **Compute Rewards and Terminations:** `RewardManager` and `TerminationManager` compute environment feedback from simulation state.
5. **Handle Resets:** Based on termination signals, environments are reset.
6. **Compute Observations:** `ObservationManager` collects sensor and state data as RL observations.
7. **Return:** A batched observation dictionary, reward tensor, done flags, and info dictionary.

**Diagram: ManagerBasedRLEnv Data Flow**

```mermaid
graph TB
    UserCfg["ManagerBasedRLEnvCfg<br/>source/isaaclab/isaaclab/envs/manager_based_rl_env_cfg.py"]
    LoadMgr["load_managers()<br/>source/isaaclab/isaaclab/envs/manager_based_rl_env.py:111-139"]
    ObsMgr["ObservationManager<br/>source/isaaclab/isaaclab/managers/observation_manager.py"]
    ActMgr["ActionManager<br/>source/isaaclab/isaaclab/managers/action_manager.py"]
    RewMgr["RewardManager<br/>source/isaaclab/isaaclab/managers/reward_manager.py"]
    TermMgr["TerminationManager<br/>source/isaaclab/isaaclab/managers/termination_manager.py"]
    StepCall["step(action)<br/>source/isaaclab/isaaclab/envs/manager_based_rl_env.py:153-300"]
    ProcessAct["action_manager.process_action()"]
    SimStep["sim.step()"]
    ComputeRew["reward_manager.compute()"]
    ComputeTerm["termination_manager.compute()"]
    ResetIdx["_reset_idx()"]
    ComputeObs["observation_manager.compute()"]

    UserCfg --> LoadMgr
    LoadMgr --> ObsMgr
    LoadMgr --> ActMgr
    LoadMgr --> RewMgr
    LoadMgr --> TermMgr

    StepCall --> ProcessAct
    ProcessAct --> SimStep
    SimStep --> ComputeRew
    ComputeRew --> ComputeTerm
    ComputeTerm --> ResetIdx
    ResetIdx --> ComputeObs
```

Sources: [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:25-155](), [source/isaaclab/isaaclab/envs/manager_based_env.py:35-138](), [source/isaaclab/isaaclab/envs/manager_based_env_cfg.py:43-172]()

---

## DirectRLEnv: Imperative Design Pattern

`DirectRLEnv` is a lower-level environment class designed for tasks requiring full control over environment implementation without the abstraction overhead of managers. It uses an imperative approach, where users explicitly implement core environment methods.

### Key Abstract Methods to Implement

- `_setup_scene()`  
  Set up simulation assets, sensors, and initial state.

- `_get_observations()` -> `dict`  
  Return environment observations as a dictionary keyed by sensor or observation name.

- `_get_rewards()` -> `torch.Tensor`  
  Return a tensor of rewards for each sub-environment.

- `_get_dones()` -> `(terminated, time_out)` tuple of tensors  
  Return termination and timeout flags per sub-environment.

- `_apply_action(action)`  
  Apply the environment actions directly to simulation state.

### Configuration Requirements

The `DirectRLEnvCfg` config requires manual specification of Gymnasium spaces for observations and actions, since the environment does not infer them from managers [source/isaaclab/isaaclab/envs/direct_rl_env_cfg.py:90-180]():

```python
@configclass
class DirectRLEnvCfg:
    observation_space: SpaceType = MISSING
    action_space: SpaceType = MISSING
    episode_length_s: float = MISSING
    decimation: int = MISSING
```

This enforces explicit declaration of spaces and environment timing.

### Simulation Context and Scene

On initialization, `DirectRLEnv` creates a `SimulationContext` singleton to manage simulation lifecycle. Scene creation is implemented imperatively within `_setup_scene()`, instantiated from the configured `scene` [source/isaaclab/isaaclab/envs/direct_rl_env.py:104-159]().

Sources: [source/isaaclab/isaaclab/envs/direct_rl_env.py:37-161](), [source/isaaclab/isaaclab/envs/direct_rl_env_cfg.py:25-180]()

---

## DirectMARLEnv: Multi-Agent Imperative Design Pattern

`DirectMARLEnv` extends the direct workflow for multi-agent reinforcement learning (MARL), following the PettingZoo Parallel API style [source/isaaclab/isaaclab/envs/direct_marl_env.py:36-63]().

### Multi-Agent Extensions

- Maintains lists of `agents` and `possible_agents` to track agent identities.
- Methods accept and return dictionaries keyed by `AgentID` for observations, rewards, terminations, and actions.
- Supports a shared global `state_space` for centralized state representations in cooperative settings.
- Inherits vectorized environment behavior over multiple parallel environments.

### Required Methods Similar to DirectRLEnv but with Multi-Agent Dict Interfaces

- `_setup_scene()`
- `_get_observations() -> dict[AgentID, Tensor]`
- `_get_rewards() -> dict[AgentID, Tensor]`
- `_get_dones() -> (dict[AgentID, Tensor], dict[AgentID, Tensor])` — for terminated and timeouts
- `_apply_action(actions: dict)`

### Configuration

Uses `DirectMARLEnvCfg` which expects dicts of Gym spaces for observation and action spaces, with agent IDs as keys [source/isaaclab/isaaclab/envs/direct_marl_env_cfg.py](). This explicit per-agent specification is required for multi-agent environments.

Sources: [source/isaaclab/isaaclab/envs/direct_marl_env.py:36-160]()

---

## Gymnasium Registration System

Isaac Lab environments are registered with Gymnasium's registry to allow construction using `gym.make()`. Registration relies on specifying the environment's entry point and optionally its configuration class.

### Manager-Based Environments

- The registration entry point string typically points to `"isaaclab.envs:ManagerBasedRLEnv"`.
- The environment configuration is referenced through metadata keys like `"env_cfg_entry_point"` to provide the default config for the environment instance.

### Direct Environments

- For direct environments, registration entry points point directly to the concrete environment class implementing the necessary Gym API methods.
- These often require explicit Gymnasium `observation_space` and `action_space` declarations in the config.

### Diagram: Gymnasium Registration to Code Entity Mapping

```mermaid
graph LR
    subgraph "User / CLI Space"
        TaskName[""Isaac-Cartpole-v0""]
    end
    
    subgraph "Gymnasium Registry"
        RegCall["gym.register()"]
    end
    
    subgraph "Code Entity Space"
        MBEnv["ManagerBasedRLEnv<br/>source/isaaclab/isaaclab/envs/manager_based_rl_env.py"]
        EnvCfg["CartpoleEnvCfg<br/>isaaclab_tasks.manager_based.classic.cartpole"]
    end
    
    TaskName --> RegCall
    RegCall -- "entry_point" --> MBEnv
    RegCall -- "env_cfg_entry_point" --> EnvCfg
```

Sources: [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:25-53]()

---

## Environment Lifecycle and Stepping Logic

All environment types share key timing semantics controlled by the physics simulation step size and decimation factor.

### Time-step Calculations

- **Physics time-step (`physics_dt`)**: Obtained from the simulation configuration `sim.dt`.
- **Decimation**: Number of physics simulation steps per environment policy step.
- **Environment step size (`step_dt`)**: Product of `physics_dt` and `decimation`.

```python
physics_dt = self.cfg.sim.dt
step_dt = physics_dt * self.cfg.decimation
```

Sources: [source/isaaclab/isaaclab/envs/manager_based_env.py:69-75]()

### Stepping Process

1. The environment receives batched actions.
2. Actions are processed/applied either via manager terms or directly.
3. The simulation is stepped forward the configured number of physics steps.
4. Rewards and termination signals are computed.
5. Dead environments are reset uniformly.
6. Observations for all environments are collected and returned.
7. Rendering is optionally performed according to `render_mode` and `render_interval`.

Sources: [source/isaaclab/isaaclab/envs/manager_based_env.py:60-160](), [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:77-103](), [source/isaaclab/isaaclab/envs/direct_rl_env.py:37-159]()

---

## Summary Table

| Environment Type     | Class                          | Configuration Class            | Design Pattern        | Multi-agent Support | Main Managers/Requirements                  | Step Logic                                     | Source Files                                        |
|----------------------|--------------------------------|-------------------------------|-----------------------|---------------------|---------------------------------------------|-----------------------------------------------|----------------------------------------------------|
| Manager-based RL Env  | `ManagerBasedRLEnv`             | `ManagerBasedRLEnvCfg`          | Declarative, config-driven | No                  | `ObservationManager`, `ActionManager`, `RewardManager`, `TerminationManager`, `CommandManager` | Central `step()` calls managers for actions, simulation, metrics | `envs/manager_based_rl_env.py`, `envs/manager_based_env.py`    |
| Direct RL Env        | `DirectRLEnv`                  | `DirectRLEnvCfg`               | Imperative, method overrides | No                  | Implement `_get_observations()`, `_get_rewards()`, `_get_dones()`, `_apply_action()` | Explicit calls in `step()`, user-defined reward/termination | `envs/direct_rl_env.py`                             |
| Direct MARL Env      | `DirectMARLEnv`                | `DirectMARLEnvCfg`             | Imperative, per-agent methods | Yes                 | Implement per-agent `_get_observations()`, `_get_rewards()`, `_get_dones()`, `_apply_action()` | Multi-agent step loop returning dicts | `envs/direct_marl_env.py`                            |

Sources: 
- `source/isaaclab/isaaclab/envs/manager_based_env.py:1-138`  
- `source/isaaclab/isaaclab/envs/manager_based_rl_env.py:1-155`  
- `source/isaaclab/isaaclab/envs/direct_rl_env.py:1-161`  
- `source/isaaclab/isaaclab/envs/direct_marl_env.py:1-160`  
- `source/isaaclab/isaaclab/envs/manager_based_env_cfg.py:1-172`

---

# Page: Manager System Architecture

# Manager System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/lab/isaaclab.managers.rst](docs/source/api/lab/isaaclab.managers.rst)
- [docs/source/how-to/create_manager_base_env.rst](docs/source/how-to/create_manager_base_env.rst)
- [source/isaaclab/isaaclab/envs/mdp/terminations.py](source/isaaclab/isaaclab/envs/mdp/terminations.py)
- [source/isaaclab/isaaclab/managers/action_manager.py](source/isaaclab/isaaclab/managers/action_manager.py)
- [source/isaaclab/isaaclab/managers/command_manager.py](source/isaaclab/isaaclab/managers/command_manager.py)
- [source/isaaclab/isaaclab/managers/manager_base.py](source/isaaclab/isaaclab/managers/manager_base.py)
- [source/isaaclab/isaaclab/managers/manager_term_cfg.py](source/isaaclab/isaaclab/managers/manager_term_cfg.py)
- [source/isaaclab/isaaclab/managers/observation_manager.py](source/isaaclab/isaaclab/managers/observation_manager.py)
- [source/isaaclab/isaaclab/managers/recorder_manager.py](source/isaaclab/isaaclab/managers/recorder_manager.py)
- [source/isaaclab/isaaclab/managers/scene_entity_cfg.py](source/isaaclab/isaaclab/managers/scene_entity_cfg.py)
- [source/isaaclab/isaaclab/managers/termination_manager.py](source/isaaclab/isaaclab/managers/termination_manager.py)
- [source/isaaclab/isaaclab/test/utils/actuator_equivalence.py](source/isaaclab/isaaclab/test/utils/actuator_equivalence.py)
- [source/isaaclab/isaaclab/utils/datasets/dataset_file_handler_base.py](source/isaaclab/isaaclab/utils/datasets/dataset_file_handler_base.py)
- [source/isaaclab/isaaclab/utils/datasets/episode_data.py](source/isaaclab/isaaclab/utils/datasets/episode_data.py)
- [source/isaaclab/test/envs/mdp/test_terminations.py](source/isaaclab/test/envs/mdp/test_terminations.py)
- [source/isaaclab/test/envs/test_manager_based_env.py](source/isaaclab/test/envs/test_manager_based_env.py)
- [source/isaaclab/test/managers/test_event_manager.py](source/isaaclab/test/managers/test_event_manager.py)
- [source/isaaclab/test/managers/test_manager_base.py](source/isaaclab/test/managers/test_manager_base.py)
- [source/isaaclab/test/managers/test_observation_manager.py](source/isaaclab/test/managers/test_observation_manager.py)
- [source/isaaclab/test/managers/test_recorder_manager.py](source/isaaclab/test/managers/test_recorder_manager.py)
- [source/isaaclab/test/managers/test_recorder_manager_integration.py](source/isaaclab/test/managers/test_recorder_manager_integration.py)
- [source/isaaclab/test/managers/test_reward_manager.py](source/isaaclab/test/managers/test_reward_manager.py)
- [source/isaaclab/test/managers/test_scene_entity_cfg.py](source/isaaclab/test/managers/test_scene_entity_cfg.py)
- [source/isaaclab/test/managers/test_termination_manager.py](source/isaaclab/test/managers/test_termination_manager.py)
- [source/isaaclab_experimental/isaaclab_experimental/managers/event_manager.py](source/isaaclab_experimental/isaaclab_experimental/managers/event_manager.py)
- [source/isaaclab_experimental/isaaclab_experimental/managers/observation_manager.py](source/isaaclab_experimental/isaaclab_experimental/managers/observation_manager.py)
- [source/isaaclab_experimental/isaaclab_experimental/utils/modifiers/__init__.py](source/isaaclab_experimental/isaaclab_experimental/utils/modifiers/__init__.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/__init__.py](source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/__init__.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/agents/rsl_rl_ppo_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/agents/rsl_rl_ppo_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/dr_legs_env.py](source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/dr_legs_env.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/hold_pose_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/hold_pose_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/mdp/observations.py](source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/mdp/observations.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/mdp/rewards.py](source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/mdp/rewards.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/walk_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/walk_env_cfg.py)
- [source/isaaclab_tasks/test/contrib/test_dr_legs_env_cfg.py](source/isaaclab_tasks/test/contrib/test_dr_legs_env_cfg.py)

</details>



This page provides a detailed technical overview of the Manager system architecture in Isaac Lab. Managers are modular components designed to handle various concerns of environment behavior and simulation state processing via a declarative term configuration mechanism. Each manager maintains a set of *terms*—individual function or callable class configurations that interact with the environment.

Sources: [source/isaaclab/isaaclab/managers/manager_base.py:27-182]()

---

## Manager Class Hierarchy

Isaac Lab defines eight main managers segmented into two groups: core managers for general environments (`ManagerBasedEnv`) and additional managers for reinforcement learning environments (`ManagerBasedRLEnv`). This layered design supports composability and extension.

```mermaid
graph TB
    subgraph Base["isaaclab.envs.ManagerBasedEnv"]
        EventManager["EventManager<br/>source: managers/event_manager.py"]
        RecorderManager["RecorderManager<br/>source: managers/recorder_manager.py"]
        ActionManager["ActionManager<br/>source: managers/action_manager.py"]
        ObservationManager["ObservationManager<br/>source: managers/observation_manager.py"]
    end
    
    subgraph RL["isaaclab.envs.ManagerBasedRLEnv"]
        CommandManager["CommandManager<br/>source: managers/command_manager.py"]
        TerminationManager["TerminationManager<br/>source: managers/termination_manager.py"]
        RewardManager["RewardManager<br/>source: managers/reward_manager.py"]
        CurriculumManager["CurriculumManager<br/>source: managers/curriculum_manager.py"]
    end
    
    Base --> RL
    
    EventManager -.->|"inherits" .-.-> RL
    RecorderManager -.->|"inherits" .-.-> RL
    ActionManager -.->|"inherits" .-.-> RL
    ObservationManager -.->|"inherits" .-.-> RL
```

**Description:**
- The **Base Managers** (`EventManager`, `RecorderManager`, `ActionManager`, `ObservationManager`) are instantiated within a `ManagerBasedEnv` and manage fundamental simulation behavior including event scheduling, data recording, action handling, and observation computation [source/isaaclab/isaaclab/managers/manager_base.py:131-182](), [source/isaaclab/isaaclab/managers/event_manager.py:28-59](), [source/isaaclab/isaaclab/managers/action_manager.py:183-200](), [source/isaaclab/isaaclab/managers/observation_manager.py:28-64](), [source/isaaclab/isaaclab/managers/recorder_manager.py:151-180]().
- The **RL Managers** (`CommandManager`, `TerminationManager`, `RewardManager`, `CurriculumManager`) extend the base environment for reinforcement learning tasks by generating commands, computing termination and reward signals, and adapting curriculum difficulty.

Sources: [source/isaaclab/isaaclab/managers/manager_base.py:131-182](), [source/isaaclab/isaaclab/managers/event_manager.py:28-59](), [source/isaaclab/isaaclab/managers/action_manager.py:183-200](), [source/isaaclab/isaaclab/managers/observation_manager.py:28-64](), [source/isaaclab/isaaclab/managers/recorder_manager.py:151-180]()

---

## Manager Term Configuration Pattern

Isaac Lab managers utilize a common term configuration pattern that defines the logic and parameters of individual functionality pieces within a manager. Each manager holds a dictionary of terms mapping term names to configurations.

### Term Configuration Highlights
- **`func` or `class_type`**: The callable function or `ManagerTermBase`-derived class implementing term logic [source/isaaclab/isaaclab/managers/manager_term_cfg.py:30-44]().
- **`params`**: Keyword arguments passed to the function or class constructor, supporting `SceneEntityCfg` bindings [source/isaaclab/isaaclab/managers/manager_term_cfg.py:46-58]().
- **Additional term-specific fields**: e.g., noise models, clipping/scaling ranges, debug visualization flags, and history buffers [source/isaaclab/isaaclab/managers/manager_term_cfg.py:82-195]().

All manager terms inherit from the common base configuration `ManagerTermBaseCfg` [source/isaaclab/isaaclab/managers/manager_term_cfg.py:30-44]():

```python
@configclass
class ManagerTermBaseCfg:
    func: Callable | ManagerTermBase = MISSING
    params: dict[str, Any | SceneEntityCfg] = {}
```

Sources: [source/isaaclab/isaaclab/managers/manager_term_cfg.py:29-195](), [source/isaaclab/isaaclab/managers/manager_base.py:27-130]()

---

## Manager Lifecycle and Initialization

Managers are instantiated and integrated into the environment lifecycle, with specific hooks for simulation readiness and reset events to defer or finalize term preparations.

### Initialization and Deferred Resolution
- On creation, managers parse the configuration and prepare term objects [source/isaaclab/isaaclab/managers/manager_base.py:132-181]().
- Scene entity references contained in term parameters are resolved immediately if the simulation is playing, or deferred until simulation readiness via physics callbacks (`PhysicsEvent.PHYSICS_READY`) [source/isaaclab/isaaclab/managers/manager_base.py:152-176]().

```mermaid
sequenceDiagram
    participant Env as "ManagerBasedEnv"
    participant Sim as "SimulationContext"
    participant EM as "EventManager"
    participant AM as "ActionManager"
    participant OM as "ObservationManager"

    Env->>Sim: SimulationContext.instance()
    Env->>EM: EventManager(cfg.events, env)
    Note over EM: parses EventTermCfg groups
    Env->>EM: apply(mode="prestartup")
    Env->>Sim: sim.reset()
    Note over Env: Deferred scene entity resolution if sim not playing
    Env->>AM: ActionManager(cfg.actions, env)
    Env->>OM: ObservationManager(cfg.observations, env)
    Env->>EM: apply(mode="startup")
```

Sources: [source/isaaclab/isaaclab/managers/manager_base.py:130-182](), [source/isaaclab/isaaclab/managers/action_manager.py:32-63]()

---

## Core Managers Detailed

### EventManager
Handles triggering simulation events—used extensively for domain randomization and stochastic environment modifications. Supports modes like `prestartup`, `startup`, `reset`, and `interval` [source/isaaclab/isaaclab/managers/manager_base.py:130-182]().

### ActionManager
Manages the interpretation and application of raw environment actions [source/isaaclab/isaaclab/managers/action_manager.py:29-41](). Performs pre-processing via `process_actions()` once per environment step and applies actions via `apply_actions()` at every simulation step [source/isaaclab/isaaclab/managers/action_manager.py:150-168]().

### ObservationManager
Computes environment observations organized into groups [source/isaaclab/isaaclab/managers/observation_manager.py:28-40](). Supports concatenation, noise corruption, tensor processing, clipping, scaling, and running history buffers [source/isaaclab/isaaclab/managers/observation_manager.py:41-71]().

### TerminationManager
Evaluates per-environment episode terminations and timeouts (`terminated` and `truncated` buffers) as a logical union of active terms [source/isaaclab/isaaclab/managers/termination_manager.py:23-45]().

### RewardManager
Aggregates and computes reward signals from configured reward terms, supporting stateful function or class implementations [source/isaaclab/isaaclab/managers/manager_term_cfg.py:138-150]().

### CommandManager
Generates and manages high-level task commands with configurable resampling time ranges [source/isaaclab/isaaclab/managers/manager_term_cfg.py:112-125]().

### CurriculumManager
Handles curriculum learning logic and dynamic task difficulty adaptation over episodes [source/isaaclab/isaaclab/managers/manager_term_cfg.py:138-150]().

### RecorderManager
Responsible for data collection and recording simulation data for imitation learning datasets [source/isaaclab/isaaclab/managers/recorder_manager.py:5-72](). Provides lifecycle callbacks (`record_pre_reset`, `record_post_reset`, `record_pre_step`, `record_post_step`, `record_post_physics_decimation_step`) and HDF5 dataset exports [source/isaaclab/isaaclab/managers/recorder_manager.py:37-141]().

Sources: [source/isaaclab/isaaclab/managers/action_manager.py:29-168](), [source/isaaclab/isaaclab/managers/observation_manager.py:28-71](), [source/isaaclab/isaaclab/managers/termination_manager.py:23-45](), [source/isaaclab/isaaclab/managers/recorder_manager.py:5-141]()

---

## Manager System Architecture Diagram

This diagram maps runtime execution flow to code entities and configuration classes.

```mermaid
graph TD
    subgraph EnvStep["Environment Step (env.step)"]
        RawAction["Raw Actions (torch.Tensor)"] -->|input| AM_Process
        AM_Process["ActionManager.process_actions()"] --> AM_Apply
        AM_Apply["ActionManager.apply_actions()"] --> SimStep["SimulationContext.step()"]
        SimStep --> OM_Compute
        SimStep --> TM_Compute
    end

    subgraph RuntimeEntities["Code Entity Space (Runtime Instances)"]
        AM["ActionManager<br/>source: managers/action_manager.py"]
        OM["ObservationManager<br/>source: managers/observation_manager.py"]
        RM["RecorderManager<br/>source: managers/recorder_manager.py"]
        EM["EventManager<br/>source: managers/event_manager.py"]
        TM["TerminationManager<br/>source: managers/termination_manager.py"]
    end

    subgraph ConfigEntities["Code Entity Space (Config Classes)"]
        ActCfg["ActionTermCfg<br/>source: managers/manager_term_cfg.py"]
        ObsGrpCfg["ObservationGroupCfg<br/>source: managers/manager_term_cfg.py"]
        ObsTermCfg["ObservationTermCfg<br/>source: managers/manager_term_cfg.py"]
        RecTermCfg["RecorderTermCfg<br/>source: managers/manager_term_cfg.py"]
        TermCfg["TerminationTermCfg<br/>source: managers/manager_term_cfg.py"]
    end

    RawAction --> AM_Process
    AM_Process --> AM
    AM --> AM_Apply
    AM_Apply --> SimStep
    SimStep --> OM_Compute
    SimStep --> TM_Compute
    OM_Compute --> OM
    TM_Compute --> TM

    ActCfg -.-> AM
    ObsGrpCfg -.-> OM
    ObsTermCfg -.-> OM
    RecTermCfg -.-> RM
    TermCfg -.-> TM
```

Sources: [source/isaaclab/isaaclab/managers/action_manager.py:183-200](), [source/isaaclab/isaaclab/managers/observation_manager.py:28-64](), [source/isaaclab/isaaclab/managers/recorder_manager.py:151-170](), [source/isaaclab/isaaclab/managers/termination_manager.py:23-45]()

---

## Summary Table of Managers and Roles

| Manager | Role | Primary Method(s) |
|---|---|---|
| `ActionManager` | Interpretation & application of environment actions [source/isaaclab/isaaclab/managers/action_manager.py:29-41]() | `process_actions()`, `apply_actions()` [source/isaaclab/isaaclab/managers/action_manager.py:150-168]() |
| `ObservationManager` | Computation of observation signals [source/isaaclab/isaaclab/managers/observation_manager.py:28-40]() | `__init__()` [source/isaaclab/isaaclab/managers/observation_manager.py:73-90]() |
| `EventManager` | Domain randomization and environment events [source/isaaclab/isaaclab/managers/manager_base.py:130-182]() | `apply(mode: str)` |
| `RecorderManager` | Data recording and dataset export [source/isaaclab/isaaclab/managers/recorder_manager.py:5-12]() | `record_pre_reset()`, `record_post_step()`, `close()` [source/isaaclab/isaaclab/managers/recorder_manager.py:88-142]() |
| `RewardManager` | Compute reward signals [source/isaaclab/isaaclab/managers/manager_term_cfg.py:138-150]() | `compute()` |
| `TerminationManager` | Episode termination & truncation detection [source/isaaclab/isaaclab/managers/termination_manager.py:23-45]() | `compute()` [source/isaaclab/isaaclab/managers/termination_manager.py:152-162]() |
| `CommandManager` | Goal and task command signal creation [source/isaaclab/isaaclab/managers/manager_term_cfg.py:112-125]() | `compute()` |
| `CurriculumManager` | Curriculum difficulty adaptation [source/isaaclab/isaaclab/managers/manager_term_cfg.py:138-150]() | `compute()` |

Sources: [source/isaaclab/isaaclab/managers/manager_base.py:130-178](), [source/isaaclab/isaaclab/managers/action_manager.py:150-168](), [source/isaaclab/isaaclab/managers/observation_manager.py:28-90](), [source/isaaclab/isaaclab/managers/recorder_manager.py:5-142](), [source/isaaclab/isaaclab/managers/termination_manager.py:23-162]()

---

## References to Key Classes and Files

| Name | File Path |
|---|---|
| `ManagerBase` | [source/isaaclab/isaaclab/managers/manager_base.py:129-182]() |
| `ManagerTermBase` | [source/isaaclab/isaaclab/managers/manager_base.py:27-128]() |
| `ManagerTermBaseCfg` | [source/isaaclab/isaaclab/managers/manager_term_cfg.py:28-196]() |
| `ObservationManager` | [source/isaaclab/isaaclab/managers/observation_manager.py:28-100]() |
| `ActionManager` | [source/isaaclab/isaaclab/managers/action_manager.py:29-64]() |
| `EventManager` | [source/isaaclab/isaaclab/managers/event_manager.py:28-59]() |
| `RecorderManager` | [source/isaaclab/isaaclab/managers/recorder_manager.py:154-180]() |
| `TerminationManager` | [source/isaaclab/isaaclab/managers/termination_manager.py:23-85]() |
| Term Config Classes | [source/isaaclab/isaaclab/managers/manager_term_cfg.py]() |

Sources: [source/isaaclab/isaaclab/managers/manager_base.py:27-182](), [source/isaaclab/isaaclab/managers/manager_term_cfg.py:28-196](), [source/isaaclab/isaaclab/managers/observation_manager.py:28-100](), [source/isaaclab/isaaclab/managers/action_manager.py:29-64](), [source/isaaclab/isaaclab/managers/recorder_manager.py:154-180](), [source/isaaclab/isaaclab/managers/termination_manager.py:23-85]()

---

# Page: Event Manager and Domain Randomization

# Event Manager and Domain Randomization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [docs/source/api/lab_ov/isaaclab_ov.cloner.rst](docs/source/api/lab_ov/isaaclab_ov.cloner.rst)
- [source/isaaclab/isaaclab/envs/mdp/curriculums.py](source/isaaclab/isaaclab/envs/mdp/curriculums.py)
- [source/isaaclab/isaaclab/envs/mdp/events.py](source/isaaclab/isaaclab/envs/mdp/events.py)
- [source/isaaclab/isaaclab/managers/event_manager.py](source/isaaclab/isaaclab/managers/event_manager.py)
- [source/isaaclab/isaaclab/sensors/camera/camera.py](source/isaaclab/isaaclab/sensors/camera/camera.py)
- [source/isaaclab/isaaclab/sensors/camera/tiled_camera.py](source/isaaclab/isaaclab/sensors/camera/tiled_camera.py)
- [source/isaaclab/isaaclab/sensors/ray_caster/multi_mesh_ray_caster.py](source/isaaclab/isaaclab/sensors/ray_caster/multi_mesh_ray_caster.py)
- [source/isaaclab/isaaclab/sensors/ray_caster/multi_mesh_ray_caster_camera.py](source/isaaclab/isaaclab/sensors/ray_caster/multi_mesh_ray_caster_camera.py)
- [source/isaaclab/isaaclab/sensors/ray_caster/multi_mesh_ray_caster_camera_cfg.py](source/isaaclab/isaaclab/sensors/ray_caster/multi_mesh_ray_caster_camera_cfg.py)
- [source/isaaclab/isaaclab/sensors/ray_caster/multi_mesh_ray_caster_cfg.py](source/isaaclab/isaaclab/sensors/ray_caster/multi_mesh_ray_caster_cfg.py)
- [source/isaaclab/isaaclab/sensors/ray_caster/ray_caster.py](source/isaaclab/isaaclab/sensors/ray_caster/ray_caster.py)
- [source/isaaclab/isaaclab/sensors/ray_caster/ray_caster_camera.py](source/isaaclab/isaaclab/sensors/ray_caster/ray_caster_camera.py)
- [source/isaaclab/isaaclab/sensors/ray_caster/ray_caster_cfg.py](source/isaaclab/isaaclab/sensors/ray_caster/ray_caster_cfg.py)
- [source/isaaclab/test/envs/test_event_requirements.py](source/isaaclab/test/envs/test_event_requirements.py)
- [source/isaaclab/test/sensors/test_camera.py](source/isaaclab/test/sensors/test_camera.py)
- [source/isaaclab/test/sensors/test_multi_mesh_ray_caster_camera.py](source/isaaclab/test/sensors/test_multi_mesh_ray_caster_camera.py)
- [source/isaaclab/test/sensors/test_multi_tiled_camera.py](source/isaaclab/test/sensors/test_multi_tiled_camera.py)
- [source/isaaclab/test/sensors/test_ray_caster_camera.py](source/isaaclab/test/sensors/test_ray_caster_camera.py)
- [source/isaaclab/test/sensors/test_tiled_camera.py](source/isaaclab/test/sensors/test_tiled_camera.py)
- [source/isaaclab_ov/isaaclab_ov/cloner/replicate.py](source/isaaclab_ov/isaaclab_ov/cloner/replicate.py)
- [source/isaaclab_ov/isaaclab_ov/envs/mdp/events.py](source/isaaclab_ov/isaaclab_ov/envs/mdp/events.py)
- [source/isaaclab_ov/test/assets/test_rigid_object.py](source/isaaclab_ov/test/assets/test_rigid_object.py)
- [source/isaaclab_ov/test/test_randomize_rigid_body_material_mdp.py](source/isaaclab_ov/test/test_randomize_rigid_body_material_mdp.py)
- [source/isaaclab_physx/isaaclab_physx/envs/mdp/events.py](source/isaaclab_physx/isaaclab_physx/envs/mdp/events.py)
- [source/isaaclab_physx/test/envs/test_events.py](source/isaaclab_physx/test/envs/test_events.py)

</details>



## Purpose and Scope

The Event Manager in Isaac Lab is a core framework component responsible for orchestrating simulation events that dynamically modify environment states and physics parameters. Its primary application is **domain randomization**—systematically perturbing physics properties, asset states, visual appearances, and external forces to enhance policy robustness and sim-to-real transfer. 

This page details the event execution modes, the architecture of `EventManager` [source/isaaclab/isaaclab/managers/event_manager.py:27-58](), the implementation of built-in `randomize_*` MDP event terms [source/isaaclab/isaaclab/envs/mdp/events.py:42-154](), and their cross-backend support across PhysX, OVPhysX, and Newton.

Sources: [source/isaaclab/isaaclab/envs/mdp/events.py:6-13](), [source/isaaclab/isaaclab/managers/event_manager.py:27-58]()

---

## Event Execution Modes

The `EventManager` defines **four discrete modes** for triggering event terms, integrated directly into the reinforcement learning environment lifecycle:

| Mode        | When Executed                                 | Purpose / Use Case                                         |
|-------------|----------------------------------------------|------------------------------------------------------------|
| **prestartup** | Before physics initialization (`sim.reset()`) | Modify USD-level properties parsed only at startup (e.g., scale, mesh overrides). |
| **startup**  | After first physics reset, once per environment lifetime | Randomize physics parameters parsed at simulation startup (e.g., mass, inertia, actuator gains). |
| **reset**    | Each time `env.reset(env_ids)` is called    | Episode-level state and physics randomization (joint states, root pose, velocities). |
| **interval** | At runtime during environment stepping, sampled at intervals specified by event configs | Apply runtime disturbances, external pushes, force perturbations during simulation execution. |

### Event Lifecycle Diagram

```mermaid
graph TB
    subgraph EnvironmentInitialization["Environment Initialization"]
        Init["env.__init__()"]
        CreateEventMgr["EventManager()"]
        PreStartup["'prestartup' events\n(USD-level modifications)"]
        SimReset["sim.reset()"]
        Startup["'startup' events\n(Physics modifications)"]

        Init --> CreateEventMgr
        CreateEventMgr --> PreStartup
        PreStartup --> SimReset
        SimReset --> Startup
    end

    subgraph EpisodeReset["Episode Reset"]
        EnvReset["env.reset(env_ids)"]
        SceneReset["scene.reset(env_ids)"]
        ResetEvents["'reset' events\n(Physics & state randomization)"]
        WriteData["scene.write_data_to_sim()"]

        EnvReset --> SceneReset
        SceneReset --> ResetEvents
        ResetEvents --> WriteData
    end

    subgraph EnvironmentStep["Environment Step"]
        EnvStep["env.step(action)"]
        PhysicsStep["Physics stepping loop"]
        IntervalEvents["'interval' events\n(Runtime perturbations)"]

        EnvStep --> PhysicsStep
        PhysicsStep --> IntervalEvents
    end

    Startup --> EnvReset
    WriteData --> EnvStep
```

Sources: [source/isaaclab/isaaclab/envs/mdp/events.py:67-82](), [source/isaaclab/isaaclab/managers/event_manager.py:42-58]()

---

## EventManager Architecture and Data Flow

The `EventManager` [source/isaaclab/isaaclab/managers/event_manager.py:27-58]() manages collections of event terms configured via `EventTermCfg` [source/isaaclab/isaaclab/managers/manager_term_cfg.py:150-180]() and base classes like `ManagerTermBase` [source/isaaclab/isaaclab/managers/manager_base.py:20-50]().

### Natural Language to Code Entity Mapping

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_Mgr["Event Manager"]
        NL_Config["Event Term Configuration"]
        NL_Base["Manager Term Interface"]
        NL_Term["Domain Randomization Function"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        EventManager["EventManager\n(source/isaaclab/managers/event_manager.py)"]
        EventTermCfg["EventTermCfg\n(source/isaaclab/managers/manager_term_cfg.py)"]
        ManagerTermBase["ManagerTermBase\n(source/isaaclab/managers/manager_base.py)"]
        RandomizeFunc["randomize_rigid_body_scale\n(source/isaaclab/envs/mdp/events.py)"]
    end

    NL_Mgr --> EventManager
    NL_Config --> EventTermCfg
    NL_Base --> ManagerTermBase
    NL_Term --> RandomizeFunc

    EventManager --> EventTermCfg
    EventTermCfg --> ManagerTermBase
    EventTermCfg --> RandomizeFunc
```

Sources: [source/isaaclab/isaaclab/managers/event_manager.py:27-100](), [source/isaaclab/isaaclab/envs/mdp/events.py:42-80]()

---

## Built-In Domain Randomization Event Terms (`randomize_*`)

Isaac Lab provides a rich set of domain randomization terms under `isaaclab.envs.mdp.events`. These terms interact with simulation backends through high-level scene entities:

- **`randomize_rigid_body_scale`**: Executed in `prestartup` mode [source/isaaclab/isaaclab/envs/mdp/events.py:42-80](), modifying USD transform scale attributes (`xformOp:scale`) via `pxr.Sdf.ChangeBlock()` [source/isaaclab/isaaclab/envs/mdp/events.py:131-144](). Articulations are excluded from runtime scaling due to joint topology constraints [source/isaaclab/isaaclab/envs/mdp/events.py:85-91]().
- **Material Randomization**: Randomizes friction and restitution parameters using bucketed material caches to prevent PhysX material count limits.
- **Mass, Inertia, and COM Randomization**: Alters rigid body mass matrices, inertia tensors, and center-of-mass positions at startup or reset.
- **Collider Offsets**: Adjusts collision geometry poses relative to parent rigid bodies.
- **Gravity Randomization**: Modifies gravity vectors per environment instance.
- **Actuator Gains**: Randomizes stiffness and damping coefficients for articulation joints.
- **Visual Color Modifications**: Adjusts preview surface or display colors for visual domain randomization.

Sources: [source/isaaclab/isaaclab/envs/mdp/events.py:42-154]()

---

## Custom Event Term Patterns

Event terms can be structured either as standalone functions or classes inheriting from `ManagerTermBase` [source/isaaclab/isaaclab/managers/manager_base.py:20-50](). Class-based terms allow pre-allocating buffers, caching configurations, or stateful randomizers across resets (`reset()` method in `EventManager`) [source/isaaclab/isaaclab/managers/event_manager.py:125-155]().

Sources: [source/isaaclab/isaaclab/managers/event_manager.py:125-155](), [source/isaaclab/isaaclab/managers/manager_base.py:20-50]()

---

## Cross-Backend Support

Domain randomization terms maintain backend neutrality by communicating through high-level asset APIs (`Articulation`, `RigidObject`, `RigidObjectCollection`). The active physics backend (PhysX, OVPhysX, or Newton) executes the underlying state updates or parameter re-allocations transparently.

Sources: [source/isaaclab/isaaclab/envs/mdp/events.py:42-154]()

---

# Page: Observations, Actions and Rewards

# Observations, Actions and Rewards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/demos/microduck_warehouse.py](examples/demos/microduck_warehouse.py)
- [source/isaaclab/isaaclab/envs/mdp/actions/joint_actions.py](source/isaaclab/isaaclab/envs/mdp/actions/joint_actions.py)
- [source/isaaclab/isaaclab/envs/mdp/observations.py](source/isaaclab/isaaclab/envs/mdp/observations.py)
- [source/isaaclab/isaaclab/envs/mdp/terminations.py](source/isaaclab/isaaclab/envs/mdp/terminations.py)
- [source/isaaclab/isaaclab/managers/termination_manager.py](source/isaaclab/isaaclab/managers/termination_manager.py)
- [source/isaaclab/isaaclab/utils/buffers/circular_buffer.py](source/isaaclab/isaaclab/utils/buffers/circular_buffer.py)
- [source/isaaclab/isaaclab/utils/buffers/delay_buffer.py](source/isaaclab/isaaclab/utils/buffers/delay_buffer.py)
- [source/isaaclab/isaaclab/utils/images.py](source/isaaclab/isaaclab/utils/images.py)
- [source/isaaclab/isaaclab/utils/modifiers/__init__.py](source/isaaclab/isaaclab/utils/modifiers/__init__.py)
- [source/isaaclab/isaaclab/utils/warp/kernels.py](source/isaaclab/isaaclab/utils/warp/kernels.py)
- [source/isaaclab/test/envs/mdp/test_terminations.py](source/isaaclab/test/envs/mdp/test_terminations.py)
- [source/isaaclab/test/envs/test_camera_image_mdp.py](source/isaaclab/test/envs/test_camera_image_mdp.py)
- [source/isaaclab/test/managers/test_termination_manager.py](source/isaaclab/test/managers/test_termination_manager.py)
- [source/isaaclab/test/utils/test_circular_buffer.py](source/isaaclab/test/utils/test_circular_buffer.py)
- [source/isaaclab/test/utils/test_delay_buffer.py](source/isaaclab/test/utils/test_delay_buffer.py)
- [source/isaaclab/test/utils/test_images.py](source/isaaclab/test/utils/test_images.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/cartpole_showcase/cartpole_camera/cartpole_camera_env.py](source/isaaclab_tasks/isaaclab_tasks/contrib/cartpole_showcase/cartpole_camera/cartpole_camera_env.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/__init__.py](source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/__init__.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/agents/rsl_rl_ppo_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/agents/rsl_rl_ppo_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/dr_legs_env.py](source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/dr_legs_env.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/hold_pose_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/hold_pose_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/mdp/observations.py](source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/mdp/observations.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/mdp/rewards.py](source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/mdp/rewards.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/walk_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/walk_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/drone_arl/mdp/observations.py](source/isaaclab_tasks/isaaclab_tasks/contrib/drone_arl/mdp/observations.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/stack/config/franka/stack_ik_rel_blueprint_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/stack/config/franka/stack_ik_rel_blueprint_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/stack/config/franka/stack_ik_rel_visuomotor_cosmos_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/stack/config/franka/stack_ik_rel_visuomotor_cosmos_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/stack/config/franka/stack_ik_rel_visuomotor_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/stack/config/franka/stack_ik_rel_visuomotor_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/cartpole/cartpole_direct_camera_env.py](source/isaaclab_tasks/isaaclab_tasks/core/cartpole/cartpole_direct_camera_env.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/cartpole/mdp/observations.py](source/isaaclab_tasks/isaaclab_tasks/core/cartpole/mdp/observations.py)
- [source/isaaclab_tasks/test/contrib/test_dr_legs_env_cfg.py](source/isaaclab_tasks/test/contrib/test_dr_legs_env_cfg.py)

</details>



This page documents the detailed design and implementation of observation, action, reward, and termination terms in Isaac Lab's manager-based reinforcement learning environments. These components define the interface between the simulation environment and RL algorithms, specifying how sensory data (observations), control commands (actions), learning objectives (rewards), and episode completion criteria (terminations) are structured, processed, and exposed.

---

## Overview and Scope

Manager-based RL environments in Isaac Lab expose observations, actions, rewards, and terminations through flexible modular terms grouped under managers. Each manager configures which terms to include, how to compose them, and optionally applies modifiers such as noise, buffering, or temporal history. This design allows custom combinations and preprocessing tailored to a specific robot task, leveraging Isaac Lab’s multi-backend architecture.

This page covers:

- Observation term functions, groups, modifiers, noise, and temporal history management via circular and delay buffers.
- Image-based (camera) observation handling, normalization, and frame stacking (`CameraFrameStack`).
- Action term types including joint-level, binary, surface gripper, task-space IK (Differential and Operational Space controllers), Pink IK, and thrust.
- Reward and termination term configuration, weighting, and execution semantics via `TerminationManager`.

Sources: `[source/isaaclab/isaaclab/envs/mdp/observations.py:6-10]()`, `[source/isaaclab/isaaclab/utils/images.py:6-18]()`, `[source/isaaclab/isaaclab/managers/termination_manager.py:6-45]()`

---

## Configuration Architecture for Observations, Actions, and Rewards

Isaac Lab uses declarative `configclasses` to define observations, actions, rewards, and terminations on a per-environment basis. These configurations instantiate runtime Manager classes which handle buffering, processing, and batching.

```mermaid
graph TB
    EnvCfg["ManagerBasedRLEnvCfg"]
    ObsCfg["ObservationsCfg"]
    ActCfg["ActionsCfg"]
    RewCfg["RewardsCfg"]
    DoneCfg["TerminationsCfg"]
    
    ObsGroup["ObservationGroupCfg (policy, critic)"]
    ObsTerm["ObservationTermCfg"]
    ActTerm["ActionTermCfg"]
    RewTerm["RewardTermCfg"]
    DoneTermCfg["TerminationTermCfg"]
    
    ObsMgr["ObservationManager"]
    ActMgr["ActionManager"]
    RewMgr["RewardManager"]
    DoneMgr["TerminationManager"]
    
    EnvCfg --> ObsCfg
    EnvCfg --> ActCfg
    EnvCfg --> RewCfg
    EnvCfg --> DoneCfg
    
    ObsCfg --> ObsGroup
    ObsGroup --> ObsTerm
    ActCfg --> ActTerm
    RewCfg --> RewTerm
    DoneCfg --> DoneTermCfg
    
    ObsCfg -.instantiate.-> ObsMgr
    ActCfg -.instantiate.-> ActMgr
    RewCfg -.instantiate.-> RewMgr
    DoneCfg -.instantiate.-> DoneMgr
```

- **EnvCfg** is the environment config class incorporating observation, action, reward, and termination groups.
- Multiple observation groups (e.g., `policy`, `critic`) allow different sensor data subsets.
- Each group contains multiple terms, each defined by a function and parameters.
- Terms instantiate lightweight classes implementing the runtime logic.

Sources: `[source/isaaclab/isaaclab/managers/manager_term_cfg.py:1-300]()`, `[source/isaaclab/isaaclab/envs/mdp/observations.py:8-10]()`, `[source/isaaclab/isaaclab/managers/observation_manager.py:28-64]()`, `[source/isaaclab/isaaclab/managers/termination_manager.py:23-45]()`

---

## Observation Terms

Observations specify what state data is provided to policies. Isaac Lab provides reusable observation functions capturing robotics states, configurable modifiers, noise models, and support for temporal sequence stacking.

### Observation Groups and Terms

Environment configs contain `ObservationGroups` (such as `policy` or `critic`) which aggregate multiple `ObservationTerms`.

Each `ObservationTermCfg` specifies:

- `func`: The callable function returning a batched tensor `(num_envs, ...)`.
- `params`: Dictionary of arguments, often including which asset/entity to observe.
- `modifiers` (optional): Ordered transformations like clipping, concatenation, or frame transforms.
- `noise` (optional): Sensor noise models.
- `history_length` (optional): How many previous observations to buffer for temporal history using underlying ring buffers like `CircularBuffer` or `DelayBuffer`.

Group settings can also control concatenation and corruption modes.

### Key Observation Functions

Functions in `isaaclab.envs.mdp.observations` namespace exemplify typical observation sources.

| Function Name     | Return Shape / Description                                           | Notes                          |
|-------------------|--------------------------------------------------------------------|--------------------------------|
| `base_pos_z`      | `(num_envs, 1)` root height (z) in world frame                     | Useful for locomotion          |
| `base_lin_vel`    | `(num_envs, 3)` root linear velocity in body frame                 | Locomotion velocity tracking   |
| `projected_gravity`| `(num_envs, 3)` gravity vector projected onto root body frame     | Orientation and balance cues   |
| `root_pos_w`      | `(num_envs, 3)` root position in environment/world frame           | Global position observation    |
| `root_quat_w`     | `(num_envs, 4)` root orientation quaternion in environment frame   | Rotation in quaternion form    |
| `body_pose_w`     | `(num_envs, 7 * num_bodies)` stacked body poses (pos + orientation)| Manipulation environments      |

These functions typically access articulation or rigid object data stored in the environment scene and convert to torch tensors as observations.

Sources: `[source/isaaclab/isaaclab/envs/mdp/observations.py:57-179]()`, `[source/isaaclab/isaaclab/utils/buffers/circular_buffer.py:16-48]()`, `[source/isaaclab/isaaclab/utils/buffers/delay_buffer.py:16-46]()`

### Image-Based Observations and Buffers

For image inputs from camera sensors:

- Observations retrieve camera outputs from sensor `data.output` fields.
- Camera data types can include RGB, depth, normals, and semantic segmentation.
- Images are normalized per modality using functions from `isaaclab.utils.images` (e.g., `normalize_rgb`, `normalize_depth`, `normalize_normals`) `[source/isaaclab/utils/images.py:67-167]()`.
- Frame stacking over multiple simulation steps is supported via `CameraFrameStack` and `CircularBuffer` `[source/isaaclab/isaaclab/utils/buffers/circular_buffer.py:16-31]()` to aggregate temporal frames into a single tensor without CPU-GPU synchronization bottlenecks.
- `DelayBuffer` manages delayed batched tensors (independent of actions or observations) with configurable `history_length`, `min_lag`, and per-batch `hold_prob` sampling `[source/isaaclab/isaaclab/utils/buffers/delay_buffer.py:16-63]()`.

Example flow in a camera-driven environment (`CartpoleCameraEnv`):

```python
images = camera.data.output[data_type].torch
images = normalize_camera_image(images, data_type)
obs = camera_frame_stack(images)
```

Sources: `[source/isaaclab/isaaclab/envs/mdp/observations.py:53-179]`, `[source/isaaclab/utils/images.py:20-167]`, `[source/isaaclab_tasks/isaaclab_tasks/core/cartpole/cartpole_direct_camera_env.py:23-65]`, `[source/isaaclab/isaaclab/utils/buffers/circular_buffer.py:16-120]`, `[source/isaaclab/isaaclab/utils/buffers/delay_buffer.py:16-120]()`

---

## Action Terms

Actions specify how the policy commands the robot or simulation actuators. Multiple `ActionTerm` classes encapsulate different control modalities.

### Joint-Based Actions

- **JointPositionAction** and **JointVelocityAction** directly control joint targets.
- **JointPositionToLimitsAction** rescales actions (typically `[-1, 1]` range) to soft joint limits.
- Optional exponential moving average filtering via **EMAJointPositionToLimitsAction** smooths out commands.

### Binary Joint Actions

- Designed for binary actuators like grippers.
- The `BinaryJointAction` base maps boolean or sign-based scalar input to discrete open/close joint commands specified in config expressions.
- Variants include `BinaryJointPositionAction`, `BinaryJointVelocityAction`, and absolute joint position variants.

### Surface Gripper Actions

- For vacuum or magnetic grippers implemented via `SurfaceGripper` assets.
- Actions set `-1.0` (open), `0.0` (closing), and `1.0` (closed) states.
- Binary surface gripper actions map policy output to discrete open/close commands.
- Requires `enable_scene_query_support=True` in `SimulationCfg` for proximity detection.

### Task-Space Inverse Kinematics Actions

#### DifferentialInverseKinematicsAction

- Maps low-dimensional task-space deltas to joint position targets via a Differential IK controller.
- Supports affine scaling and offset transforms on input actions before IK processing.
- Uses Jacobians relative to a specified body offset to compute joint movements.
- Includes clipping support to bound input actions.
- Applies the IK solution for desired end-effector pose updates.

#### OperationalSpaceControllerAction

- Similar task-space action type, using operational space control framework.
- Applies Cartesian wrench commands derived from actions for stable end-effector control.

#### PinkInverseKinematicsAction

- Integrates Pink IK library for multi-task IK.
- Parses action tensor corresponding to multiple pink IK tasks including hand joints.
- Configured with a controller config that specifies task chains, manipulated joints, and solver parameters.

### Thrust and Other Actions

- Thrust actions apply forces or torques (e.g., for drone multirotor environments).
- Actions can be extended with custom terms as needed by specific assets or environments.

### Action Processing Flow

```mermaid
graph LR
    PolicyOut["Policy Output [num_envs, action_dim]"]
    Clip["Action Clipping (if configured)"]
    ActionTermJoint["JointPositionAction.process_actions()"]
    ActionTermBinary["BinaryJointAction.process_actions()"]
    ActionTermSurface["SurfaceGripperAction.process_actions()"]
    ActionTermDiffIK["DifferentialInverseKinematicsAction.process_actions()"]
    ApplyActions["apply_actions()"]
    Asset["Articulation / SurfaceGripper / Other"]

    PolicyOut --> Clip
    Clip --> ActionTermJoint
    Clip --> ActionTermBinary
    Clip --> ActionTermSurface
    Clip --> ActionTermDiffIK
    ActionTermJoint --> ApplyActions
    ActionTermBinary --> ApplyActions
    ActionTermSurface --> ApplyActions
    ActionTermDiffIK --> ApplyActions
    ApplyActions --> Asset
```

Sources:
- Joint and binary action terms: `[source/isaaclab/isaaclab/envs/mdp/actions/binary_joint_actions.py:1-172]()`, `[source/isaaclab/isaaclab/envs/mdp/actions/joint_actions.py:1-110]()`
- Differential IK: `[source/isaaclab/isaaclab/envs/mdp/actions/task_space_actions.py:30-156]()`
- Pink IK actions: `[source/isaaclab/isaaclab/envs/mdp/actions/pink_task_space_actions.py:15-167]()`
- Surface grippers: `[source/isaaclab/isaaclab/envs/mdp/actions/surface_gripper_actions.py:1-105]()`

---

## Reward and Termination Terms

Rewards specify the scalar feedback that drives learning and are defined as weighted sums of individual reward terms specified by the `RewardTermCfg` class. Terminations determine episode completion signals (`dones`, `truncated`, `terminated`) via the `TerminationManager`.

### Reward Term Configuration

Each reward term is defined by:

| Attribute | Type                  | Description                                   |
|-----------|-----------------------|-----------------------------------------------|
| `func`    | Callable              | Function returning `(num_envs,)` reward values |
| `weight`  | float                 | Scalar multiplier                             |
| `params`  | dict                  | Keyword arguments passed to the function      |

The total reward is computed as the sum of all weighted terms after applying any curriculum-based modifications.

### Termination Manager Semantics

The `TerminationManager` computes environment termination signals as the union (logical OR) of individual termination terms `[source/isaaclab/isaaclab/managers/termination_manager.py:23-45]()`:
- **Time-out (`_truncated_buf`)**: External conditions such as reaching maximum episode length (`time_out` function in `isaaclab.envs.mdp.terminations`) `[source/isaaclab/isaaclab/envs/mdp/terminations.py:32-34]()`.
- **Terminated (`_terminated_buf`)**: Internal task states such as task success, robot falling, bad orientation (`bad_orientation`, `joint_pos_out_of_limit`, etc.) `[source/isaaclab/isaaclab/envs/mdp/terminations.py:66-104]()`.

Sources: `[source/isaaclab/isaaclab/managers/manager_term_cfg.py:186-213]()`, `[source/isaaclab/isaaclab/envs/mdp/curriculums.py:24-47]()`, `[source/isaaclab/isaaclab/managers/termination_manager.py:23-124]`, `[source/isaaclab/isaaclab/envs/mdp/terminations.py:32-140]()`

---

## Data Flow: From Sensors to Observations

Observation terms often obtain data directly from simulation sensors such as cameras or raycasters.

```mermaid
graph LR
    Sensor["Sensor (Camera, RayCaster)"]
    SensorData["Sensor.data (torch.Tensor)"]
    ObsFunc["Observation Function (e.g. base_pos_z)"]
    ObsTermObj["ObservationTerm Instance"]
    ObsMgr["ObservationManager"]
    Policy["RL Policy"]

    Sensor -- "update()" --> SensorData
    SensorData -- "read" --> ObsFunc
    ObsFunc -- "return tensor" --> ObsTermObj
    ObsTermObj -- "concat/modify" --> ObsMgr
    ObsMgr -- "provides obs dict" --> Policy
```

- Sensors update asynchronously every simulation step.
- Observation functions extract specific measurements or images from sensor data.
- ObservationManager concatenates or stacks terms into the final observation fed to the agent.

Sources: `[source/isaaclab/isaaclab/envs/mdp/observations.py:23-60]()`, `[source/isaaclab/isaaclab/managers/observation_manager.py:55-65]()`

---

## Summary

This modular architecture for observations, actions, rewards, and terminations in Isaac Lab provides:

- A flexible system for defining robot sensor data and control commands as composable terms.
- Support for noisy, clipped, filtered, and temporally stacked observations via `CircularBuffer` and `DelayBuffer`.
- Multiple control modalities including joint-level, binary, IK-based, and task-space thrust actions.
- Weighted and curriculum-modifiable reward functions to guide learning.
- Robust termination handling via `TerminationManager` separating timeouts from task terminations.
- Close integration with sensors and simulation assets for consistent data flow.

Together, these components enable building sophisticated and flexible RL environments tailored to complex robotics simulation tasks.

---

## Sources

- `source/isaaclab/isaaclab/envs/mdp/observations.py:1-179`
- `source/isaaclab/isaaclab/utils/images.py:1-167`
- `source/isaaclab/isaaclab/utils/buffers/circular_buffer.py:1-141`
- `source/isaaclab/isaaclab/utils/buffers/delay_buffer.py:1-120`
- `source/isaaclab/isaaclab/envs/mdp/terminations.py:1-140`
- `source/isaaclab/isaaclab/managers/termination_manager.py:1-124`
- `source/isaaclab/isaaclab/envs/mdp/actions/binary_joint_actions.py:1-172`
- `source/isaaclab/isaaclab/envs/mdp/actions/task_space_actions.py:1-156`
- `source/isaaclab/isaaclab/envs/mdp/actions/pink_task_space_actions.py:1-167`
- `source/isaaclab_tasks/isaaclab_tasks/core/cartpole/cartpole_direct_camera_env.py:20-66`
- `source/isaaclab/isaaclab/managers/manager_term_cfg.py:1-300`
- `source/isaaclab/isaaclab/managers/observation_manager.py:28-64`
- `source/isaaclab/isaaclab/managers/action_manager.py:20-50`
- `source/isaaclab/isaaclab/managers/recorder_manager.py:27-69`
- `source/isaaclab/isaaclab/envs/mdp/curriculums.py:20-60`

---

# Page: Pre-built Task Environments

# Pre-built Task Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/benchmarks/README.md](docs/source/_static/benchmarks/README.md)
- [docs/source/_static/benchmarks/coverage-configurations.csv](docs/source/_static/benchmarks/coverage-configurations.csv)
- [docs/source/_static/benchmarks/coverage-environments.csv](docs/source/_static/benchmarks/coverage-environments.csv)
- [docs/source/_static/benchmarks/coverage-observed-profiles.csv](docs/source/_static/benchmarks/coverage-observed-profiles.csv)
- [docs/source/_static/benchmarks/environment-performance-develop.csv](docs/source/_static/benchmarks/environment-performance-develop.csv)
- [docs/source/_static/benchmarks/environment-performance-release.csv](docs/source/_static/benchmarks/environment-performance-release.csv)
- [docs/source/_static/css/environment-browser.css](docs/source/_static/css/environment-browser.css)
- [docs/source/_static/css/environment-browser.js](docs/source/_static/css/environment-browser.js)
- [docs/source/api/lab/isaaclab.sim.rst](docs/source/api/lab/isaaclab.sim.rst)
- [scripts/tools/test/test_train_and_publish_checkpoints.py](scripts/tools/test/test_train_and_publish_checkpoints.py)
- [scripts/tools/train_and_publish_checkpoints.py](scripts/tools/train_and_publish_checkpoints.py)
- [source/isaaclab_assets/isaaclab_assets/robots/so101.py](source/isaaclab_assets/isaaclab_assets/robots/so101.py)
- [source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py](source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py)
- [source/isaaclab_rl/test/test_pretrained_checkpoint.py](source/isaaclab_rl/test/test_pretrained_checkpoint.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/keyboard/keyboards/keyboard_pool.py](source/isaaclab_tasks/isaaclab_tasks/contrib/keyboard/keyboards/keyboard_pool.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/keyboard/mdp/__init__.pyi](source/isaaclab_tasks/isaaclab_tasks/contrib/keyboard/mdp/__init__.pyi)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/keyboard/mdp/commands/typing_commands.py](source/isaaclab_tasks/isaaclab_tasks/contrib/keyboard/mdp/commands/typing_commands.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/keyboard/mdp/events.py](source/isaaclab_tasks/isaaclab_tasks/contrib/keyboard/mdp/events.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/keyboard/so101_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/keyboard/so101_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/locomanip_pick_place/fixed_base_upper_body_ik_g1_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/locomanip_pick_place/fixed_base_upper_body_ik_g1_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/locomanip_pick_place/locomanipulation_g1_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/locomanip_pick_place/locomanipulation_g1_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/pick_place/exhaustpipe_gr1t2_base_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/pick_place/exhaustpipe_gr1t2_base_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/pick_place/exhaustpipe_gr1t2_pink_ik_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/pick_place/exhaustpipe_gr1t2_pink_ik_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/pick_place/nutpour_gr1t2_base_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/pick_place/nutpour_gr1t2_base_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/pick_place/nutpour_gr1t2_pink_ik_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/pick_place/nutpour_gr1t2_pink_ik_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/pick_place/pickplace_gr1t2_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/pick_place/pickplace_gr1t2_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/pick_place/pickplace_gr1t2_waist_enabled_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/pick_place/pickplace_gr1t2_waist_enabled_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/pick_place/pickplace_unitree_g1_inspire_hand_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/pick_place/pickplace_unitree_g1_inspire_hand_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/reach/config/franka/__init__.py](source/isaaclab_tasks/isaaclab_tasks/contrib/reach/config/franka/__init__.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/reach/config/franka/ik_abs_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/reach/config/franka/ik_abs_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/shoelace/shoelace_constants.py](source/isaaclab_tasks/isaaclab_tasks/contrib/shoelace/shoelace_constants.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/shoelace/shoelace_physics.py](source/isaaclab_tasks/isaaclab_tasks/contrib/shoelace/shoelace_physics.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/stack/config/franka/stack_ik_abs_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/stack/config/franka/stack_ik_abs_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/stack/config/galbot/stack_joint_pos_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/stack/config/galbot/stack_joint_pos_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/stack/config/galbot/stack_rmp_rel_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/stack/config/galbot/stack_rmp_rel_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/stack/config/so101/stack_ik_abs_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/stack/config/so101/stack_ik_abs_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/stack/config/so101/stack_joint_pos_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/stack/config/so101/stack_joint_pos_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/stack/config/so101/stack_joint_teleop_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/stack/config/so101/stack_joint_teleop_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/stack/stack_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/contrib/stack/stack_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/cabinet/cabinet_direct_env.py](source/isaaclab_tasks/isaaclab_tasks/core/cabinet/cabinet_direct_env.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/cabinet/cabinet_direct_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/core/cabinet/cabinet_direct_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/cabinet/cabinet_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/core/cabinet/cabinet_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/cabinet/config/franka/cabinet_direct_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/core/cabinet/config/franka/cabinet_direct_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/cabinet/config/franka/joint_pos_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/core/cabinet/config/franka/joint_pos_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/cartpole/__init__.py](source/isaaclab_tasks/isaaclab_tasks/core/cartpole/__init__.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/handover/handover_common.py](source/isaaclab_tasks/isaaclab_tasks/core/handover/handover_common.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/handover/handover_env.py](source/isaaclab_tasks/isaaclab_tasks/core/handover/handover_env.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/handover/handover_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/core/handover/handover_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/handover/handover_manager_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/core/handover/handover_manager_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/handover/mdp/commands.py](source/isaaclab_tasks/isaaclab_tasks/core/handover/mdp/commands.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/handover/mdp/commands_cfg.py](source/isaaclab_tasks/isaaclab_tasks/core/handover/mdp/commands_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/reach/config/franka/__init__.py](source/isaaclab_tasks/isaaclab_tasks/core/reach/config/franka/__init__.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/reach/config/franka/agents/rsl_rl_ppo_cfg.py](source/isaaclab_tasks/isaaclab_tasks/core/reach/config/franka/agents/rsl_rl_ppo_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/reach/config/franka/franka_reach_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/core/reach/config/franka/franka_reach_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/reach/config/franka/franka_reach_osc_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/core/reach/config/franka/franka_reach_osc_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/reorient/config/allegro_hand/allegro_hand_common.py](source/isaaclab_tasks/isaaclab_tasks/core/reorient/config/allegro_hand/allegro_hand_common.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/reorient/config/allegro_hand/allegro_hand_direct_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/core/reorient/config/allegro_hand/allegro_hand_direct_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/reorient/config/allegro_hand/allegro_hand_manager_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/core/reorient/config/allegro_hand/allegro_hand_manager_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/reorient/config/shadow_hand/feature_extractor.py](source/isaaclab_tasks/isaaclab_tasks/core/reorient/config/shadow_hand/feature_extractor.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/reorient/config/shadow_hand/shadow_hand_camera_manager_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/core/reorient/config/shadow_hand/shadow_hand_camera_manager_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/reorient/config/shadow_hand/shadow_hand_direct_camera_env.py](source/isaaclab_tasks/isaaclab_tasks/core/reorient/config/shadow_hand/shadow_hand_direct_camera_env.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/reorient/config/shadow_hand/shadow_hand_direct_camera_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/core/reorient/config/shadow_hand/shadow_hand_direct_camera_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/reorient/config/shadow_hand/shadow_hand_direct_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/core/reorient/config/shadow_hand/shadow_hand_direct_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/reorient/reorient_direct_env.py](source/isaaclab_tasks/isaaclab_tasks/core/reorient/reorient_direct_env.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/reorient/reorient_manager_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/core/reorient/reorient_manager_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/reorient/utils.py](source/isaaclab_tasks/isaaclab_tasks/core/reorient/utils.py)
- [source/isaaclab_tasks/isaaclab_tasks/utils/presets.py](source/isaaclab_tasks/isaaclab_tasks/utils/presets.py)
- [source/isaaclab_tasks/test/contrib/contrib_env_test_utils.py](source/isaaclab_tasks/test/contrib/contrib_env_test_utils.py)
- [source/isaaclab_tasks/test/contrib/test_shoelace.py](source/isaaclab_tasks/test/contrib/test_shoelace.py)
- [source/isaaclab_tasks/test/core/test_handover_env.py](source/isaaclab_tasks/test/core/test_handover_env.py)
- [source/isaaclab_tasks/test/core/test_reach_franka_presets.py](source/isaaclab_tasks/test/core/test_reach_franka_presets.py)
- [source/isaaclab_tasks/test/core/test_reorient_utils.py](source/isaaclab_tasks/test/core/test_reorient_utils.py)
- [source/isaaclab_tasks/test/core/test_shadow_hand_camera_presets.py](source/isaaclab_tasks/test/core/test_shadow_hand_camera_presets.py)
- [tools/docs/media/capture_quickstart.py](tools/docs/media/capture_quickstart.py)
- [tools/docs/media/generate_quickstart.sh](tools/docs/media/generate_quickstart.sh)
- [tools/environ_docs.py](tools/environ_docs.py)
- [tools/test/test_environ_docs.py](tools/test/test_environ_docs.py)
- [tools/update_environments_rst.py](tools/update_environments_rst.py)

</details>



This page surveys the pre-built reinforcement learning (RL) and imitation learning (IL) task environments available in the `isaaclab_tasks` extension. These environments cover diverse robotics domains including classic control, robotic manipulation (reach, lift, stack, cabinet), dexterous manipulation (reorient), velocity locomotion across flat and rough terrains, bipedal balancing (`dr_legs`), multi-robot handovers, keyboard/SO101 teleoperation, and whole-body locomanipulation. They support multiple physics backends (PhysX, OVPhysX, Newton variants such as MJWarp and Kamino), varied action spaces, and multi-framework RL integrations (`rsl_rl`, `rl_games`, `skrl`, `sb3`, `torchrl`, and `rlinf`). Both manager-based (`ManagerBasedRLEnv`) and direct (`DirectRLEnv`) environment styles are featured.

---

## Task Organization and Architecture

Isaac Lab task environments are implemented primarily within the `isaaclab_tasks` extension and organized into distinct subpackages:

- **Core Environments (`isaaclab_tasks.core`):** Stable master workflows and standard benchmark environments such as cartpole, reach, lift, stack, cabinet, reorient, and velocity locomotion [tools/environ_docs.py:70-75]().
- **Contributed Environments (`isaaclab_tasks.contrib`):** Community-contributed packages, specialized hardware environments (e.g., Disney Robotics legs, Unitree G1/H1 locomanipulation, SO101 keyboard typing), and experimental workflows [tools/environ_docs.py:70-75]().
- **Documentation Environment Browser:** A dynamic web UI embedded in the documentation that surfaces registered tasks, preview imagery, and CLI command generation [docs/source/_static/css/environment-browser.js:11-19]().

Isaac Lab registers each environment in the `gymnasium` registry during package initialization (`__init__.py`) using `gym.register()`. Registrations attach metadata via `kwargs`, including `env_cfg_entry_point` (a fully qualified path to a configuration class) and optional policy training configurations [tools/environ_docs.py:30-40]().

### Task Registration and Configuration Loading Flow

```mermaid
graph TB
    subgraph Registration ["Gymnasium Registration Space"]
        Register["gym.register()"]
        EntryPoint[""entry_point": ManagerBasedRLEnv`]
        EnvCfg[""env_cfg_entry_point": FrankaReachEnvCfg`]
        Register --> EntryPoint
        Register --> EnvCfg
    end

    subgraph Runtime ["Code Entity Execution Space"]
        GymMake["gym.make('Isaac-Reach-Franka')"]
        LoadCfg["load_cfg_from_registry()"]
        Resolve["resolve_presets()"]
        Instantiate["ManagerBasedRLEnv"]
        GymMake --> LoadCfg
        LoadCfg --> Resolve
        Resolve --> Instantiate
    end

    EnvCfg -.-> LoadCfg
```

**Explanation:**
- Tasks register with `gym.register()`, binding environment IDs to configuration entry points [tools/environ_docs.py:30-40]().
- At runtime, `gym.make()` invokes configuration loaders to parse environment parameters, resolve Hydra/preset overrides, and instantiate the environment class.

Sources:
- [source/isaaclab_tasks/isaaclab_tasks/core/reach/config/franka/franka_reach_env_cfg.py:30-50]()
- [tools/environ_docs.py:30-40]()

---

## Core Pre-built Task Suites

### Classic Control Tasks

Classic control environments replicate MuJoCo-style benchmarks adapted for GPU-accelerated tensor simulation:

| Task ID | Workflow Style | Description |
| :--- | :--- | :--- |
| `Isaac-Cartpole` / `Isaac-Cartpole-Direct` | Manager / Direct | Pole balancing on a linear cart base [docs/source/_static/css/environment-browser.js:17-18]() |
| `Isaac-Ant` / `Isaac-Ant-Direct` | Manager / Direct | Quadruped forward locomotion [docs/source/_static/css/environment-browser.js:15-16]() |
| `Isaac-Humanoid` / `Isaac-Humanoid-Direct` | Manager / Direct | Bipedal humanoid running and balancing |

Cartpole variants support camera-based observations for visuomotor learning with pluggable rendering pipelines [docs/source/_static/css/environment-browser.js:19](). These tasks operate across PhysX, Newton (Kamino and MJWarp), and OVPhysX backends.

Sources:
- [docs/source/_static/css/environment-browser.js:15-19]()

### Manipulation Tasks

Fixed-base robotic arm manipulation suites model precision pick-and-place, insertion, and tool use:

- **Reach (`Isaac-Reach-*`):** End-effector pose reaching using Franka, UR10, or OpenArm robots [source/isaaclab_tasks/test/core/test_reach_franka_presets.py:27-95](). Supports joint position control, differential IK (`diffik`, `diffik_abs`), and Newton analytical IK (`newton_ik`) [source/isaaclab_tasks/isaaclab_tasks/core/reach/config/franka/franka_reach_env_cfg.py:52-95]().
- **Lift (`Isaac-Lift-*`):** Pick-and-place lifting tasks featuring rigid objects and soft bodies (`Isaac-Lift-Soft-Franka`) requiring tetrahedralization extras [tools/environ_docs.py:75-78]().
- **Stack (`Isaac-Stack-*`):** Bounding cube and block stacking tasks across Franka, UR10, and Galbot configurations with absolute/relative IK or visuomotor actions [tools/environ_docs.py:106-133]().
- **Cabinet (`Isaac-Cabinet-*`):** Articulated Sektion cabinet drawer and door opening [source/isaaclab_tasks/isaaclab_tasks/core/cabinet/cabinet_env_cfg.py:46-77]().

#### Manipulation Scene & Action Mapping

```mermaid
graph LR
    subgraph TaskConfig ["Configuration Space"]
        FrankaCfg["FrankaReachEnvCfg"]
        ActionCfg["FrankaArmActionCfg"]
        SimCfg["CabinetSimCfg"]
    end

    subgraph RuntimeEntities ["Code Execution Entities"]
        Scene["InteractiveScene"]
        Robot["Articulation: FRANKA_PANDA_CFG"]
        Solver["NewtonCfg / PhysxCfg"]
    end

    FrankaCfg --> ActionCfg
    FrankaCfg --> Scene
    ActionCfg --> Robot
    SimCfg --> Solver
```

Sources:
- [source/isaaclab_tasks/isaaclab_tasks/core/reach/config/franka/franka_reach_env_cfg.py:52-164]()
- [source/isaaclab_tasks/isaaclab_tasks/core/cabinet/cabinet_env_cfg.py:46-135]()

### Dexterous Manipulation Tasks

Dexterous environments evaluate multi-fingered hand control (Allegro Hand, Shadow Hand):
- **Reorient Cube (`Isaac-Reorient-Cube-*`):** Object rotation in-hand using tactile sensing and fingertip force feedback.
- **Handover (`Isaac-Handover-*`):** Dual-arm or multi-robot cooperative object transfer between agents [source/isaaclab_tasks/isaaclab_tasks/core/handover/handover_env_cfg.py]().

Sources:
- [source/isaaclab_tasks/isaaclab_tasks/core/handover/handover_env_cfg.py]()

### Locomotion Tasks

Legged robot velocity tracking tasks operate on flat and procedural rough terrains:
- **Velocity Flat / Rough (`Isaac-Velocity-*`):** Quadruped and bipedal locomotion (Anymal, Unitree Go2, Unitree H1) utilizing height-scanner ray-casting sensors and domain-randomized contact parameters.

Sources:
- [source/isaaclab_tasks/isaaclab_tasks/core/velocity/velocity_env_cfg.py:1-193]()

### Contributed and Experimental Suites (`isaaclab_tasks.contrib`)

- **DR Legs (`IsaacContrib-DrLegs-*`):** Closed-loop bipedal control for Disney Robotics legs utilizing specialized Newton Kamino solvers [source/isaaclab_tasks/isaaclab_tasks/contrib/dr_legs/hold_pose_env_cfg.py:20-180]().
- **Locomanipulation (`IsaacContrib-PickPlace-Locomanipulation-*`):** Whole-body G1 humanoid picking and placing combining locomotion root command retargeting, Pink IK upper-body controllers, and OpenXR hand teleoperation pipelines [source/isaaclab_tasks/isaaclab_tasks/contrib/locomanip_pick_place/locomanipulation_g1_env_cfg.py:36-160]().
- **Keyboard / SO101 (`IsaacContrib-Stack-Cube-SO101-*`):** Low-cost arm typing and manipulation tasks driven by keyboard or space-mouse teleoperation presets [tools/environ_docs.py:128-130]().

Sources:
- [source/isaaclab_tasks/isaaclab_tasks/contrib/locomanip_pick_place/locomanipulation_g1_env_cfg.py:36-160]()
- [tools/environ_docs.py:128-130]()

---

## Environment Browser (Docs)

The documentation embeds an interactive environment browser (`docs/source/_static/css/environment-browser.js`) generated via internal documentation helpers (`tools/environ_docs.py`) [tools/environ_docs.py:6-12](). 

### Browser Architecture and UI Flow

```mermaid
graph TB
    subgraph Tooling ["Documentation Generation"]
        GymReg["gym.registry"]
        EnvDocs["tools/environ_docs.py"]
        JsGen["environment-browser.js"]
        GymReg --> EnvDocs
        EnvDocs --> JsGen
    end

    subgraph BrowserUI ["Interactive Web UI"]
        Search["Task Search & Filter"]
        PhysicsSel["Physics Backend Selector"]
        RenderSel["Renderer Selector"]
        CmdBuilder["uv run isaaclab Command Generator"]
        Search --> CmdBuilder
        PhysicsSel --> CmdBuilder
        RenderSel --> CmdBuilder
    end

    JsGen -.-> BrowserUI
```

**Explanation:**
- `tools/environ_docs.py` parses Gym registry metadata, RL library entry points, and preset configurations [tools/environ_docs.py:6-12]().
- It generates the JavaScript dataset consumed by the environment browser UI, allowing users to interactively filter environments and copy ready-to-execute `uv run isaaclab` commands [docs/source/_static/css/environment-browser.js:11-19]().

Sources:
- [tools/environ_docs.py:6-12]()
- [docs/source/_static/css/environment-browser.js:11-19]()

---

## Technical Details of Environment Implementation

### Configuration Classes and Preset Resolution

Pre-built tasks define configurations as subclasses of `ManagerBasedRLEnvCfg` or `DirectRLEnvCfg`. They make extensive use of composable configuration fragments and `PresetCfg` classes [source/isaaclab_tasks/isaaclab_tasks/core/reach/config/franka/franka_reach_env_cfg.py:52-95]().

```python
@configclass
class FrankaArmActionCfg(PresetCfg):
    joint_pos: mdp.JointPositionActionCfg = mdp.JointPositionActionCfg(...)
    diffik: DifferentialInverseKinematicsActionCfg = DifferentialInverseKinematicsActionCfg(...)
    newton_ik: NewtonInverseKinematicsActionCfg = NewtonInverseKinematicsActionCfg(...)
    default: mdp.JointPositionActionCfg = joint_pos
```

Sources:
- [source/isaaclab_tasks/isaaclab_tasks/core/reach/config/franka/franka_reach_env_cfg.py:52-95]()

### Manager-Based Data Flow

During execution, `ManagerBasedRLEnv` orchestrates modular manager subsystems:

1. **Scene Construction (`InteractiveScene`):** Spawns articulated robots, objects, and terrains based on `SceneCfg` [source/isaaclab_tasks/isaaclab_tasks/core/cabinet/cabinet_env_cfg.py:156-193]().
2. **Action Parsing (`ActionManager`):** Translates policy actions into joint commands or task-space IK velocities.
3. **Observation Collection (`ObservationManager`):** Aggregates sensor outputs, frame transforms, and noise models.
4. **Reward & Termination Evaluation (`RewardManager`, `TerminationManager`):** Computes scalar reward signals and episode termination conditions.
5. **Event Dispatch (`EventManager`):** Handles domain randomization and reset event terms.

Sources:
- [source/isaaclab_tasks/isaaclab_tasks/core/cabinet/cabinet_env_cfg.py:156-193]()

---

# Page: Creating Custom Environments

# Creating Custom Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/tutorials/tutorial_policy_inference_in_usd.jpg](docs/source/_static/tutorials/tutorial_policy_inference_in_usd.jpg)
- [docs/source/concepts/warp_environments.rst](docs/source/concepts/warp_environments.rst)
- [docs/source/features/hydra.rst](docs/source/features/hydra.rst)
- [docs/source/how-to/create_direct_rl_env.rst](docs/source/how-to/create_direct_rl_env.rst)
- [docs/source/overview/core-concepts/physical-backends/direct-api-access/index.rst](docs/source/overview/core-concepts/physical-backends/direct-api-access/index.rst)
- [docs/source/overview/core-concepts/physical-backends/index.rst](docs/source/overview/core-concepts/physical-backends/index.rst)
- [docs/source/overview/core-concepts/physical-backends/joint_and_body_ordering.rst](docs/source/overview/core-concepts/physical-backends/joint_and_body_ordering.rst)
- [docs/source/overview/core-concepts/physical-backends/newton/warp-env-migration.rst](docs/source/overview/core-concepts/physical-backends/newton/warp-env-migration.rst)
- [docs/source/overview/core-concepts/physical-backends/ovphysx/index.rst](docs/source/overview/core-concepts/physical-backends/ovphysx/index.rst)
- [docs/source/overview/core-concepts/physical-backends/physx/index.rst](docs/source/overview/core-concepts/physical-backends/physx/index.rst)
- [scripts/tutorials/03_envs/create_cartpole_base_env.py](scripts/tutorials/03_envs/create_cartpole_base_env.py)
- [scripts/tutorials/03_envs/create_cube_base_env.py](scripts/tutorials/03_envs/create_cube_base_env.py)
- [scripts/tutorials/03_envs/create_quadruped_base_env.py](scripts/tutorials/03_envs/create_quadruped_base_env.py)
- [scripts/tutorials/03_envs/policy_inference_in_usd.py](scripts/tutorials/03_envs/policy_inference_in_usd.py)
- [scripts/tutorials/03_envs/run_cartpole_rl_env.py](scripts/tutorials/03_envs/run_cartpole_rl_env.py)
- [scripts/tutorials/05_controllers/run_diff_ik.py](scripts/tutorials/05_controllers/run_diff_ik.py)
- [scripts/tutorials/05_controllers/run_osc.py](scripts/tutorials/05_controllers/run_osc.py)
- [scripts/tutorials/07_visualizers/run_tiled_camera_visualizer.py](scripts/tutorials/07_visualizers/run_tiled_camera_visualizer.py)
- [source/isaaclab/isaaclab/app/__init__.pyi](source/isaaclab/isaaclab/app/__init__.pyi)
- [source/isaaclab/isaaclab/app/logging_utils.py](source/isaaclab/isaaclab/app/logging_utils.py)
- [source/isaaclab/isaaclab/app/sim_launcher.py](source/isaaclab/isaaclab/app/sim_launcher.py)
- [source/isaaclab/test/app/test_launch_simulation_require_kit.py](source/isaaclab/test/app/test_launch_simulation_require_kit.py)
- [source/isaaclab/test/controllers/test_differential_ik.py](source/isaaclab/test/controllers/test_differential_ik.py)
- [source/isaaclab/test/visualizers/test_streaming_view.py](source/isaaclab/test/visualizers/test_streaming_view.py)
- [source/isaaclab_rl/test/test_template_generator.py](source/isaaclab_rl/test/test_template_generator.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/cartpole/cartpole_direct_camera_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/core/cartpole/cartpole_direct_camera_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/cartpole/cartpole_manager_camera_env_cfg.py](source/isaaclab_tasks/isaaclab_tasks/core/cartpole/cartpole_manager_camera_env_cfg.py)
- [source/isaaclab_tasks/isaaclab_tasks/utils/__init__.pyi](source/isaaclab_tasks/isaaclab_tasks/utils/__init__.pyi)
- [source/isaaclab_tasks/isaaclab_tasks/utils/hydra.py](source/isaaclab_tasks/isaaclab_tasks/utils/hydra.py)
- [source/isaaclab_tasks/isaaclab_tasks/utils/parse_cfg.py](source/isaaclab_tasks/isaaclab_tasks/utils/parse_cfg.py)
- [source/isaaclab_tasks/test/core/test_distributed_device_resolution.py](source/isaaclab_tasks/test/core/test_distributed_device_resolution.py)
- [source/isaaclab_tasks/test/core/test_hydra.py](source/isaaclab_tasks/test/core/test_hydra.py)
- [source/isaaclab_tasks/test/core/test_preset_kit_decision.py](source/isaaclab_tasks/test/core/test_preset_kit_decision.py)
- [source/isaaclab_tasks/test/core/test_runtime_compatibility.py](source/isaaclab_tasks/test/core/test_runtime_compatibility.py)
- [source/isaaclab_tasks/test/core/test_sim_launcher_visualizer_intent.py](source/isaaclab_tasks/test/core/test_sim_launcher_visualizer_intent.py)
- [tools/template/cli.py](tools/template/cli.py)
- [tools/template/common.py](tools/template/common.py)
- [tools/template/templates/agents/rsl_rl_distillation_cfg](tools/template/templates/agents/rsl_rl_distillation_cfg)
- [tools/template/templates/agents/rsl_rl_ppo_cfg](tools/template/templates/agents/rsl_rl_ppo_cfg)
- [tools/template/templates/external/README.md](tools/template/templates/external/README.md)
- [tools/template/templates/tasks/__init__task](tools/template/templates/tasks/__init__task)

</details>



This page provides a comprehensive technical guide for creating custom task environments within Isaac Lab. It covers the key concepts, data flow, configuration patterns, registration steps, the command line interface (CLI) override system, using presets, and the project template generator for streamlined environment development. The information applies to both Manager-Based and Direct environment workflows.

---

## Overview of Workflows

Isaac Lab supports two primary workflows to create custom environments:

| Workflow       | Base Class            | Style            | Use Case                                                      |
|----------------|-----------------------|------------------|---------------------------------------------------------------|
| **Manager-Based** | `ManagerBasedRLEnv`     | Declarative      | Define environments through configuration classes with modular "terms" for actions, observations, rewards, etc. Ideal for complex tasks, rapid prototyping, and RL research. |
| **Direct**     | `DirectRLEnv` or `DirectMARLEnv` | Imperative      | Implement environment logic imperatively in Python methods. Suitable for performance-critical or multi-agent tasks requiring fine control over simulation stepping. |

Both workflows rely on written config classes describing the environment, but Manager-Based enforces a modular "manager" pattern, while Direct offers low-level explicit control of simulation stepping and action application.

Sources: [scripts/tutorials/03_envs/create_quadruped_base_env.py:47-52](), [scripts/tutorials/03_envs/create_cube_base_env.py:43-50]()

---

## Using the Project Template Generator

To start a custom environment project, Isaac Lab provides a project template generator in `tools/template/`. This tool scaffolds a full Isaac Lab project or task family, including boilerplate environment, MDP terms, registrations, and agent configs for multiple RL libraries.

### Running the Generator

Use the included `isaaclab.sh` shell script to invoke the generator:

```bash
./isaaclab.sh -p tools/template/generator.py
```

Interactive prompts (or CLI args) guide you through:

- Task type: **External** (standalone project folder) or **Internal** (within `source/isaaclab_tasks`)
- Workflow: Manager-based or Direct (single-agent or multi-agent)
- RL libraries: Choose which agent configs (e.g., `rsl_rl`, `skrl`, `rl_games`) to generate

### Generated Artifacts

- Standard Python package structure with `__init__.py` files for tasks and agents
- Gymnasium-compatible task registration code automatically wired up
- Agent config files per selected RL libraries and algorithms
- Scene and environment config files in convention-based folders, e.g., `config/cartpole`
- VS Code and editor setup files for IDE integration
- Git repo initialized with an initial commit

This scaffolding streamlines environment creation and ensures consistency with Isaac Lab's ecosystem and conventions.

Sources: [tools/template/generator.py:20-153](), [tools/template/cli.py:35-100](), [tools/template/templates/external/README.md:1-50]()

---

## Defining Custom Environments

Creating a custom environment involves writing configuration classes, optionally custom environment classes, and registering the task.

### 1. Configuration Classes

Environment configurations are Python classes decorated with `@configclass` which declare static settings for assets, simulation, observations, actions, rewards, etc.

- **Scene Configuration:** Defines the scene elements such as robots, objects, and lights. Usually subclass `InteractiveSceneCfg` or a task-specific base scene.

```python
@configclass
class MySceneCfg(InteractiveSceneCfg):
    # Include a ground plane asset
    ground = AssetBaseCfg(prim_path="/World/ground", spawn=sim_utils.GroundPlaneCfg())
    # Use a robot articulation from assets
    robot: ArticulationCfg = ANYMAL_C_CFG.replace(prim_path="{ENV_REGEX_NS}/Robot")
```

- **MDP Configuration:** Defines actions, observations, rewards, terminations, and events as composable "terms" typically instantiated in config classes:

```python
@configclass
class ActionsCfg:
    joint_pos: JointPositionActionCfg = JointPositionActionCfg()
    # Customize this as needed

@configclass
class ObservationsCfg:
    joint_pos: ObservationTerm = ObservationTerm(func=some_func)

@configclass
class EnvCfg(ManagerBasedRLEnvCfg):
    scene: MySceneCfg = MySceneCfg()
    actions: ActionsCfg = ActionsCfg()
    observations: ObservationsCfg = ObservationsCfg()
```

This declarative setup allows for configuring discrete environment aspects modularly.

Sources: [scripts/tutorials/03_envs/create_quadruped_base_env.py:81-119](), [scripts/tutorials/03_envs/create_quadruped_base_env.py:127-157]()

### 2. Custom Action Terms (Direct Workflow)

In the direct workflow, you can implement your own action terms by subclassing `ActionTerm`. Key methods:

- `process_actions(actions: torch.Tensor)` runs once per environment step to interpret raw input actions.
- `apply_actions()` runs at each simulation substep to apply those processed actions to the robot or simulation.

Example partial implementation of a PD controller in an action term:

```python
class CubeActionTerm(ActionTerm):
    def process_actions(self, actions: torch.Tensor):
        self._raw_actions[:] = actions
        self._processed_actions[:] = actions

    def apply_actions(self):
        pos_error = self._processed_actions - (self._asset.data.root_pos_w - self._env.scene.env_origins)
        self._vel_command[:, :3] = self.p_gain * pos_error
        self._asset.write_root_velocity_to_sim(self._vel_command)
```

This provides flexibility for highly customized actuation control.

Sources: [scripts/tutorials/03_envs/create_cube_base_env.py:72-137]()

### 3. Environment Registration

For your environment to be discoverable via standard Gymnasium `gym.make()`, you must register it. The template generator handles this by rendering registration code into package `__init__.py` files automatically.

Registrations use the Gym registry with the key `id` and parameter `env_entry_point_cfg` pointing to the environment's config class, enabling consistent resolution and CLI overrides.

Sources: [tools/template/generator.py:142-150](), [docs/source/tutorials/index.rst:80]()

---

## Configuration Resolution and CLI Overrides

Isaac Lab employs Hydra to allow hierarchical configuration overrides from the CLI. You can override any parameter by specifying its config path, for example:

```bash
uv run isaaclab train --task Isaac-Cartpole env.actions.joint_effort.scale=10.0 agent.seed=2024
```

This leverages the config trees structured by your config classes. Some key points:

- Use `env.` prefix for environment configuration parameters.
- Use `agent.` prefix for agent-related parameters.
- Config classes may include validation in `validate_config()` methods.
- Presets are supported to replace whole config sections atomically (see section below).
- Some computed class attributes or `__post_init__()` computations may not reflect CLI changes unless runtime updated.

Sources: [docs/source/features/hydra.rst:6-144](), [scripts/tutorials/03_envs/create_cube_base_env.py:35-50]()

---

## Presets and Parse Utilities

### Presets

Isaac Lab extends Hydra's config system with a **REPLACE-only preset system** to allow atomic replacement of configuration subsections, implemented via the `PresetCfg` base class [source/isaaclab_tasks/isaaclab_tasks/utils/hydra.py:144-180]().

Key features:

- Define presets by subclassing `PresetCfg` and listing named variants.
- Presets replace entire config sections rather than merging fields.
- Presets enable quick selection of backend variants, robot setups, camera types, etc.
- Preset names can be overridden and mapped to legacy aliases with warnings.

Example from a camera config preset class:

```python
@configclass
class CartpoleCameraEnvCfg(PresetCfg):
    class BaseCartpoleCameraEnvCfg(CartpoleEnvCfg):
        ...
    default = BaseCartpoleCameraEnvCfg()
    depth = BaseCartpoleCameraEnvCfg(observation_space=[1, 96, 96])
    albedo = BaseCartpoleCameraEnvCfg()
```

Set via CLI: `presets=depth`

This design provides clean selection over complex nested config hierarchies.

Sources: [source/isaaclab_tasks/isaaclab_tasks/utils/hydra.py:100-155](), [source/isaaclab_tasks/core/cartpole/cartpole_direct_camera_env_cfg.py:25-73]()

### Parse Utilities

The utility `load_cfg_from_registry()` loads a config class instance or YAML dict given a Gym task name and entry point key [source/isaaclab_tasks/isaaclab_tasks/utils/parse_cfg.py:31-68](). It supports locating Python classes or YAML files registered in the Gym registry dynamically.

This function allows robust programmatic loading of task default configurations, supporting multiple RL libraries and environment variants.

Sources: [source/isaaclab_tasks/isaaclab_tasks/utils/parse_cfg.py:30-156]()

---

## Data Flow and System Architecture

This diagram maps natural language concepts (task, robot, scene) to code entities (config classes and runtime environment).

### Natural Language to Code Entity Mapping

Diagram: Natural Language to Code Entities
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Task["Public Task"]
        Robot["Robot Model"]
        Scene["Environment Scene"]
    end

    subgraph "CodeEntitySpace"
        EnvCfg["ManagerBasedRLEnvCfg or DirectRLEnvCfg"]
        SceneCfg["InteractiveSceneCfg"]
        ArtCfg["ArticulationCfg"]
        ActCfg["ActionsCfg"]
        ObsCfg["ObservationsCfg"]
    end

    Task --> EnvCfg
    Robot --> ArtCfg
    ArtCfg --> SceneCfg
    SceneCfg --> EnvCfg
    Task --> ActCfg
    Task --> ObsCfg
    ActCfg --> EnvCfg
    ObsCfg --> EnvCfg
```
Sources: [scripts/tutorials/03_envs/create_quadruped_base_env.py:47-157](), [source/isaaclab_tasks/isaaclab_tasks/utils/parse_cfg.py:31-156]()

---

### Execution Loop (Manager-Based Environment)

Diagram: Execution Loop Sequence
```mermaid
sequenceDiagram
    participant App as "Training Script"
    participant Env as "ManagerBasedEnv"
    participant Act as "ActionTerms Manager"
    participant Sim as "SimulationContext"

    App->>Env: "step(action)"
    Env->>Act: "process_actions(action)"
    loop Control steps (decimation)
        Env->>Act: "apply_actions()"
        Act->>Sim: "write_robot_actuation()"
        Env->>Sim: "advance_simulation()"
    end
    Env-->>App: "obs, reward, done, info"
```

The `ManagerBasedEnv` applies actions, steps simulation with possible substeps, then gathers observations, rewards, and other terms to return to the RL loop.

Sources: [scripts/tutorials/03_envs/create_quadruped_base_env.py:180-201](), [scripts/tutorials/03_envs/create_cube_base_env.py:118-135]()

---

## Best Practices

- Use constants like `ISAAC_NUCLEUS_DIR` for asset path references to ensure platform and installation compatibility.
- Align `decimation` and simulation `dt` to achieve desired control frequencies.
- Prefer relative quantities (e.g., positions relative to environment origins) for observations to ensure policy invariance across environment clones.
- Prefer "External" projects when generating templates to decouple from core Isaac Lab sources and enable independent development.
- Always validate custom configurations with `validate_config()` methods to catch incompatible parameter combinations early.
- Use Hydra CLI overrides and presets routinely for systematic experiment parameter sweeps.

---

## Summary Table of Key Tools and Utilities

| Purpose                    | Relevant Files / Classes                                    | Notes                                    |
|----------------------------|-------------------------------------------------------------|------------------------------------------|
| Config classes             | `@configclass` decorator and subclasses in task code        | Define environment structure and behavior |
| Presets                    | `PresetCfg` base class, subclasses with named variants      | REPLACE-only config substitutions        |
| Gym environment registration| auto-generated in `tasks/__init__.py` by template generator | Use IDs and `env_entry_point_cfg` param  |
| CLI overrides & Hydra      | `env.<path>=value`, `agent.<param>=value`                   | Overrides hierarchical config fields      |
| Parse config from Gym      | `load_cfg_from_registry(task_name, entry_point_key)`        | Load config instance from registered tasks |
| Template generator          | `tools/template/generator.py` and `tools/template/cli.py`   | Create new project or task scaffolding    |

---

This concludes the detailed technical guide to creating custom environments in Isaac Lab. The project template generator combined with flexible config and preset mechanisms makes environment development modular and repeatable, supporting complex robotic simulation workflows efficiently.

Sources:  
- [scripts/tutorials/03_envs/create_quadruped_base_env.py:40-189]()  
- [scripts/tutorials/03_envs/create_cube_base_env.py:30-135]()  
- [tools/template/generator.py:10-153]()  
- [tools/template/cli.py:30-100]()  
- [source/isaaclab_tasks/isaaclab_tasks/utils/hydra.py:90-155]()  
- [source/isaaclab_tasks/isaaclab_tasks/utils/parse_cfg.py:30-156]()  
- [source/isaaclab_tasks/core/cartpole/cartpole_direct_camera_env_cfg.py:21-73]()  
- [docs/source/features/hydra.rst:6-144]()

---

# Page: Terrain Generation

# Terrain Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/lab/isaaclab.terrains.rst](docs/source/api/lab/isaaclab.terrains.rst)
- [scripts/benchmarks/test/test_benchmark_smoke.py](scripts/benchmarks/test/test_benchmark_smoke.py)
- [scripts/benchmarks/test/test_training_adapters.py](scripts/benchmarks/test/test_training_adapters.py)
- [source/isaaclab/isaaclab/envs/mdp/actions/actions_cfg.py](source/isaaclab/isaaclab/envs/mdp/actions/actions_cfg.py)
- [source/isaaclab/isaaclab/envs/mdp/actions/joint_actions_to_limits.py](source/isaaclab/isaaclab/envs/mdp/actions/joint_actions_to_limits.py)
- [source/isaaclab/isaaclab/envs/mdp/actions/non_holonomic_actions.py](source/isaaclab/isaaclab/envs/mdp/actions/non_holonomic_actions.py)
- [source/isaaclab/isaaclab/envs/mdp/actions/pink_task_space_actions.py](source/isaaclab/isaaclab/envs/mdp/actions/pink_task_space_actions.py)
- [source/isaaclab/isaaclab/envs/mdp/actions/task_space_actions.py](source/isaaclab/isaaclab/envs/mdp/actions/task_space_actions.py)
- [source/isaaclab/isaaclab/terrains/__init__.py](source/isaaclab/isaaclab/terrains/__init__.py)
- [source/isaaclab/isaaclab/terrains/__init__.pyi](source/isaaclab/isaaclab/terrains/__init__.pyi)
- [source/isaaclab/isaaclab/terrains/height_field/hf_terrains_cfg.py](source/isaaclab/isaaclab/terrains/height_field/hf_terrains_cfg.py)
- [source/isaaclab/isaaclab/terrains/sub_terrain_cfg.py](source/isaaclab/isaaclab/terrains/sub_terrain_cfg.py)
- [source/isaaclab/isaaclab/terrains/terrain_generator.py](source/isaaclab/isaaclab/terrains/terrain_generator.py)
- [source/isaaclab/isaaclab/terrains/terrain_generator_cfg.py](source/isaaclab/isaaclab/terrains/terrain_generator_cfg.py)
- [source/isaaclab/isaaclab/terrains/terrain_importer.py](source/isaaclab/isaaclab/terrains/terrain_importer.py)
- [source/isaaclab/isaaclab/terrains/terrain_importer_cfg.py](source/isaaclab/isaaclab/terrains/terrain_importer_cfg.py)
- [source/isaaclab/isaaclab/terrains/trimesh/__init__.pyi](source/isaaclab/isaaclab/terrains/trimesh/__init__.pyi)
- [source/isaaclab/isaaclab/terrains/trimesh/mesh_terrains.py](source/isaaclab/isaaclab/terrains/trimesh/mesh_terrains.py)
- [source/isaaclab/isaaclab/terrains/trimesh/mesh_terrains_cfg.py](source/isaaclab/isaaclab/terrains/trimesh/mesh_terrains_cfg.py)
- [source/isaaclab/test/controllers/test_operational_space.py](source/isaaclab/test/controllers/test_operational_space.py)
- [source/isaaclab/test/controllers/test_pink_ik_components.py](source/isaaclab/test/controllers/test_pink_ik_components.py)
- [source/isaaclab/test/envs/test_diffik_jacobian_aliasing.py](source/isaaclab/test/envs/test_diffik_jacobian_aliasing.py)
- [source/isaaclab/test/terrains/test_terrain_generator.py](source/isaaclab/test/terrains/test_terrain_generator.py)
- [source/isaaclab/test/terrains/test_terrain_importer.py](source/isaaclab/test/terrains/test_terrain_importer.py)
- [source/isaaclab_ov/test/sensors/test_frame_transformer.py](source/isaaclab_ov/test/sensors/test_frame_transformer.py)
- [source/isaaclab_ov/test/sensors/test_imu.py](source/isaaclab_ov/test/sensors/test_imu.py)
- [source/isaaclab_ov/test/sensors/test_pva.py](source/isaaclab_ov/test/sensors/test_pva.py)

</details>



The terrain system in Isaac Lab provides a robust framework for creating, importing, and managing simulation environments with complex ground geometries [source/isaaclab/isaaclab/terrains/terrain_importer.py:28-43](). It supports procedural generation of height fields and triangle meshes, sub-terrain configuration via modulated mixing, curriculum-based difficulty scaling, and seamless integration with the environment manager to handle robot spawning and navigation [source/isaaclab/isaaclab/terrains/terrain_generator.py:31-87]().

## System Architecture

The terrain subsystem centers around two primary Python classes: `TerrainImporter` and `TerrainGenerator`. 

```mermaid
graph TD
    TI_CFG["TerrainImporterCfg\n(terrain_importer_cfg.py)"] --> TI["TerrainImporter\n(terrain_importer.py)"]
    TI --> TG["TerrainGenerator\n(terrain_generator.py)"]
    TG --> SUB_CFG["SubTerrainBaseCfg\n(sub_terrain_cfg.py)"]
    SUB_CFG --> MESH_FUNC["Mesh Functions\n(mesh_terrains.py)"]
```

Sources: [source/isaaclab/isaaclab/terrains/terrain_importer.py:28-43](), [source/isaaclab/isaaclab/terrains/terrain_generator.py:31-87](), [source/isaaclab/isaaclab/terrains/terrain_importer_cfg.py:21-93]()

## Terrain Importer

`TerrainImporter` orchestrates importing terrains into the USD stage. It supports three distinct terrain types configured via `TerrainImporterCfg.terrain_type`:

- **Generator:** Uses a `TerrainGeneratorCfg` specification to procedurally build terrain meshes with sub-terrains, tags heightfield colliders for backends like Newton, and sets environment origins [source/isaaclab/isaaclab/terrains/terrain_importer.py:58-103]().
- **USD:** Imports an external USD mesh asset from a specified path [source/isaaclab/isaaclab/terrains/terrain_importer.py:104-112]().
- **Plane:** Instantiates a flat ground plane primitive with infinite collision and optional visual tinting [source/isaaclab/isaaclab/terrains/terrain_importer.py:113-118]().

```mermaid
graph LR
    CFG["TerrainImporterCfg"] -->|terrain_type=='generator'| GEN["TerrainGenerator"]
    CFG -->|terrain_type=='usd'| USD["import_usd()"]
    CFG -->|terrain_type=='plane'| PLN["import_ground_plane()"]
    GEN --> IMP["import_mesh()"]
    IMP --> STAGE["USD Stage Prim"]
```

Sources: [source/isaaclab/isaaclab/terrains/terrain_importer.py:58-121](), [source/isaaclab/isaaclab/terrains/terrain_importer_cfg.py:21-78]()

### Environment Origin Management

`TerrainImporter` computes environment spawn origins (`env_origins`) based on either sampled sub-terrain origins or a regular grid [source/isaaclab/isaaclab/terrains/terrain_importer.py:33-56](). When `use_terrain_origins` is enabled, origins map directly to sub-terrain centers [source/isaaclab/isaaclab/terrains/terrain_importer.py:97-101](); otherwise, they are arranged via `env_spacing` [source/isaaclab/isaaclab/terrains/terrain_importer_cfg.py:64-70]().

Sources: [source/isaaclab/isaaclab/terrains/terrain_importer.py:33-56, 97-101](), [source/isaaclab/isaaclab/terrains/terrain_importer_cfg.py:64-78]()

## Procedural Terrain Generation

Procedural generation leverages two primary representations:
- **Height Fields (HF):** Gridded scalar elevations optimized for storage and height-based queries [source/isaaclab/isaaclab/terrains/terrain_generator.py:34-36]().
- **Trimesh Meshes:** Explicit triangle configurations managed via the `trimesh` library [source/isaaclab/isaaclab/terrains/terrain_generator.py:34-36]().

Sub-terrains inherit from `SubTerrainBaseCfg`, which defines generation functions, proportions, and dimension parameters [source/isaaclab/isaaclab/terrains/terrain_generator.py:38-46]().

Sources: [source/isaaclab/isaaclab/terrains/terrain_generator.py:31-87](), [source/isaaclab/isaaclab/terrains/sub_terrain_cfg.py]()

## Terrain Curriculum and Flat Patches

The terrain curriculum varies difficulty dynamically across rows [source/isaaclab/isaaclab/terrains/terrain_generator.py:48-60](). `TerrainImporter.update_terrain_levels()` maps environment rows to specific curriculum difficulties [source/isaaclab/isaaclab/terrains/terrain_importer.py:318-350](). Additionally, flat patch sampling identifies valid, low-slope surface regions for asset and target spawning, storing them in `TerrainGenerator.flat_patches` [source/isaaclab/isaaclab/terrains/terrain_generator.py:90-104]().

Sources: [source/isaaclab/isaaclab/terrains/terrain_generator.py:48-60, 90-104](), [source/isaaclab/isaaclab/terrains/terrain_importer.py:318-350]()

---

# Page: Reinforcement Learning

# Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/isaaclab_rl/docs/CHANGELOG.rst](source/isaaclab_rl/docs/CHANGELOG.rst)
- [source/isaaclab_rl/pyproject.toml](source/isaaclab_rl/pyproject.toml)

</details>



This page provides a high-level overview of Isaac Lab's reinforcement learning (RL) capabilities and workflows. It outlines the integration of multiple RL frameworks, the training and evaluation processes, checkpoint handling, policy export, and advanced RL features. Each area is linked to detailed child pages that describe the components and APIs in depth.

Isaac Lab enables robotics RL research by combining GPU-accelerated simulation environments with a unified interface for diverse RL backends, allowing flexible training workflows and deployment pipelines.

---

## Overview of RL Support

Isaac Lab offers multi-framework reinforcement learning support with a consistent environment interface and modular wrappers that enable seamless integration with popular RL frameworks:

- **Isaac Lab Environments** implement the standard `gymnasium.Env` interface to provide compatibility [source/isaaclab_rl/pyproject.toml:10-24]().
- **Framework Wrappers** adapt Isaac Lab environments to framework-specific APIs and vectorized environment abstractions [source/isaaclab_rl/pyproject.toml:10-24]().
- **Training and Evaluation Scripts** unify experiment setup, execution, and resource management [source/isaaclab_rl/docs/CHANGELOG.rst:1-30]().
- **Checkpoint and Export Systems** enable persistent training sessions and deployment readiness [source/isaaclab_rl/docs/CHANGELOG.rst:1-30]().
- **Advanced Features** support complex training scenarios such as multi-GPU/node scalability, distributed tuning, and reproducibility [source/isaaclab_rl/docs/CHANGELOG.rst:1-30]().

Supported RL libraries:

| Framework         | Description                                        | Wrapper/Package                 |
|-------------------|--------------------------------------------------|--------------------------------|
| **RSL-RL**         | On-policy RL library optimized for legged robots | `isaaclab_rl.rsl_rl.RslRlVecEnvWrapper` [source/isaaclab_rl/pyproject.toml:10-24]() |
| **skrl**           | Modular RL library with PyTorch, JAX, and Warp backends | `isaaclab_rl.skrl.SkrlVecEnvWrapper` [source/isaaclab_rl/docs/CHANGELOG.rst:1-15]() |
| **RL-Games**       | Multi-GPU RL framework                            | `isaaclab_rl.rl_games.RlGamesVecEnvWrapper` [source/isaaclab_rl/pyproject.toml:10-24]() |
| **Stable-Baselines3** | Widely used RL algorithms                       | `isaaclab_rl.sb3.Sb3VecEnvWrapper` [source/isaaclab_rl/pyproject.toml:10-24]() |

### RL Workflow Pipeline (High-Level)

Diagram: RL Workflow Pipeline
```mermaid
graph TB
  MBEnv["ManagerBasedRLEnvCfg or DirectRLEnvCfg"]
  GymReg["gym.register(task)"]
  EnvCreate["gym.make(task) → env"]
  
  Wrapper["Framework Wrapper"]
  
  Train["Train Entrypoint (train.py)"]
  Agent["RL Agent (Runner, Trainer)"]
  Checkpoint["Checkpoint Save/Load"]
  
  Play["Evaluation & Playing (play.py)"]
  Export["Policy Export (JIT, ONNX)"]
  Deploy["Deployment (LEAPP)"]

  MBEnv --> GymReg --> EnvCreate --> Wrapper --> Train --> Agent --> Checkpoint
  Checkpoint --> Play
  Checkpoint --> Export --> Deploy
```

This pipeline illustrates the sequential flow from environment definition, framework adaptation, training, checkpointing, evaluation, and deployment.

Sources: [source/isaaclab_rl/pyproject.toml:10-24](), [source/isaaclab_rl/docs/CHANGELOG.rst:1-30]()

---

## RL Framework Integration

Isaac Lab’s `isaaclab_rl` extension integrates with multiple RL backends, using specialized wrapper classes and config structures to adapt Isaac Lab environments to each framework’s API style. Recent updates add support for alternative runners such as skrl's Warp implementation [source/isaaclab_rl/docs/CHANGELOG.rst:1-15]().

| RL Framework    | Wrapper Class           | Configuration & Utility Modules          |
|-----------------|------------------------|-----------------------------------------|
| **RSL-RL**      | `RslRlVecEnvWrapper`    | RSL-RL runner configs and env wrappers  |
| **skrl**        | `SkrlVecEnvWrapper`     | Supports torch, jax, and warp backends [source/isaaclab_rl/docs/CHANGELOG.rst:1-15]() |
| **RL-Games**    | `RlGamesVecEnvWrapper`  | Multi-GPU, PBT and custom env support    |
| **Stable-Baselines3** | `Sb3VecEnvWrapper` | Easy-to-use standard RL algorithms      |

### Natural Language to Code Mapping Diagram: RL Frameworks to Wrappers

Diagram: RL Frameworks to Code Wrappers
```mermaid
graph TB
  subgraph IsaacLabEnvs
    MBEnv["ManagerBasedRLEnvCfg or DirectRLEnvCfg"]
    DREnv["DirectRLEnvCfg"]
    MAEnv["DirectMARLEnvCfg"]
  end

  subgraph RLI["isaaclab_rl"] Framework Adapter Modules
    SkrlWrap["SkrlVecEnvWrapper (skrl)"]
    RslWrap["RslRlVecEnvWrapper (rsl_rl)"]
    RlgWrap["RlGamesVecEnvWrapper (rl_games)"]
    Sb3Wrap["Sb3VecEnvWrapper (sb3)"]
  end

  subgraph RLFrameworks "External RL Libraries"
    Skrl["skrl (torch/jax/warp)"]
    RslRl["rsl_rl_lib"]
    RlGames["rl_games"]
    Sb3["stable-baselines3"]
  end

  MBEnv --> SkrlWrap --> Skrl
  DREnv --> RslWrap --> RslRl
  MAEnv --> RlgWrap --> RlGames
  
  MBEnv --> Sb3Wrap --> Sb3
```

This illustrates how Isaac Lab environments connect through wrappers to RL backends. For details, see [RL Framework Integration and Wrappers](#7.1).

Sources: [source/isaaclab_rl/pyproject.toml:10-24](), [source/isaaclab_rl/docs/CHANGELOG.rst:1-15]()

---

## Training Workflows

Training is driven by unified entrypoint scripts (`train.py`) per framework:

- The scripts parse command-line arguments, including environment and agent configs.
- Simulation is launched via the Isaac Lab simulation launch API.
- The RL environment is created using `gym.make()` with Hydra configurations.
- The environment is wrapped by the framework-specific vector environment wrapper.
- The training agent (runner/trainer) is instantiated and invoked to start learning.
- Checkpoints and logs are saved centrally.

### Common Training Flow Sequence Diagram

Diagram: Common Training Flow Sequence
```mermaid
sequenceDiagram
    participant CLI as CLI Entrypoint (train.py)
    participant Sim as IsaacLab Simulation (launch_simulation)
    participant Gym as Gymnasium (gym.make)
    participant Wrap as Framework Wrapper
    participant Agent as RL Agent (Runner/Trainer)

    CLI->>Sim: launch_simulation(env_cfg)
    Sim-->>CLI: simulation context ready
    CLI->>Gym: gym.make(task_id, config)
    Gym-->>CLI: env instance
    CLI->>Wrap: wrap(env)
    Wrap-->>CLI: wrapped_env
    CLI->>Agent: instantiate agent(wrapped_env, agent_cfg)
    Agent->>Agent: train()
    Agent->>Checkpoint: save periodic checkpoints
```

### Multi-GPU and Distributed Training

Several frameworks support distributed training:
- RSL-RL supports distributed execution by adjusting device and random seeds by rank.
- RL-Games supports multi-GPU with configuration fields.
- skrl supports both PyTorch and JAX/Warp backends with distributed rank seed increments [source/isaaclab_rl/docs/CHANGELOG.rst:1-15]().

For details, see [Training Workflows](#7.2).

Sources: [source/isaaclab_rl/pyproject.toml:10-24](), [source/isaaclab_rl/docs/CHANGELOG.rst:1-30]()

---

## Evaluation and Policy Playing

Isaac Lab uses `play.py` scripts to load trained agent checkpoints and run inference in simulation:

- Load environment and agent configurations matching the training setup.
- Apply environment overrides and video recording options.
- Create the environment instance with vector env wrappers.
- Load the trained model weights, utilizing robust checkpoint selectors (such as handling latest or periodic checkpoints) [source/isaaclab_rl/docs/CHANGELOG.rst:20-30]().
- Run the simulation and agent policy loop, optionally supporting recurrent policies and multi-agent evaluation.
- Export trained policies to JIT/ONNX for deployment.

### Evaluation Flow: Playback Script Overview

Diagram: Evaluation Playback Flow
```mermaid
sequenceDiagram
    participant CLI as CLI Entrypoint (play.py)
    participant Sim as IsaacLab Simulation (launch_simulation)
    participant Env as Gym Env with Wrapper
    participant Agent as RL Agent Loader

    CLI->>Sim: launch_simulation(env_cfg)
    Sim-->>CLI: simulation ready
    CLI->>Env: create and wrap environment
    CLI->>Agent: load checkpoint
    loop Play Loop
        Agent->>Env: infer policy action
        Env-->>Agent: observation
    end
```

Multiple frameworks implement this approach with framework-specific policies and checkpoint formats.

For details, see [Evaluation and Policy Playing](#7.3).

Sources: [source/isaaclab_rl/docs/CHANGELOG.rst:20-30]()

---

## Checkpoint Management

Isaac Lab provides a robust checkpointing system essential for long-running RL training:

- Checkpoints are saved during training in timestamped experiment directories inside experiment logs.
- A run manifest stores metadata for tracking runs.
- Checkpoint selection supports special selectors like `"latest"`, `"best"`, or specific metric thresholds [source/isaaclab_rl/docs/CHANGELOG.rst:20-30]().
- Published pretrained checkpoints may be resolved from cloud storage or Nucleus repositories.
- Checkpoint utilities and manifest handling are shared across scripts to unify checkpoint access.

For details, see [Checkpoint Management](#7.4).

Sources: [source/isaaclab_rl/docs/CHANGELOG.rst:20-30]()

---

## Policy Export and Deployment (LEAPP)

Isaac Lab includes a streamlined pipeline for exporting and deploying trained RL policies:

- Export policies to JIT and ONNX formats directly from runner or policy classes [source/isaaclab_rl/docs/CHANGELOG.rst:120-140]().
- Annotation and proxy classes simplify integration into deployed environments.
- Deployment workflows use the LEAPP system to package and run policies on robots or simulators.
- Supported deployment tasks include gear assembly, reach manipulation, and navigation demos.

For details, see [Policy Export and Deployment (LEAPP)](#7.5).

Sources: [source/isaaclab_rl/docs/CHANGELOG.rst:120-140]()

---

## Advanced RL Features

Isaac Lab extends standard RL workflows with advanced robotics-centric features:

- **Multi-GPU and Multi-Node Training** enabling scale-out of RL experiments.
- **Ray-Based Distributed Hyperparameter Tuning** for efficient search over training parameters.
- **RLinf Visual Language Agent (VLA) Post-Training** and alternative backend runners (such as skrl Warp) for leveraging modern hardware acceleration [source/isaaclab_rl/docs/CHANGELOG.rst:1-15]().
- **Reproducibility and Determinism** features controlling backend and simulation seeds for reliable experiment replication.

For details, see [Advanced RL Features](#7.6).

Sources: [source/isaaclab_rl/docs/CHANGELOG.rst:1-15]()

---

## Child Pages

This page serves as a parent overview and links to the following detailed child pages covering each major topic:

- [RL Framework Integration and Wrappers](#7.1) — Vecenv wrappers for RSL-RL, skrl, RL-Games, SB3, TorchRL and RLinf; RSL-RL config classes; optional dependency handling.
- [Training Workflows](#7.2) — Unified train entrypoints, per-backend train modules, agent configuration, device/physics selection, debugging tools.
- [Evaluation and Policy Playing](#7.3) — Play entrypoints, zero/random agents, video recording, multi-agent RL (MARL) modes, backend-specific nuances.
- [Checkpoint Management](#7.4) — Pretrained checkpoint publishing and caching, checkpoint manifest management, `train_and_publish_checkpoints.py` utility.
- [Policy Export and Deployment (LEAPP)](#7.5) — LEAPP policy export annotation, proxy usage, deployment environment setup, backend-specific JIT/ONNX export, real-world robot demo integration.
- [Advanced RL Features](#7.6) — Multi-GPU and multi-node training, Ray distributed tuning, RLinf VLA methods, best practice for reproducibility and determinism.

---

This high-level overview introduces Isaac Lab’s RL system and its cohesive integration across multiple libraries and workflows. Dive into the child pages for detailed usage and API documentation.

---

# Page: RL Framework Integration and Wrappers

# RL Framework Integration and Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/features/population_based_training.rst](docs/source/features/population_based_training.rst)
- [docs/source/how-to/wrap_rl_env.rst](docs/source/how-to/wrap_rl_env.rst)
- [source/isaaclab_rl/docs/CHANGELOG.rst](source/isaaclab_rl/docs/CHANGELOG.rst)
- [source/isaaclab_rl/isaaclab_rl/rl_games/__init__.py](source/isaaclab_rl/isaaclab_rl/rl_games/__init__.py)
- [source/isaaclab_rl/isaaclab_rl/rl_games/pbt/__init__.py](source/isaaclab_rl/isaaclab_rl/rl_games/pbt/__init__.py)
- [source/isaaclab_rl/isaaclab_rl/rl_games/pbt/mutation.py](source/isaaclab_rl/isaaclab_rl/rl_games/pbt/mutation.py)
- [source/isaaclab_rl/isaaclab_rl/rl_games/pbt/pbt.py](source/isaaclab_rl/isaaclab_rl/rl_games/pbt/pbt.py)
- [source/isaaclab_rl/isaaclab_rl/rl_games/pbt/pbt_cfg.py](source/isaaclab_rl/isaaclab_rl/rl_games/pbt/pbt_cfg.py)
- [source/isaaclab_rl/isaaclab_rl/rl_games/pbt/pbt_utils.py](source/isaaclab_rl/isaaclab_rl/rl_games/pbt/pbt_utils.py)
- [source/isaaclab_rl/isaaclab_rl/rl_games/rl_games.py](source/isaaclab_rl/isaaclab_rl/rl_games/rl_games.py)
- [source/isaaclab_rl/isaaclab_rl/rsl_rl/distillation_cfg.py](source/isaaclab_rl/isaaclab_rl/rsl_rl/distillation_cfg.py)
- [source/isaaclab_rl/isaaclab_rl/rsl_rl/rl_cfg.py](source/isaaclab_rl/isaaclab_rl/rsl_rl/rl_cfg.py)
- [source/isaaclab_rl/isaaclab_rl/rsl_rl/vecenv_wrapper.py](source/isaaclab_rl/isaaclab_rl/rsl_rl/vecenv_wrapper.py)
- [source/isaaclab_rl/isaaclab_rl/sb3.py](source/isaaclab_rl/isaaclab_rl/sb3.py)
- [source/isaaclab_rl/isaaclab_rl/torchrl/vecenv_wrapper.py](source/isaaclab_rl/isaaclab_rl/torchrl/vecenv_wrapper.py)
- [source/isaaclab_rl/pyproject.toml](source/isaaclab_rl/pyproject.toml)
- [source/isaaclab_rl/test/test_wrappers.py](source/isaaclab_rl/test/test_wrappers.py)

</details>



## Purpose and Scope

Isaac Lab provides simulation environments compatible with multiple reinforcement learning (RL) frameworks by supplying dedicated wrappers that adapt its native GPU-accelerated vectorized environment API to each framework's expectations. These wrappers handle differences in observation/action formats, device management between CPU/GPU execution, reset semantics, and framework-specific runner interfaces [docs/source/how-to/wrap_rl_env.rst:107-155]().

This page details:
- The implementation and design of vectorized environment (`vecenv`) wrappers for **RSL-RL**, **SKRL**, **RL-Games**, **Stable-Baselines3 (SB3)**, **TorchRL**, and **RLinf** [source/isaaclab_rl/test/test_wrappers.py:22-44]().
- Advanced RL features such as **Population-Based Training (PBT)** for RL-Games [docs/source/features/population_based_training.rst:24-28]().
- Configuration dataclasses for RSL-RL models, PPO algorithms, distillation runners, and migration helpers [source/isaaclab_rl/isaaclab_rl/rsl_rl/rl_cfg.py:21-208](), [source/isaaclab_rl/isaaclab_rl/rsl_rl/distillation_cfg.py:20-65]().
- Optional dependency management for modular extension installs [source/isaaclab_rl/pyproject.toml:10-24]().

---

## 1. Vectorized Environment Wrappers for RL Libraries

Isaac Lab environments internally support batched tensor buffers on GPU. Because various RL frameworks define distinct environment interfaces, wrappers bridge the native `ManagerBasedRLEnv` or `DirectRLEnv` classes to each external library [source/isaaclab_rl/isaaclab_rl/rsl_rl/vecenv_wrapper.py:30-42](), [source/isaaclab_rl/isaaclab_rl/rl_games/rl_games.py:65-67](), [source/isaaclab_rl/isaaclab_rl/sb3.py:99-106]().

### 1.1 RSL-RL VecEnv Wrapper
- **Class**: `RslRlVecEnvWrapper` (defined in `isaaclab_rl.rsl_rl.vecenv_wrapper`) inherits from `rsl_rl.env.VecEnv` [source/isaaclab_rl/isaaclab_rl/rsl_rl/vecenv_wrapper.py:15-30]().
- **Data Flow**: Wraps observations and actions using `tensordict.TensorDict` [source/isaaclab_rl/isaaclab_rl/rsl_rl/vecenv_wrapper.py:14-149]().
- **Behaviors**: Automatically calls `env.reset()` upon initialization because RSL-RL runners do not trigger initial resets [source/isaaclab_rl/isaaclab_rl/rsl_rl/vecenv_wrapper.py:45-74](). It processes finite horizons, manages episode length buffers for random initialization, and extracts `time_outs` into the info dictionary [source/isaaclab_rl/isaaclab_rl/rsl_rl/vecenv_wrapper.py:126-168]().

Sources:
- `source/isaaclab_rl/isaaclab_rl/rsl_rl/vecenv_wrapper.py:30-191`()

### 1.2 SKRL VecEnv Wrapper
- **Function/Class**: `SkrlVecEnvWrapper` (defined in `isaaclab_rl.skrl`) dynamically wraps environments based on the selected machine learning framework (`torch`, `jax`, or `warp`) [docs/source/CHANGELOG.rst:12-14]().
- **Behaviors**: Interfacing with SKRL's vectorized environment specifications, supporting multi-agent tasks and version requirements [source/isaaclab_rl/test/test_wrappers.py:35-38]().

Sources:
- `source/isaaclab_rl/isaaclab_rl/skrl.py:6-150`()
- `docs/source/CHANGELOG.rst:6-21`()

### 1.3 RL-Games VecEnv Wrapper and Population-Based Training
- **Class**: `RlGamesVecEnvWrapper` (defined in `isaaclab_rl.rl_games.rl_games`) implements `IVecEnv` [source/isaaclab_rl/isaaclab_rl/rl_games/rl_games.py:45-65]().
- **Behaviors**: Manages observation clipping, action clipping, device transfers between simulation and agent devices, and asymmetric actor-critic splits (`obs` vs `states` dictionaries) [source/isaaclab_rl/isaaclab_rl/rl_games/rl_games.py:65-85]().
- **Population-Based Training (PBT)**: Implemented via `PbtAlgoObserver` (defined in `isaaclab_rl.rl_games.pbt.pbt`), which monitors scalar objectives from environment info dicts, compares policy cohorts on cadence intervals, and coordinates checkpoint replacement and hyperparameter mutation [source/isaaclab_rl/isaaclab_rl/rl_games/pbt/pbt.py:25-103](), [docs/source/features/population_based_training.rst:60-105]().

Sources:
- `source/isaaclab_rl/isaaclab_rl/rl_games/rl_games.py:65-166`()
- `source/isaaclab_rl/isaaclab_rl/rl_games/pbt/pbt.py:25-154`()
- `docs/source/features/population_based_training.rst:1-151`()

### 1.4 Stable-Baselines3 (SB3) VecEnv Wrapper
- **Class**: `Sb3VecEnvWrapper` (defined in `isaaclab_rl.sb3`) inherits from `stable_baselines3.common.vec_env.base_vec_env.VecEnv` [source/isaaclab_rl/isaaclab_rl/sb3.py:29-99]().
- **Behaviors**: Converts torch tensors to CPU NumPy arrays, computes un-discounted episode returns and lengths for monitoring, maps unbounded action spaces to bounded ranges (`[-1.0, 1.0]`) without altering environment logic, and provides `process_sb3_cfg` for YAML-to-class configuration parsing [source/isaaclab_rl/isaaclab_rl/sb3.py:48-135]().

Sources:
- `source/isaaclab_rl/isaaclab_rl/sb3.py:99-169`()

### 1.5 TorchRL Wrapper
- **Class**: `IsaacLabTorchRLWrapper` (defined in `isaaclab_rl.torchrl.vecenv_wrapper`) implements `torchrl.envs.EnvBase` directly on batched Isaac Lab and Warp environments [source/isaaclab_rl/isaaclab_rl/torchrl/vecenv_wrapper.py:29-52]().
- **Behaviors**: Keeps tensordicts on the simulation device by default, manages `Composite` specs for observation groups, tracks `done`, `terminated`, and `truncated` keys separately, and integrates auto-reset handling [source/isaaclab_rl/isaaclab_rl/torchrl/vecenv_wrapper.py:32-92]().

Sources:
- `source/isaaclab_rl/isaaclab_rl/torchrl/vecenv_wrapper.py:29-158`()

---

Diagram: Wrapper Architecture Data Flow

```mermaid
graph TD
    subgraph "SimulationEnvironment"
        Env["ManagerBasedRLEnv_or_DirectRLEnv"]
    end
    subgraph "VecEnvWrappers"
        W1["RslRlVecEnvWrapper"]
        W2["SkrlVecEnvWrapper"]
        W3["RlGamesVecEnvWrapper"]
        W4["Sb3VecEnvWrapper"]
        W5["IsaacLabTorchRLWrapper"]
    end
    Env --> W1
    Env --> W2
    Env --> W3
    Env --> W4
    Env --> W5
```
Sources:
- `source/isaaclab_rl/isaaclab_rl/rsl_rl/vecenv_wrapper.py:30-172`()
- `source/isaaclab_rl/isaaclab_rl/skrl.py:6-150`()
- `source/isaaclab_rl/isaaclab_rl/rl_games/rl_games.py:65-166`()
- `source/isaaclab_rl/isaaclab_rl/sb3.py:99-169`()
- `source/isaaclab_rl/isaaclab_rl/torchrl/vecenv_wrapper.py:29-158`()

---

## 2. RSL-RL Configuration Classes and Distillation

### 2.1 Configuration Classes
The configuration system uses dataclasses decorated with `@configclass` to define models, algorithms, and runners located in `isaaclab_rl.rsl_rl.rl_cfg` [source/isaaclab_rl/isaaclab_rl/rsl_rl/rl_cfg.py:21-208]().

- **Model Configs**:
  - `RslRlMLPModelCfg`: Defines hidden dimensions, activation functions, observation normalization, and optional distribution configs (`GaussianDistributionCfg`, `HeteroscedasticGaussianDistributionCfg`) [source/isaaclab_rl/isaaclab_rl/rsl_rl/rl_cfg.py:22-70]().
  - `RslRlRNNModelCfg`: Extends MLP configs to support RNN layers (`lstm` or `gru`) [source/isaaclab_rl/isaaclab_rl/rsl_rl/rl_cfg.py:72-87]().
  - `RslRlCNNModelCfg`: Configures spatial convolutional layers, channel counts, padding, kernel sizes, and pooling [source/isaaclab_rl/isaaclab_rl/rsl_rl/rl_cfg.py:89-130]().
- **Algorithm Configs**:
  - `RslRlPpoAlgorithmCfg`: Configures PPO hyperparameters such as learning rate schedules, clipping parameters, GAE lambda, value loss coefficients, entropy coefficients, RND options, and symmetry options [source/isaaclab_rl/isaaclab_rl/rsl_rl/rl_cfg.py:137-201]().

Sources:
- `source/isaaclab_rl/isaaclab_rl/rsl_rl/rl_cfg.py:21-208`()

### 2.2 Distillation Configuration
Located in `isaaclab_rl.rsl_rl.distillation_cfg`, student-teacher policy distillation is configured via dedicated runner and algorithm classes [source/isaaclab_rl/isaaclab_rl/distillation_cfg.py:20-66]().
- `RslRlDistillationAlgorithmCfg`: Defines learning rates, gradient lengths, loss types (`mse` or `huber`), and optimizers for distillation [source/isaaclab_rl/isaaclab_rl/distillation_cfg.py:21-44]().
- `RslRlDistillationRunnerCfg`: Combines student and teacher `RslRlMLPModelCfg` specifications with the distillation algorithm config [source/isaaclab_rl/isaaclab_rl/distillation_cfg.py:52-66]().

Sources:
- `source/isaaclab_rl/isaaclab_rl/distillation_cfg.py:20-66`()

---

Diagram: Natural Language Space to Code Entity Space (Wrappers)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["RSL-RL Vector Environment Wrapper"]
        NL2["Stable-Baselines3 Vector Wrapper"]
        NL3["RL-Games Vector Wrapper"]
        NL4["TorchRL Environment Base"]
    end
    subgraph "CodeEntitySpace"
        CE1["RslRlVecEnvWrapper"]
        CE2["Sb3VecEnvWrapper"]
        CE3["RlGamesVecEnvWrapper"]
        CE4["IsaacLabTorchRLWrapper"]
    end
    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
```
Sources:
- `source/isaaclab_rl/isaaclab_rl/rsl_rl/vecenv_wrapper.py:30-42`()
- `source/isaaclab_rl/isaaclab_rl/sb3.py:99-106`()
- `source/isaaclab_rl/isaaclab_rl/rl_games/rl_games.py:65-67`()
- `source/isaaclab_rl/isaaclab_rl/torchrl/vecenv_wrapper.py:29-52`()

---

Diagram: Natural Language Space to Code Entity Space (Configurations)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_A["MLP Model Configuration"]
        NL_B["PPO Algorithm Settings"]
        NL_C["Policy Distillation Runner"]
        NL_D["Population-Based Training Observer"]
    end
    subgraph "CodeEntitySpace"
        CE_A["RslRlMLPModelCfg"]
        CE_B["RslRlPpoAlgorithmCfg"]
        CE_C["RslRlDistillationRunnerCfg"]
        CE_D["PbtAlgoObserver"]
    end
    NL_A --> CE_A
    NL_B --> CE_B
    NL_C --> CE_C
    NL_D --> CE_D
```
Sources:
- `source/isaaclab_rl/isaaclab_rl/rsl_rl/rl_cfg.py:22-39`()
- `source/isaaclab_rl/isaaclab_rl/rsl_rl/rl_cfg.py:137-201`()
- `source/isaaclab_rl/isaaclab_rl/distillation_cfg.py:52-66`()
- `source/isaaclab_rl/isaaclab_rl/rl_games/pbt/pbt.py:25-34`()

---

## 3. Optional Dependency Management

Isaac Lab structures extension dependencies modularly via `pyproject.toml` [source/isaaclab_rl/pyproject.toml:10-24](). Inter-package requirements within the `isaaclab_rl` module link core environment infrastructure and asset repositories while external RL libraries remain optional dependencies installed on-demand [source/isaaclab_rl/pyproject.toml:20-24]().

Sources:
- `source/isaaclab_rl/pyproject.toml:10-44`()

---

# End of 7.1 RL Framework Integration and Wrappers

---

# Page: Training Workflows

# Training Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/isaaclab/quickstart.rst](docs/source/isaaclab/quickstart.rst)
- [source/isaaclab_physx/isaaclab_physx/app/kit_launcher.py](source/isaaclab_physx/isaaclab_physx/app/kit_launcher.py)
- [source/isaaclab_physx/test/app/test_kit_launcher.py](source/isaaclab_physx/test/app/test_kit_launcher.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/cli_args_rlinf.py](source/isaaclab_rl/isaaclab_rl/entrypoints/backends/cli_args_rlinf.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/cli_args_rsl_rl.py](source/isaaclab_rl/isaaclab_rl/entrypoints/backends/cli_args_rsl_rl.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/cli_args_skrl.py](source/isaaclab_rl/isaaclab_rl/entrypoints/backends/cli_args_skrl.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_rl_games.py](source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_rl_games.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_rlinf.py](source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_rlinf.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_rsl_rl.py](source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_rsl_rl.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_sb3.py](source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_sb3.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_skrl.py](source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_skrl.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rl_games.py](source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rl_games.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rlinf.py](source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rlinf.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rsl_rl.py](source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rsl_rl.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_sb3.py](source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_sb3.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_skrl.py](source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_skrl.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/common.py](source/isaaclab_rl/isaaclab_rl/entrypoints/common.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/dispatch.py](source/isaaclab_rl/isaaclab_rl/entrypoints/dispatch.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/simple_agents.py](source/isaaclab_rl/isaaclab_rl/entrypoints/simple_agents.py)
- [source/isaaclab_rl/isaaclab_rl/skrl.py](source/isaaclab_rl/isaaclab_rl/skrl.py)
- [source/isaaclab_rl/test/test_checkpoint_manifest.py](source/isaaclab_rl/test/test_checkpoint_manifest.py)
- [source/isaaclab_rl/test/test_entrypoints.py](source/isaaclab_rl/test/test_entrypoints.py)
- [source/isaaclab_rl/test/test_entrypoints_common.py](source/isaaclab_rl/test/test_entrypoints_common.py)

</details>



This page details the training workflows within Isaac Lab’s reinforcement learning architecture. It covers the unified training entrypoints and shared common utilities, backend-specific `train_*` modules (RSL-RL, SKRL, RL-Games, Stable-Baselines3, and RLinf), agent configuration conventions, device and physics backend selection, and throughput debugging and optimization techniques.

---

## Unified Training Entrypoint Overview

Isaac Lab provides a unified training CLI and programmatic entrypoint interface that dispatches training tasks to framework-specific backend modules. This decouples command-line argument parsing, environment bootstrapping, logging initialization, and video recording setup from the underlying reinforcement learning algorithm implementations.

- Shared training and playback utilities reside in `isaaclab_rl.entrypoints.common` ([source/isaaclab_rl/isaaclab_rl/entrypoints/common.py:1-203]()).
- The common module supplies argument parsing helpers (`add_common_train_args`), frontend runtime configuration (`add_frontend_args`), video recording integration (`add_video_args`), environment creation (`create_isaaclab_env`), and seed management.
- The `--frontend` argument selector supports choosing between `"torch"` (default gymnasium-backed environment) and `"warp"` (experimental Warp runtime execution) [source/isaaclab_rl/isaaclab_rl/entrypoints/common.py:111-131]().
- Torch performance flags—such as CUDA matrix multiplication TF32 execution, cuDNN deterministic behavior, and convolution autotuning benchmarks—are scoped using `scoped_torch_backend_flags` [source/isaaclab_rl/isaaclab_rl/entrypoints/common.py:78-104]().

```mermaid
flowchart TD
  subgraph CLI["CLI Entrypoint"]
    TRAIN_PY["train.py"]
  end

  subgraph Common["isaaclab_rl.entrypoints.common"]
    PARSE_ARGS["add_common_train_args"]
    FRONTEND["add_frontend_args"]
    VIDEO["add_video_args"]
    SCOPED_FLAGS["scoped_torch_backend_flags"]
  end

  subgraph Backends["Per-Backend train_* Modules"]
    RSL_RL["train_rsl_rl.run"]
    SKRL["train_skrl.run"]
    RL_GAMES["train_rl_games.run"]
    RLINF["train_rlinf.run"]
  end

  TRAIN_PY --> PARSE_ARGS
  PARSE_ARGS --> FRONTEND
  PARSE_ARGS --> VIDEO
  SCOPED_FLAGS --> RSL_RL
  SCOPED_FLAGS --> SKRL
  SCOPED_FLAGS --> RL_GAMES
  SCOPED_FLAGS --> RLINF
```

Sources:
- [source/isaaclab_rl/isaaclab_rl/entrypoints/common.py:1-203]()

---

## Per-Backend `train_*` Modules

Each supported reinforcement learning framework implements a dedicated `train_*` module responsible for parsing specialized arguments, integrating with the framework's runner or trainer APIs, and managing the training iteration loop.

### RSL-RL Training Backend

- Defined in `isaaclab_rl.entrypoints.backends.train_rsl_rl` [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rsl_rl.py:1-121]().
- Utilizes `OnPolicyRunner` or `DistillationRunner` from the `rsl_rl` package [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rsl_rl.py:18-18]().
- Resolves task and agent configurations via `resolve_task_config` [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rsl_rl.py:126-126]().
- Supports distributed training by offsetting agent and environment seeds per process rank (`agent.seed += rank`) [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rsl_rl.py:135-139]().
- Handles automatic checkpoint resolution (`_resolve_checkpoint`) supporting local directories, file paths, Weights & Biases checkpoints, and selector keywords like `latest` or `best` [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rsl_rl.py:87-109]().

### SKRL Training Backend

- Defined in `isaaclab_rl.entrypoints.backends.train_skrl` [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_skrl.py:1-91]().
- Dynamically imports runners for PyTorch, JAX, or Warp using `import_skrl_runner` [source/isaaclab_rl/isaaclab_rl/skrl.py:61-80]().
- Wraps vectorized environments through `SkrlVecEnvWrapper`, which internally delegates to `skrl`'s wrapping infrastructure [source/isaaclab_rl/isaaclab_rl/skrl.py:112-154]().
- Normalizes configuration dictionaries, handles multi-GPU environment seeding, and dumps experiment configurations to the logging directory [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_skrl.py:104-138]().

### RL-Games Training Backend

- Defined in `isaaclab_rl.entrypoints.backends.train_rl_games` [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rl_games.py:1-125]().
- Integrates with `rl_games.torch_runner.Runner` and observer classes [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rl_games.py:20-21]().
- Supports Weights & Biases experiment tracking (`--track`, `--wandb-project-name`) [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rl_games.py:69-79]().
- Manages multi-GPU configuration flags (`config["multi_gpu"] = True`) and rank-based seed offsets [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rl_games.py:123-126]().

### RLinf Training Backend

- Defined in `isaaclab_rl.entrypoints.backends.train_rlinf` [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rlinf.py:1-62]().
- Sets up environment variable hooks (`RLINF_EXT_MODULE`) to register Isaac Lab tasks with `rlinf` [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rlinf.py:52-53]().
- Composes multi-worker configurations using Hydra and dispatches distributed components via Ray and PyTorch FSDP worker groups (`EmbodiedFSDPActor`, `MultiStepRolloutWorker`, `EnvWorker`) [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rlinf.py:63-162]().

Sources:
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rsl_rl.py:1-139]()
- [source/isaaclab_rl/isaaclab_rl/skrl.py:61-154]()
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_skrl.py:1-138]()
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rl_games.py:1-126]()
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rlinf.py:1-162]()

---

## Agent and Environment Configuration Files

Training workflows rely on two distinct configuration domains:

- **Environment Configurations**: Python data classes (e.g., `ManagerBasedRLEnvCfg`, `DirectRLEnvCfg`) specifying the simulation scene, asset parameters, observation/action manager terms, reward weights, termination criteria, and event randomizations.
- **Agent Configurations**: Framework-dependent configuration objects or dictionaries:
  - **RSL-RL**: Subclasses of `RslRlBaseRunnerCfg` defining network architectures, learning rates, entropy coefficients, and iteration counts.
  - **SKRL**: YAML or Python dictionaries parsed via Hydra containing agent hyperparameter blocks and trainer schedules.
  - **RL-Games**: Nested dictionaries rooted under a `params` key dictating network blocks, optimizer specs, and configuration parameters.

CLI arguments and Hydra overrides allow modifying these parameters dynamically without altering source files.

Sources:
- [source/isaaclab_rl/isaaclab_rl/entrypoints/common.py:31-33]()
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rsl_rl.py:126-134]()

---

## Device and Physics Backend Selection

The execution device and physics backend determine simulation throughput and feature availability:

- **Simulation Device (`--device`)**: Specifies whether computation executes on GPU or CPU (e.g., `cuda:0` or `cpu`). This is processed by launcher utilities and configured in environment simulation contexts [source/isaaclab_physx/isaaclab_physx/app/kit_launcher.py:95-154]().
- **Physics Backend Selection**: Controlled via `PhysicsCfg` definitions, resolving to PhysX (`isaacsim_physx`), Omniverse PhysX (`ovphysx`), or Newton backends (`newton_mjwarp`, `newton_xpbd`, etc.) [source/isaaclab_rl/isaaclab_rl/entrypoints/common.py:47-48]().
- Distributed training across multiple GPUs restricts execution to CUDA devices, raising configuration errors if CPU devices are requested alongside distributed flags.

Sources:
- [source/isaaclab_physx/isaaclab_physx/app/kit_launcher.py:95-154]()
- [source/isaaclab_rl/isaaclab_rl/entrypoints/common.py:47-48]()

---

## Debugging Throughput, Performance, and Determinism

To maximize training speed and ensure reproducibility, Isaac Lab incorporates several optimization and debugging controls:

- **TensorFloat-32 (TF32) Optimization**: Enabled by default for matrix multiplications on Ampere and newer architectures via `scoped_torch_backend_flags` [source/isaaclab_rl/isaaclab_rl/entrypoints/common.py:78-104]().
- **cuDNN Benchmarking**: Toggled on during training to automatically select optimal convolution algorithms for fixed tensor shapes [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rsl_rl.py:114-119]().
- **Headless Execution**: Running training workflows in headless mode (`--headless`) bypasses USD viewport rendering overhead, significantly increasing simulation steps per second.
- **Run Manifests**: Experiments automatically generate `run.json` manifests [source/isaaclab_rl/isaaclab_rl/entrypoints/common.py:42-43]() containing experiment metadata, task identifiers, and library configuration dumps for traceability.

Sources:
- [source/isaaclab_rl/isaaclab_rl/entrypoints/common.py:42-104]()
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rsl_rl.py:114-119]()

---

## Code Entity Architecture

```mermaid
flowchart TD
  subgraph EntrypointSpace["Unified Entrypoint Space"]
    CLI["train.py"]
    COMMON["isaaclab_rl.entrypoints.common"]
    DISPATCH["isaaclab_rl.entrypoints.dispatch"]
  end

  subgraph BackendSpace["Per-Backend Module Space"]
    RSL_TRAIN["train_rsl_rl.run"]
    SKRL_TRAIN["train_skrl.run"]
    RLG_TRAIN["train_rl_games.run"]
    RLINF_TRAIN["train_rlinf.run"]
  end

  subgraph WrapperSpace["Vectorized Environment Wrappers"]
    RSL_WRAP["RslRlVecEnvWrapper"]
    SKRL_WRAP["SkrlVecEnvWrapper"]
    RLG_WRAP["RlGamesVecEnvWrapper"]
  end

  subgraph LibrarySpace["RL Framework Runners"]
    RSL_RUNNER["OnPolicyRunner"]
    SKRL_RUNNER["skrl.utils.runner.torch.Runner"]
    RLG_RUNNER["rl_games.torch_runner.Runner"]
  end

  CLI --> DISPATCH
  DISPATCH --> COMMON
  COMMON --> RSL_TRAIN
  COMMON --> SKRL_TRAIN
  COMMON --> RLG_TRAIN
  COMMON --> RLINF_TRAIN

  RSL_TRAIN --> RSL_WRAP
  SKRL_TRAIN --> SKRL_WRAP
  RLG_TRAIN --> RLG_WRAP

  RSL_WRAP --> RSL_RUNNER
  SKRL_WRAP --> SKRL_RUNNER
  RLG_WRAP --> RLG_RUNNER
```

Sources:
- [source/isaaclab_rl/isaaclab_rl/entrypoints/common.py:1-203]()
- [source/isaaclab_rl/isaaclab_rl/skrl.py:112-154]()
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rsl_rl.py:1-121]()
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_skrl.py:1-91]()
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rl_games.py:1-125]()

---

# Page: Evaluation and Policy Playing

# Evaluation and Policy Playing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/isaaclab/quickstart.rst](docs/source/isaaclab/quickstart.rst)
- [source/isaaclab/isaaclab/envs/direct_marl_env.py](source/isaaclab/isaaclab/envs/direct_marl_env.py)
- [source/isaaclab/isaaclab/envs/direct_marl_env_cfg.py](source/isaaclab/isaaclab/envs/direct_marl_env_cfg.py)
- [source/isaaclab/isaaclab/envs/direct_rl_env.py](source/isaaclab/isaaclab/envs/direct_rl_env.py)
- [source/isaaclab/isaaclab/envs/direct_rl_env_cfg.py](source/isaaclab/isaaclab/envs/direct_rl_env_cfg.py)
- [source/isaaclab/isaaclab/envs/manager_based_env.py](source/isaaclab/isaaclab/envs/manager_based_env.py)
- [source/isaaclab/isaaclab/envs/manager_based_env_cfg.py](source/isaaclab/isaaclab/envs/manager_based_env_cfg.py)
- [source/isaaclab/isaaclab/envs/manager_based_rl_env.py](source/isaaclab/isaaclab/envs/manager_based_rl_env.py)
- [source/isaaclab/isaaclab/envs/manager_based_rl_env_cfg.py](source/isaaclab/isaaclab/envs/manager_based_rl_env_cfg.py)
- [source/isaaclab/isaaclab/envs/mdp/commands/pose_2d_command.py](source/isaaclab/isaaclab/envs/mdp/commands/pose_2d_command.py)
- [source/isaaclab/isaaclab/envs/mdp/commands/pose_command.py](source/isaaclab/isaaclab/envs/mdp/commands/pose_command.py)
- [source/isaaclab/isaaclab/envs/mdp/commands/velocity_command.py](source/isaaclab/isaaclab/envs/mdp/commands/velocity_command.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/cli_args_rsl_rl.py](source/isaaclab_rl/isaaclab_rl/entrypoints/backends/cli_args_rsl_rl.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/cli_args_skrl.py](source/isaaclab_rl/isaaclab_rl/entrypoints/backends/cli_args_skrl.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_rl_games.py](source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_rl_games.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_rsl_rl.py](source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_rsl_rl.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_sb3.py](source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_sb3.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_skrl.py](source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_skrl.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rl_games.py](source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rl_games.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rsl_rl.py](source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_rsl_rl.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_sb3.py](source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_sb3.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_skrl.py](source/isaaclab_rl/isaaclab_rl/entrypoints/backends/train_skrl.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/common.py](source/isaaclab_rl/isaaclab_rl/entrypoints/common.py)
- [source/isaaclab_rl/isaaclab_rl/entrypoints/dispatch.py](source/isaaclab_rl/isaaclab_rl/entrypoints/dispatch.py)
- [source/isaaclab_rl/isaaclab_rl/skrl.py](source/isaaclab_rl/isaaclab_rl/skrl.py)
- [source/isaaclab_rl/test/test_checkpoint_manifest.py](source/isaaclab_rl/test/test_checkpoint_manifest.py)
- [source/isaaclab_rl/test/test_entrypoints_common.py](source/isaaclab_rl/test/test_entrypoints_common.py)

</details>



## Purpose and Scope

This page details the evaluation and policy playing workflows in Isaac Lab, covering the entrypoints used to run pretrained RL policies in simulation environments. It addresses common features across RL backend frameworks such as RSL-RL, SKRL, RL-Games, and Stable-Baselines3 including checkpoint loading strategies, zero/random agents, video recording support, multi-agent handling, and backend-specific nuances. This leaf page explains implementation details, data flows, key classes and functions, and includes diagrams to clarify the relationships between natural language concepts and code entities.

For training workflows, see [7.2 Training Workflows](7.2). For policy deployment beyond Isaac Lab, refer to [7.5 Policy Export and Deployment (LEAPP)](7.5).

Sources: `source/isaaclab_rl/isaaclab_rl/entrypoints/common.py:1-203](), [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_skrl.py:1-172](), [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_rsl_rl.py:1-157]()

---

## Play Entrypoints and Data Flow

Evaluation is executed via dedicated play entrypoints, typically implemented as `play.py` scripts per RL library backend (e.g., `play_skrl.py`, `play_rsl_rl.py`, `play_rl_games.py`). Each script:

- Parses command-line interface (CLI) arguments including task name, checkpoint selection, video recording options, real-time mode, and random seed via `_parse_args()` [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_skrl.py:63-77]().
- Launches the Isaac Sim application and loads the environment and agent configurations using Hydra and `resolve_task_config()` [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_skrl.py:119-125]().
- Resolves the checkpoint to be evaluated through pretrained registries, explicit paths, or selector keywords like `latest` or `best` via `_resolve_checkpoint()` [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_skrl.py:80-102]().
- Creates the Gym environment instance using `create_isaaclab_env()` and wraps it for MARL compatibility if required [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_skrl.py:150-155]().
- Configures step-driven video recording via `apply_video_recording()` [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_skrl.py:147]().
- Instantiates the framework-specific runner or agent, loads checkpoint weights, disables training modes, and executes the inference loop [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_skrl.py:164-171]().

### Play Script Data Flow and Code Mapping
```mermaid
graph TB
    CLI["_parse_args()"] --> LAUNCH["launch_simulation()"]
    LAUNCH --> HYDRA["resolve_task_config()"]
    HYDRA --> CHK["_resolve_checkpoint()"]
    CHK --> ENV["create_isaaclab_env()"]
    ENV --> WRAP["SkrlVecEnvWrapper / RslRlVecEnvWrapper"]
    WRAP --> RUNNER["import_skrl_runner() / OnPolicyRunner"]
    RUNNER --> LOOP["Inference Loop (env.step)"]

    subgraph "Code Entities"
        CLI
        LAUNCH
        HYDRA
        CHK
        ENV
        WRAP
        RUNNER
        LOOP
    end
```

Sources: `source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_skrl.py:63-172](), [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_rsl_rl.py:55-157]()

---

## Zero and Random Agents

While standard evaluation pipelines operate on pretrained policies, Isaac Lab supports zero and random agents for benchmarking, debugging, and baseline verification. These agents bypass checkpoint loading and execute environment steps with constant zero actions or uniformly sampled stochastic actions from the environment's action space. They are typically invoked via specialized script entrypoints or configuration flags that instantiate `gym.Env` directly without wrapping an external RL runner.

Sources: `source/isaaclab/isaaclab/envs/direct_rl_env.py:70-118](), [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:66-92]()

---

## Video Recording During Play

Isaac Lab integrates step-driven video recording directly into the environment and stepping loop via the `VideoRecorder` class (`[source/isaaclab/isaaclab/envs/utils/video_recorder.py]()`). Key implementation aspects include:

- **Triggering:** Enabled via the `--video` CLI flag or `VideoRecorderCfg` configurations.
- **Sources:** Supports visualizers (`viz:kit`, `viz:newton_gl`, `viz:newton_rtx`, `viz:viser`, `viz:rerun`) and scene sensors (`sensor:<name>:<channel>`).
- **Buffers and Clips:** Frames are captured post-step via `render_rgb_array()` and buffered until clip length thresholds are reached, then written asynchronously to disk in the experiment log directory.
- **Graceful Failure:** Runtime errors during frame capture are logged once and suppressed to prevent simulation crashes.

### Video Recorder Data Flow
```mermaid
graph TB
    CFG["VideoRecorderCfg"] --> REC["VideoRecorder"]
    REC --> ENV["ManagerBasedRLEnv / DirectRLEnv"]
    ENV -. "env.step()" .-> REC
    REC --> CAP["render_rgb_array() / sensor"]
    CAP --> BUF["Frame Buffer"]
    BUF --> DISK["Export MP4 to log_dir"]

    subgraph "Video Subsystem"
        CFG
        REC
        CAP
        BUF
        DISK
    end
```

Sources: `source/isaaclab/isaaclab/envs/utils/video_recorder.py:1-164](), [source/isaaclab_rl/entrypoints/common.py:134-167]()

---

## MARL Handling During Play

Multi-Agent Reinforcement Learning environments (`DirectMARLEnvCfg` and `DirectMARLEnv`) manage multiple agents within a single simulation instance. Because standard RL evaluation runners expect single-agent or vectorized batched tensor layouts, Isaac Lab applies conversion wrappers.

When `env_cfg` is an instance of `DirectMARLEnvCfg` and the algorithm operates in single-agent mode, `create_isaaclab_env()` invokes the conversion utility `convert_marl_to_single_agent` or multiplexes the multi-agent observations and actions into a unified single-agent interface.

Sources: `source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_skrl.py:150-155](), [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_rsl_rl.py:127-132]()

---

## Library-Specific Nuances

### RSL-RL Backend
- Uses `OnPolicyRunner` or `DistillationRunner` from `rsl_rl.runners`.
- Wraps environments with `RslRlVecEnvWrapper` (`[source/isaaclab_rl/isaaclab_rl/rsl_rl/]()`) supporting action clipping.
- Exports policies to JIT (`policy.pt`) and ONNX (`policy.onnx`) during playback startup.
- Fetches observations using `env.get_observations()`.

### SKRL Backend
- Supports Torch, JAX, and Warp ML frameworks via `import_skrl_runner()` (`[source/isaaclab_rl/isaaclab_rl/skrl.py:61-80]()`).
- Wraps environments using `SkrlVecEnvWrapper` (`[source/isaaclab_rl/isaaclab_rl/skrl.py:112-154]()`).
- Sets agent evaluation mode via `runner.agent.enable_training_mode(False)` to suppress exploration noise.

### RL-Games Backend
- Uses `Runner` and `BasePlayer` instances (`[source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_rl_games.py:16-17]()`).
- Manages recurrent states for RNN policies by calling `agent.init_rnn()`.
- Wraps environments with `RlGamesVecEnvWrapper`.

### Stable-Baselines3 Backend
- Loads policies via `PPO.load()` and restores normalization statistics using `VecNormalize`.
- Wraps environments with `Sb3VecEnvWrapper`.

Sources: `source/isaaclab_rl/isaaclab_rl/skrl.py:1-154](), [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_rsl_rl.py:10-157]()

---

## Detailed Code Mapping: Natural Language to Code Entities

### Framework and Class Mapping
```mermaid
graph TB
    RSL["RSL-RL Framework"] --> RSL_RUNNER["OnPolicyRunner"]
    RSL --> RSL_WRAP["RslRlVecEnvWrapper"]
    
    SKRL["SKRL Framework"] --> SKRL_RUNNER["Runner"]
    SKRL --> SKRL_WRAP["SkrlVecEnvWrapper"]

    RLG["RL-Games Framework"] --> RLG_RUNNER["Runner"]
    RLG --> RLG_WRAP["RlGamesVecEnvWrapper"]

    SB3["Stable-Baselines3"] --> SB3_AGENT["PPO"]
    SB3 --> SB3_WRAP["Sb3VecEnvWrapper"]

    subgraph "Code Entity Map"
        RSL
        RSL_RUNNER
        RSL_WRAP
        SKRL
        SKRL_RUNNER
        SKRL_WRAP
        RLG
        RLG_RUNNER
        RLG_WRAP
        SB3
        SB3_AGENT
        SB3_WRAP
    end
```

Sources: `source/isaaclab_rl/isaaclab_rl/skrl.py:61-154](), [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_rsl_rl.py:15-27]()

---

## Real-Time Playback Mode

Play entrypoints support the `--real-time` CLI flag to synchronize simulation stepping with wall-clock time matching `step_dt`:

```python
dt = env.unwrapped.step_dt
while True:
    start = time.time()
    actions = policy(obs)
    obs, _, dones, _ = env.step(actions)
    time.sleep(max(0, dt - (time.time() - start)))
```

Sources: `source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_skrl.py:1-172](), [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_rsl_rl.py:1-157]()

---

## CLI Arguments Summary

| Argument | Description |
| --- | --- |
| `--task` | Task/environment name for evaluation. |
| `--checkpoint` | Path or keyword (`latest`, `best`, `pretrained`) to select model checkpoint. |
| `--video` | Enable video recording; optionally specifies capture source. |
| `--video_length` | Number of environment steps per video clip. |
| `--video_interval` | Interval (steps) between video clips. |
| `--real-time` | Synchronize simulation with wall-clock time. |
| `--seed` | Random seed value for determinism. |
| `--ml_framework` | ML framework selection for SKRL (`torch`, `jax`, `warp`). |

Sources: `source/isaaclab_rl/isaaclab_rl/entrypoints/common.py:110-187](), [source/isaaclab_rl/isaaclab_rl/entrypoints/backends/play_skrl.py:63-77]()

---

# Page: Checkpoint Management

# Checkpoint Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/benchmarks/README.md](docs/source/_static/benchmarks/README.md)
- [docs/source/_static/benchmarks/coverage-configurations.csv](docs/source/_static/benchmarks/coverage-configurations.csv)
- [docs/source/_static/benchmarks/coverage-environments.csv](docs/source/_static/benchmarks/coverage-environments.csv)
- [docs/source/_static/benchmarks/coverage-observed-profiles.csv](docs/source/_static/benchmarks/coverage-observed-profiles.csv)
- [docs/source/_static/benchmarks/environment-performance-develop.csv](docs/source/_static/benchmarks/environment-performance-develop.csv)
- [docs/source/_static/benchmarks/environment-performance-release.csv](docs/source/_static/benchmarks/environment-performance-release.csv)
- [docs/source/_static/css/environment-browser.css](docs/source/_static/css/environment-browser.css)
- [docs/source/_static/css/environment-browser.js](docs/source/_static/css/environment-browser.js)
- [docs/source/api/lab/isaaclab.sim.rst](docs/source/api/lab/isaaclab.sim.rst)
- [scripts/tools/test/test_train_and_publish_checkpoints.py](scripts/tools/test/test_train_and_publish_checkpoints.py)
- [scripts/tools/train_and_publish_checkpoints.py](scripts/tools/train_and_publish_checkpoints.py)
- [source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py](source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py)
- [source/isaaclab_rl/test/test_pretrained_checkpoint.py](source/isaaclab_rl/test/test_pretrained_checkpoint.py)
- [source/isaaclab_tasks/isaaclab_tasks/core/cartpole/__init__.py](source/isaaclab_tasks/isaaclab_tasks/core/cartpole/__init__.py)
- [tools/environ_docs.py](tools/environ_docs.py)
- [tools/test/test_environ_docs.py](tools/test/test_environ_docs.py)
- [tools/update_environments_rst.py](tools/update_environments_rst.py)

</details>



This page describes Isaac Lab's system for managing pre-trained reinforcement learning checkpoints through their complete lifecycle: training, review, publishing to Nucleus servers, and retrieval with local caching. The checkpoint management infrastructure enables reproducible policy distribution, backend-aware checkpoint tracking, and sharing across teams.

For information about training workflows and RL framework integration, see [7.1 RL Framework Integration and Wrappers](). For policy evaluation and playback, see [7.3 Evaluation and Policy Playing]().

Sources: [scripts/tools/train_and_publish_checkpoints.py:6-53](), [source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:1-67]()

---

## Checkpoint Management Architecture and Data Flow

The checkpoint management system coordinates multiple modules and scripts that interact via well-defined file conventions and runtime calls. The diagram below associates system operations with concrete code entities.

```mermaid
graph TB
  subgraph Training["Training Space"]
    A1["train_and_publish_checkpoints.py"] --> A2["WORKFLOW_TRAINER[workflow]"]
    A2 --> A3["logs/{workflow}/{task_name}"]
    A3 --> A4["get_pretrained_checkpoint_filename()"]
  end

  subgraph Review["Review Space"]
    B1["train_and_publish_checkpoints.py"] --> B2["WORKFLOW_PLAYER[workflow]"]
    B2 --> B3["visual inspection"]
    B3 --> B4["pretrained_checkpoint_review.json"]
  end

  subgraph Publishing["Publishing Space"]
    C1["train_and_publish_checkpoints.py"] --> C2["publish_pretrained_checkpoint()"]
    C2 --> C3["omni.client.copy_file()"]
    C3 --> C4["PRETRAINED_CHECKPOINT_PATH"]
  end

  subgraph Retrieval["Retrieval Space"]
    D1["play.py"] --> D2["get_published_pretrained_checkpoint()"]
    D2 --> D3[".pretrained_checkpoints/{workflow}/"]
    D3 --> D4["ISAACLAB_NUCLEUS_DIR"]
  end
```

**Checkpoint Management Sequence**: Phases include automated training using `WORKFLOW_TRAINER`, manual review through `WORKFLOW_PLAYER` recording outcomes into `pretrained_checkpoint_review.json`, uploading via `publish_pretrained_checkpoint()` to `PRETRAINED_CHECKPOINT_PATH`, and local resolution via `get_published_pretrained_checkpoint()`.

Sources: [scripts/tools/train_and_publish_checkpoints.py:6-338](), [source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:1-131]()

---

## Pretrained Checkpoint Manifest and Naming

### Naming and Storage Conventions

Isaac Lab uses structured naming conventions for pretrained checkpoints to encode the task name, backend selections, presets, and RL workflow:

- **Task**: Full registered task identifier (e.g., `Isaac-Cartpole`).
- **Presets**: Non-default domain presets affecting policy compatibility, concatenated with underscores [source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:82-95]().
- **Physics backend**: Normalized physics backend name (e.g., `"physx"`, `"newtonmjwarp"`) [source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:91-93]().
- **Render backend**: Normalized renderer name (e.g., `"rtx"`, `"newton"`, `"none"` for state-only tasks) [source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:93-94]().
- **Workflow**: RL training framework (`rl_games`, `rsl_rl`, `sb3`, `skrl`) [source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:29-30]().
- **File extension**: Workflow-specific checkpoint file extension (`.pth`, `.pt`, `.zip`) [source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:52-58]().

The backend-aware naming pattern implemented by `get_pretrained_checkpoint_filename()` is [source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:74-119]():

```text
<task_name>[_<preset_names>]_<physics_backend>_<render_backend>_<rl_library><extension>
```

If both backend identifiers are omitted, legacy workflow-specific filenames are returned (`checkpoint.pth`, `checkpoint.pt`, `checkpoint.zip`) [source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:84-108]().

### Example File Names

| Filename | Description | Code Mapping |
| --- | --- | --- |
| `Isaac-Cartpole_depth_physx_none_rsl_rl.pt` | PhysX backend, no rendering, preset `depth`, rsl_rl workflow | `WORKFLOW_PRETRAINED_CHECKPOINT_EXTENSIONS["rsl_rl"]` [source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:54]() |
| `Isaac-Shadow-Handover-Direct_newtonmjwarp_none_skrl.pt` | Newton MJWarp solver, no rendering, skrl workflow | `WORKFLOW_PRETRAINED_CHECKPOINT_EXTENSIONS["skrl"]` [source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:56]() |
| `checkpoint.pth` | Legacy filename for rl_games without backend awareness | `WORKFLOW_PRETRAINED_CHECKPOINT_FILENAMES["rl_games"]` [source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:45]() |

Sources: [source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:29-119]()

---

## Backend Name Resolution and Preset Detection

The `isaaclab_rl` utility module provides helper functions to map environment configurations and runtime arguments into checkpoint metadata.

- `get_pretrained_checkpoint_backend_names(env_cfg)` inspects an environment configuration object (`ManagerBasedRLEnvCfg`, `DirectRLEnvCfg`, or `DirectMARLEnvCfg`) to extract normalized physics and render backend strings [source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:168-176]().
- `get_pretrained_checkpoint_preset_names(task_name, overrides=None)` extracts non-default domain preset names from Hydra-style overrides (`sys.argv` by default) that affect checkpoint identity, omitting default or typed backend presets [source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:122-166]().

```mermaid
flowchart TD
  EnvCfg["ManagerBasedRLEnvCfg"] --> GetBackends["get_pretrained_checkpoint_backend_names()"]
  GetBackends --> ParsePhys["Extract sim.physics config"]
  GetBackends --> ParseRend["Extract camera.renderer_cfg config"]
  ParsePhys --> PhysName["Physics Backend Name"]
  ParseRend --> RendName["Render Backend Name"]
  PhysName --> Combine["(physics_backend, render_backend)"]
  RendName --> Combine
```

Sources: [source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:122-176]()

---

## The Training and Publishing Script: `train_and_publish_checkpoints.py`

### Purpose and Usage

The script `scripts/tools/train_and_publish_checkpoints.py` automates training, collection, review, and publication across supported RL workflows [scripts/tools/train_and_publish_checkpoints.py:6-57]().

- **Key CLI Options**:
  - `--train`: Run full training for selected jobs [scripts/tools/train_and_publish_checkpoints.py:170]().
  - `--smoke`: Run a single-iteration smoke test of training [scripts/tools/train_and_publish_checkpoints.py:171]().
  - `--collect`: Collect checkpoints from completed runs without training [scripts/tools/train_and_publish_checkpoints.py:172]().
  - `--publish_checkpoint`: Publish collected and reviewed checkpoints [scripts/tools/train_and_publish_checkpoints.py:173]().
  - `--review`: Launch interactive review sessions [scripts/tools/train_and_publish_checkpoints.py:174]().
  - `--list`: List matching checkpoint jobs [scripts/tools/train_and_publish_checkpoints.py:175]().
  - `--core`: Target the preferred core-task training matrix [scripts/tools/train_and_publish_checkpoints.py:179]().

Jobs are instantiated as `CheckpointJob` dataclass objects holding workflow, task name, physics backend, render backend, and preset names [scripts/tools/train_and_publish_checkpoints.py:110-156]().

```mermaid
sequenceDiagram
    participant CLI as train_and_publish_checkpoints.py
    participant Job as CheckpointJob
    participant Trainer as WORKFLOW_TRAINER[workflow]
    participant Publisher as publish_pretrained_checkpoint()

    CLI->>Job: Initialize job configuration
    Job->>Trainer: uv run isaaclab train --rl_library <workflow> [preset_args]
    Trainer-->>CLI: Complete training & save checkpoints
    CLI->>Publisher: Upload via omni.client.copy_file()
    Publisher-->>CLI: Published to Nucleus
```

Sources: [scripts/tools/train_and_publish_checkpoints.py:6-338](), [source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:26-174]()

---

## Checkpoint Review System

Before publishing, policies undergo visual inspection through the interactive review workflow:

- The review action runs the workflow playback script using `WORKFLOW_PLAYER` [source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:38-42]().
- The user provides acceptance verdicts (`'y'`, `'n'`, or `'u'` for undetermined).
- Verdicts and optional notes are saved in `<run_dir>/pretrained_checkpoint_review.json` [scripts/tools/train_and_publish_checkpoints.py:260-291]().

```json
{
  "reviewed": true,
  "result": "accepted",
  "notes": "Validated stable locomotion across uneven terrain."
}
```

Sources: [scripts/tools/train_and_publish_checkpoints.py:203-291]()

---

## Publishing Checkpoints to Nucleus

Publishing transfers verified checkpoints from local disk storage to the remote Nucleus repository [scripts/tools/train_and_publish_checkpoints.py:293-338]().

- **Preconditions**:
  - Training must be marked complete via `.pretrained_checkpoint_training_complete` [scripts/tools/train_and_publish_checkpoints.py:105]().
  - The checkpoint review status must be `'accepted'`, unless overridden with `--force` [scripts/tools/train_and_publish_checkpoints.py:182]().
  - The Nucleus asset root `NUCLEUS_ASSET_ROOT_DIR` must be configured [source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:69-71]().
- **Upload Mechanism**: Uses `omni.client.copy_file()` to copy checkpoint files into `PRETRAINED_CHECKPOINT_PATH / {workflow} / <checkpoint_filename>` [source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:26-27]().

Sources: [scripts/tools/train_and_publish_checkpoints.py:293-338](), [source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:26-92]()

---

## Retrieval and Caching of Pretrained Checkpoints

When running inference or playback with `--use_pretrained_checkpoint`, the framework invokes `get_published_pretrained_checkpoint()` [source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:78]():

- Checks local cache storage at `.pretrained_checkpoints/{workflow}/{task_name}/<checkpoint_filename>` [source/isaaclab_rl/test/test_pretrained_checkpoint.py:73-75]().
- On a cache miss, retrieves the checkpoint file from `ISAACLAB_NUCLEUS_DIR/PretrainedCheckpoints` [source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:26-27]().
- Returns the local filesystem path for loading into the RL agent.

Sources: [source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:105-131](), [source/isaaclab_rl/test/test_pretrained_checkpoint.py:69-80]()

---

## Summary of Key Functions and Classes

| Code Entity | Description | Location |
| --- | --- | --- |
| `CheckpointJob` | Dataclass encapsulating a training, preset, and backend job | `scripts/tools/train_and_publish_checkpoints.py:110-156` |
| `get_pretrained_checkpoint_filename()` | Compute backend-aware checkpoint filename string | `source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:74-119` |
| `get_pretrained_checkpoint_preset_names()` | Extract non-default domain preset names for checkpoint identity | `source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:122-166` |
| `get_pretrained_checkpoint_backend_names()` | Determine normalized physics and render backend names | `source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:168-176` |
| `get_published_pretrained_checkpoint()` | Retrieve checkpoint path locally, downloading from Nucleus if missing | `source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:105-131` |
| `publish_pretrained_checkpoint()` | Perform Nucleus upload with validation checks | `scripts/tools/train_and_publish_checkpoints.py:293-338` |

Sources: [scripts/tools/train_and_publish_checkpoints.py:110-338](), [source/isaaclab_rl/isaaclab_rl/utils/pretrained_checkpoint.py:74-176]()

---

# Page: Policy Export and Deployment (LEAPP)

# Policy Export and Deployment (LEAPP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/css/custom.css](docs/source/_static/css/custom.css)
- [docs/source/api/lab/isaaclab.envs.leapp_deployment_env.rst](docs/source/api/lab/isaaclab.envs.leapp_deployment_env.rst)
- [docs/source/api/lab/isaaclab.envs.rst](docs/source/api/lab/isaaclab.envs.rst)
- [docs/source/concepts/_renderer_gallery.rst](docs/source/concepts/_renderer_gallery.rst)
- [docs/source/concepts/renderers.rst](docs/source/concepts/renderers.rst)
- [docs/source/concepts/schema_cfgs.rst](docs/source/concepts/schema_cfgs.rst)
- [docs/source/how-to/make_fixed_prim.rst](docs/source/how-to/make_fixed_prim.rst)
- [docs/source/how-to/prepare_asset_for_newton.rst](docs/source/how-to/prepare_asset_for_newton.rst)
- [docs/source/how-to/write_articulation_cfg.rst](docs/source/how-to/write_articulation_cfg.rst)
- [docs/source/policy_deployment/02_gear_assembly/gear_assembly_policy.rst](docs/source/policy_deployment/02_gear_assembly/gear_assembly_policy.rst)
- [docs/source/policy_deployment/03_compass_with_NuRec/compass_navigation_policy_with_NuRec.rst](docs/source/policy_deployment/03_compass_with_NuRec/compass_navigation_policy_with_NuRec.rst)
- [docs/source/policy_deployment/04_reach/reach_policy.rst](docs/source/policy_deployment/04_reach/reach_policy.rst)
- [docs/source/policy_deployment/05_leapp/deploying_exported_policies_with_leapp.rst](docs/source/policy_deployment/05_leapp/deploying_exported_policies_with_leapp.rst)
- [docs/source/policy_deployment/05_leapp/exporting_direct_workflow_policies_with_leapp.rst](docs/source/policy_deployment/05_leapp/exporting_direct_workflow_policies_with_leapp.rst)
- [docs/source/policy_deployment/05_leapp/exporting_policies_with_leapp.rst](docs/source/policy_deployment/05_leapp/exporting_policies_with_leapp.rst)
- [docs/source/refs/troubleshooting.rst](docs/source/refs/troubleshooting.rst)
- [scripts/tools/convert_instanceable.py](scripts/tools/convert_instanceable.py)
- [scripts/tutorials/01_assets/run_surface_gripper.py](scripts/tutorials/01_assets/run_surface_gripper.py)
- [source/isaaclab/isaaclab/assets/articulation/base_articulation.py](source/isaaclab/isaaclab/assets/articulation/base_articulation.py)
- [source/isaaclab/isaaclab/assets/articulation/base_articulation_data.py](source/isaaclab/isaaclab/assets/articulation/base_articulation_data.py)
- [source/isaaclab/isaaclab/assets/cable_object/base_cable_object_data.py](source/isaaclab/isaaclab/assets/cable_object/base_cable_object_data.py)
- [source/isaaclab/isaaclab/envs/__init__.py](source/isaaclab/isaaclab/envs/__init__.py)
- [source/isaaclab/isaaclab/envs/__init__.pyi](source/isaaclab/isaaclab/envs/__init__.pyi)
- [source/isaaclab/isaaclab/envs/mdp/actions/binary_joint_actions.py](source/isaaclab/isaaclab/envs/mdp/actions/binary_joint_actions.py)
- [source/isaaclab/isaaclab/envs/mdp/actions/surface_gripper_actions.py](source/isaaclab/isaaclab/envs/mdp/actions/surface_gripper_actions.py)
- [source/isaaclab/isaaclab/envs/ui/viewport_camera_controller.py](source/isaaclab/isaaclab/envs/ui/viewport_camera_controller.py)
- [source/isaaclab/isaaclab/sensors/camera/camera_data.py](source/isaaclab/isaaclab/sensors/camera/camera_data.py)
- [source/isaaclab/isaaclab/sensors/joint_wrench/base_joint_wrench_sensor_data.py](source/isaaclab/isaaclab/sensors/joint_wrench/base_joint_wrench_sensor_data.py)
- [source/isaaclab/isaaclab/sensors/ray_caster/__init__.py](source/isaaclab/isaaclab/sensors/ray_caster/__init__.py)
- [source/isaaclab/isaaclab/sensors/ray_caster/multi_mesh_ray_caster_camera_data.py](source/isaaclab/isaaclab/sensors/ray_caster/multi_mesh_ray_caster_camera_data.py)
- [source/isaaclab/isaaclab/sensors/ray_caster/multi_mesh_ray_caster_data.py](source/isaaclab/isaaclab/sensors/ray_caster/multi_mesh_ray_caster_data.py)
- [source/isaaclab/isaaclab/utils/leapp/export_annotator.py](source/isaaclab/isaaclab/utils/leapp/export_annotator.py)
- [source/isaaclab/isaaclab/utils/leapp/leapp_semantics.py](source/isaaclab/isaaclab/utils/leapp/leapp_semantics.py)
- [source/isaaclab/isaaclab/utils/leapp/proxy.py](source/isaaclab/isaaclab/utils/leapp/proxy.py)
- [source/isaaclab/isaaclab/utils/mesh.py](source/isaaclab/isaaclab/utils/mesh.py)
- [source/isaaclab/test/envs/mdp/test_actions.py](source/isaaclab/test/envs/mdp/test_actions.py)
- [source/isaaclab_rl/test/export/leapp_initialized_checkpoints.py](source/isaaclab_rl/test/export/leapp_initialized_checkpoints.py)
- [source/isaaclab_rl/test/export/leapp_tensor_env.py](source/isaaclab_rl/test/export/leapp_tensor_env.py)
- [source/isaaclab_rl/test/export/leapp_test_tasks.py](source/isaaclab_rl/test/export/leapp_test_tasks.py)
- [source/isaaclab_rl/test/export/test_leapp_export_flow.py](source/isaaclab_rl/test/export/test_leapp_export_flow.py)
- [source/isaaclab_rl/test/export/test_leapp_proxy.py](source/isaaclab_rl/test/export/test_leapp_proxy.py)
- [source/isaaclab_rl/test/export/test_leapp_selectors.py](source/isaaclab_rl/test/export/test_leapp_selectors.py)
- [source/isaaclab_tasks/test/core/test_franka_cable_partition_bounds.py](source/isaaclab_tasks/test/core/test_franka_cable_partition_bounds.py)

</details>



This page covers the technical implementation, proxy architecture, data flow, and deployment workflows for policy export using **LEAPP** (Lightweight Export Annotations for Policy Pipelines) within Isaac Lab. 

Scope includes LEAPP export annotation mechanics, proxy-based patching, the `LeappDeploymentEnv` runtime environment, JIT/ONNX export pipelines per RL backend, and concrete policy deployment guides (gear assembly, reach, COMPASS/NuRec navigation, and SO101 typing).

---

## 1. LEAPP Export Annotation and Proxy Architecture

Isaac Lab leverages LEAPP to trace data flowing from simulation observations into policy networks and from policy outputs back into simulation actions. This is achieved via proxy wrappers around environment and articulation data structures [source/isaaclab/isaaclab/utils/leapp/export_annotator.py:6-31]().

### Export Mechanics and Data Flow

- **Observation terms** interact with an `_EnvProxy` which yields `_EntityProxy` instances [source/isaaclab/isaaclab/utils/leapp/export_annotator.py:16-17](). These proxies intercept property reads and decorate them with LEAPP input annotations via `leapp.annotate.input_tensors()` [source/isaaclab_rl/test/export/test_leapp_export_flow.py:93-100]().
- **Action terms** replace the underlying asset attribute with an `_ArticulationWriteProxy` that intercepts `_leapp_semantics`-decorated write methods and routes `.data` reads through the identical annotating data proxy utilized by observations [source/isaaclab/isaaclab/utils/leapp/export_annotator.py:17-18]().
- **Cache Lifecycle**: During play-mode export, the deduplication cache clears before `compute()`, observation terms populate the cache, traced tensors propagate through the neural network during policy inference, raw actions are registered as buffers, and `apply_action()` reuses cached tensors for state reads while capturing write outputs for `output_tensors()` [source/isaaclab/isaaclab/utils/leapp/export_annotator.py:20-31]().
- **Gain Export Special Handling**: PD gains (`kp` and `kd`) are extracted from actuator collections as joint-indexed tensors with corresponding write connection metadata via `_gain_semantics` [source/isaaclab/isaaclab/utils/leapp/export_annotator.py:90-101]() and `_effective_joint_gains()` [source/isaaclab/isaaclab/utils/leapp/export_annotator.py:103-131]().

### Diagram: LEAPP Export Annotation Architecture (Code Entity Bridge)

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        Obs["Observation Term Evaluation"]
        Act["Action Term Processing"]
        Cache["Deduplication Cache"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        EnvProxy["isaaclab.utils.leapp.proxy._EnvProxy"]
        EntityProxy["isaaclab.utils.leapp.proxy._EntityProxy"]
        ArtProxy["isaaclab.utils.leapp.proxy._ArticulationWriteProxy"]
        Annotator["isaaclab.utils.leapp.export_annotator"]
        LeappAnnotate["leapp.annotate.input_tensors / output_tensors"]
    end

    Obs --> EnvProxy
    EnvProxy --> EntityProxy
    EntityProxy --> Annotator
    Act --> ArtProxy
    ArtProxy --> Annotator
    Annotator --> LeappAnnotate
    LeappAnnotate --> Cache

    classDef ns fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class Obs,Act,Cache ns;
```

Sources: [source/isaaclab/isaaclab/utils/leapp/export_annotator.py:6-131](), [source/isaaclab_rl/test/export/test_leapp_export_flow.py:93-100]()

---

## 2. LEAPP Deployment Environment (`LeappDeploymentEnv`)

`LeappDeploymentEnv` provides a lightweight deployment runtime within Isaac Lab that bypasses standard RL manager structures (rewards, termination, and observation managers) in favor of direct semantic wiring [docs/source/api/lab/isaaclab.envs.leapp_deployment_env.rst]().

### Implementation and Data Wiring

- **Semantic Connection Strings**: The deployment environment parses LEAPP YAML metadata containing string expressions [docs/source/policy_deployment/05_leapp/exporting_policies_with_leapp.rst:75-78]():
  - `state:{entity}:{property}`: Resolves simulation states directly from scene entity data containers.
  - `command:{command_term}`: Pulls active commands from the `CommandManager`.
  - `write:{entity}:{method}`: Directs policy action outputs back to articulation or simulation write functions with optional joint indexing.
- **Inference Manager Integration**: Instantiates `leapp.InferenceManager` to manage model execution, state buffering, and recurrent tensor propagation across simulation steps [source/isaaclab/isaaclab/envs/leapp_deployment_env.py:11-184]().

### Diagram: LEAPP Deployment Environment Data Wiring (Code Entity Bridge)

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        SceneState["Scene Entity State"]
        CommandSource["Command Source"]
        PolicyModel["Exported Policy Model"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        EnvClass["isaaclab.envs.leapp_deployment_env.LeappDeploymentEnv"]
        InfManager["leapp.InferenceManager"]
        SceneObj["isaaclab.scene.InteractiveScene"]
        CmdMgr["isaaclab.managers.CommandManager"]
    end

    SceneState --> SceneObj
    SceneObj --> EnvClass
    CommandSource --> CmdMgr
    CmdMgr --> EnvClass
    EnvClass --> InfManager
    InfManager --> PolicyModel

    classDef ns fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class SceneState,CommandSource,PolicyModel ns;
```

Sources: [source/isaaclab/isaaclab/envs/leapp_deployment_env.py:11-184](), [docs/source/policy_deployment/05_leapp/exporting_policies_with_leapp.rst:75-78]()

---

## 3. Backend-Specific Export per Backend (JIT and ONNX)

Isaac Lab supports policy export across multiple reinforcement learning frameworks (`rsl_rl`, `rl_games`, `skrl`, `sb3`) and physics backends (Isaac Sim PhysX, OV PhysX, and Newton MJWarp) [docs/source/policy_deployment/05_leapp/exporting_policies_with_leapp.rst:27-33]().

### Export Formats

- **TorchScript / JIT (`.pt`)**: Serializes PyTorch modules into static graphs. Recurrent network hidden states are encapsulated as internal buffers, and empirical normalizers are integrated as submodules [docs/source/policy_deployment/05_leapp/exporting_policies_with_leapp.rst:90-95]().
- **ONNX (`.onnx`)**: Standardized inference format supporting cross-platform deployment [docs/source/policy_deployment/05_leapp/exporting_policies_with_leapp.rst:90-95](). Recurrent hidden states (`h_in`, `c_in`, `h_out`, `c_out`) are explicitly exposed as model inputs and outputs, targeting ONNX opset 18 with dynamic batch axes.

### Artifact Structure

Running the export command generates a self-contained directory containing [docs/source/policy_deployment/05_leapp/exporting_policies_with_leapp.rst:84-95]():
- Model weights (`.onnx` or `.pt`).
- LEAPP YAML specification mapping input/output semantics and execution frequency.
- Initial recurrent states (`.safetensors`).
- Optional execution graph visualization (`.png`).

Sources: [docs/source/policy_deployment/05_leapp/exporting_policies_with_leapp.rst:27-95](), [source/isaaclab_rl/test/export/test_leapp_export_flow.py:138-176]()

---

## 4. Policy Deployment Guides

### Gear Assembly Policy Deployment

The gear assembly task trains a manipulation policy for industrial arms (Universal Robots UR10e and Flexiv Rizon 4s) to perform precise insertion tasks [docs/source/policy_deployment/02_gear_assembly/gear_assembly_policy.rst:10-14]().

- **Input Specifications**: Proprioceptive joint states combined with vision-based gear shaft poses derived from perception pipelines (e.g., FoundationPose + RealSense depth) [docs/source/policy_deployment/02_gear_assembly/gear_assembly_policy.rst:68-105]().
- **Output Specifications**: Delta joint positions commanding the arm controller [docs/source/policy_deployment/02_gear_assembly/gear_assembly_policy.rst:21]().
- **Sim-to-Real Consistency**: Employs domain randomization and explicit observation noise models to bridge the sim-to-real gap without requiring real-world training data [docs/source/policy_deployment/02_gear_assembly/gear_assembly_policy.rst:7-47]().

### Reach Policy Deployment

Reach policies focus on end-effector tracking for robotic manipulators [docs/source/policy_deployment/04_reach/reach_policy.rst:3-185]().

- Configured using manager-based environments with zero or calibrated observation noise models.
- Exported via LEAPP annotations for deployment on physical hardware using Isaac ROS or custom runtimes [docs/source/policy_deployment/05_leapp/exporting_policies_with_leapp.rst:11-15]().

### COMPASS/NuRec Navigation

COMPASS (Cross-embodiment Mobility Policy via Residual RL and Skill Synthesis) trains navigation policies that generalize across robot embodiments using real-world reconstructed assets (NuRec and XGRIDS) [docs/source/policy_deployment/03_compass_with_NuRec/compass_navigation_policy_with_NuRec.rst:4-7]().

- **NuRec Assets**: Converts stereo RGB captures into simulation-ready assets with aligned geometry and collision meshes [docs/source/policy_deployment/03_compass_with_NuRec/compass_navigation_policy_with_NuRec.rst:26-30]().
- **Workflow Integration**: Integrates with Isaac Lab training pipelines and exports via ONNX/TensorRT for ROS 2 deployment [docs/source/policy_deployment/03_compass_with_NuRec/compass_navigation_policy_with_NuRec.rst:76-88]().

### SO101 Typing and Teleoperation Deployment

Deployment guides incorporate lightweight arms and keyboard/SO101 typing interfaces within interactive scene configurations, leveraging binary joint actions and imitation learning datasets to execute contact-rich tasks [source/isaaclab/isaaclab/envs/mdp/actions/binary_joint_actions.py:27-42]().

Sources: [docs/source/policy_deployment/02_gear_assembly/gear_assembly_policy.rst:10-47](), [docs/source/policy_deployment/03_compass_with_NuRec/compass_navigation_policy_with_NuRec.rst:4-88](), [docs/source/policy_deployment/05_leapp/exporting_policies_with_leapp.rst:11-15]()

---

# Page: Advanced RL Features

# Advanced Infringement and RL Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/experimental-features/rlinf_vla_posttraining.rst](docs/source/experimental-features/rlinf_vla_posttraining.rst)
- [docs/source/features/multi_gpu.rst](docs/source/features/multi_gpu.rst)
- [docs/source/features/ray.rst](docs/source/features/ray.rst)
- [docs/source/how-to/record_video.rst](docs/source/how-to/record_video.rst)
- [scripts/reinforcement_learning/ray/hyperparameter_tuning/vision_cartpole_cfg.py](scripts/reinforcement_learning/ray/hyperparameter_tuning/vision_cartpole_cfg.py)
- [scripts/reinforcement_learning/ray/submit_job.py](scripts/reinforcement_learning/ray/submit_job.py)
- [scripts/reinforcement_learning/ray/task_runner.py](scripts/reinforcement_learning/ray/task_runner.py)
- [scripts/reinforcement_learning/ray/tuner.py](scripts/reinforcement_learning/ray/tuner.py)
- [scripts/reinforcement_learning/ray/util.py](scripts/reinforcement_learning/ray/util.py)
- [scripts/reinforcement_learning/ray/wrap_resources.py](scripts/reinforcement_learning/ray/wrap_resources.py)
- [source/isaaclab/isaaclab/benchmark/dispatch.py](source/isaaclab/isaaclab/benchmark/dispatch.py)
- [source/isaaclab/isaaclab/benchmark/distributed.py](source/isaaclab/isaaclab/benchmark/distributed.py)
- [source/isaaclab/isaaclab/benchmark/entrypoints/multigpu.py](source/isaaclab/isaaclab/benchmark/entrypoints/multigpu.py)
- [source/isaaclab/isaaclab/benchmark/entrypoints/runtime.py](source/isaaclab/isaaclab/benchmark/entrypoints/runtime.py)
- [source/isaaclab/isaaclab/benchmark/entrypoints/startup.py](source/isaaclab/isaaclab/benchmark/entrypoints/startup.py)
- [source/isaaclab/isaaclab/envs/utils/video_recorder.py](source/isaaclab/isaaclab/envs/utils/video_recorder.py)
- [source/isaaclab/isaaclab/envs/utils/video_recorder_cfg.py](source/isaaclab/isaaclab/envs/utils/video_recorder_cfg.py)
- [source/isaaclab/test/benchmark/test_distributed.py](source/isaaclab/test/benchmark/test_distributed.py)
- [source/isaaclab/test/benchmark/test_multigpu_launcher.py](source/isaaclab/test/benchmark/test_multigpu_launcher.py)
- [source/isaaclab/test/envs/test_video_recorder.py](source/isaaclab/test/envs/test_video_recorder.py)
- [source/isaaclab_contrib/isaaclab_contrib/rl/rlinf/extension.py](source/isaaclab_contrib/isaaclab_contrib/rl/rlinf/extension.py)
- [source/isaaclab_contrib/test/rl/test_rlinf_extension.py](source/isaaclab_contrib/test/rl/test_rlinf_extension.py)
- [source/isaaclab_rl/test/test_apply_video_recording.py](source/isaaclab_rl/test/test_apply_video_recording.py)
- [source/isaaclab_tasks/test/core/test_video_recording.py](source/isaaclab_tasks/test/core/test_video_recording.py)

</details>



## Purpose and Scope

This page covers advanced reinforcement learning (RL) features in Isaac Lab, including multi-GPU and multi-node distributed training, Ray-based distributed hyperparameter tuning, RLinf Vision-Language-Action (VLA) model post-training integration, and strategies for ensuring reproducibility and determinism across simulation and learning backends.

---

## Multi-GPU and Multi-Node Training

Isaac Lab supports scaling RL training across multiple GPUs on a single workstation or across multiple nodes using distributed launchers [docs/source/features/multi_gpu.rst:6-9](). The framework spawns one process per GPU via PyTorch distributed utilities (`torchrun`), assigning each process local simulation environments and synchronizing policy updates [docs/source/features/multi_gpu.rst:7-9]().

### Distributed Training Implementation

- **Process Assignment:** Each spawned process targets a single GPU rank (e.g., `cuda:0`, `cuda:1`) and instantiates its own set of Isaac Lab environments [docs/source/features/multi_gpu.rst:7-9]().
- **Seeding:** To ensure diverse experience collection across ranks, each process adds its local rank index to the base seed during environment initialization [docs/source/features/multi_gpu.rst:53-56]().
- **Gradient Synchronization:** Algorithms in RSL-RL, RL-Games, and `skrl` synchronize gradients across ranks using PyTorch's backend communication primitives (`NCCL`) [docs/source/features/multi_gpu.rst:88-113]().

### Launching Distributed Jobs

The `train_multigpu` CLI command automates the distributed configuration [docs/source/features/multi_gpu.rst:37-39](). Users can specify the exact GPU count or restrict visibility using `CUDA_VISIBLE_DEVICES` [docs/source/features/multi_gpu.rst:67-81]().

```bash
uv run isaaclab train_multigpu --task Isaac-Cartpole --num_gpus 4 --num_envs 4096
```

Multi-node training scales identically by providing standard PyTorch rendezvous parameters (`--nnodes`, `--node_rank`) [docs/source/features/multi_gpu.rst:166-167]().

Sources: [docs/source/features/multi_gpu.rst:1-195]()

---

## Ray-Based Distributed Hyperparameter Tuning

Isaac Lab integrates with **Ray Tune** to execute distributed hyperparameter sweeps and monitor metric progression across cluster nodes.

### Architecture and Execution Flow

- **`scripts/reinforcement_learning/ray/tuner.py`**: Coordinates the Ray Tune experiment, defining the search space and managing trial lifecycles [scripts/reinforcement_learning/ray/tuner.py:79-137]().
- **`IsaacLabTuneTrainable`**: Encapsulates a single trial, invoking training subprocesses and extracting metrics [scripts/reinforcement_learning/ray/tuner.py:79-126]().
- **`scripts/reinforcement_learning/ray/util.py`**: Provides helper functions such as `load_tensorboard_logs` to parse training scalars from TensorBoard event files [scripts/reinforcement_learning/ray/util.py:28-60]().

### Natural Language to Code Entity Mapping: Ray-Based Tuning

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A1["HyperparameterSweep"]
    A2["TrialExecution"]
    A3["ResourceAllocation"]
    A4["MetricTracking"]
  end

  subgraph "CodeEntitySpace"
    B1["tuner.py"]
    B2["IsaacLabTuneTrainable"]
    B3["task_runner.py"]
    B4["util.load_tensorboard_logs"]
  end

  A1 --> B1
  A2 --> B2
  A3 --> B3
  A4 --> B4

  B1 -- "Schedules trials via" --> B2
  B2 -- "Spawns subprocesses and calls" --> B4
```

Sources: [scripts/reinforcement_learning/ray/tuner.py:1-150](), [scripts/reinforcement_learning/ray/util.py:1-169]()

---

## RLinf VLA Post-Training Integration

Isaac Lab integrates with the **RLinf** library to fine-tune pretrained Vision-Language-Action (VLA) models (such as GR00T and OpenVLA) using reinforcement learning algorithms like PPO and Actor-Critic [docs/source/experimental-features/rlinf_vla_posttraining.rst:6-20]().

### Pipeline Stages

1. **Data Collection:** Gather demonstration trajectories from Isaac Lab environments [docs/source/experimental-features/rlinf_vla_posttraining.rst:10-11]().
2. **Base Model Training:** Supervised pre-training of the VLA backbone [docs/source/experimental-features/rlinf_vla_posttraining.rst:12]().
3. **RL Fine-Tuning:** Execute policy optimization via RLinf workers and Fully Sharded Data Parallel (FSDP) updates [docs/source/experimental-features/rlinf_vla_posttraining.rst:13-21]().

### Natural Language to Code Entity Mapping: RLinf Integration

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    NL1["TaskRegistration"]
    NL2["EmbodimentMapping"]
    NL3["ActorUpdate"]
  end

  subgraph "CodeEntitySpace"
    CE1["isaaclab_contrib.rl.rlinf.extension.register"]
    CE2["isaaclab_contrib.rl.rlinf.extension._patch_embodiment_tags"]
    CE3["EmbodiedFSDPActor"]
  end

  NL1 --> CE1
  NL2 --> CE2
  NL3 --> CE3

  CE1 -- "Configures via" --> CE2
```

Sources: [docs/source/experimental-features/rlinf_vla_posttraining.rst:1-170](), [source/isaaclab_contrib/isaaclab_contrib/rl/rlinf/extension.py:1-184]()

---

## Reproducibility and Determinism

Ensuring repeatable training runs in simulation requires strict seed governance and deterministic options across backend modules.

- **Seed Configuration:** Global seeds are propagated to PyTorch, NumPy, and simulation backends during environment initialization.
- **Deterministic Flags:** Passing `--deterministic` activates strict execution flags, including PyTorch deterministic algorithms, cuDNN settings, and backend-specific collision serialization.

Sources: [docs/source/features/multi_gpu.rst:1-195]()

---

# Page: Teleoperation and Imitation Learning

# Teleoperation and Imitation Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/features/isaac_teleop.rst](docs/source/features/isaac_teleop.rst)
- [docs/source/how-to/cloudxr_teleoperation.rst](docs/source/how-to/cloudxr_teleoperation.rst)
- [scripts/environments/teleoperation/teleop_replay_agent.py](scripts/environments/teleoperation/teleop_replay_agent.py)
- [scripts/environments/teleoperation/teleop_se3_agent.py](scripts/environments/teleoperation/teleop_se3_agent.py)
- [scripts/tools/record_demos.py](scripts/tools/record_demos.py)
- [source/isaaclab_teleop/docs/CHANGELOG.rst](source/isaaclab_teleop/docs/CHANGELOG.rst)
- [source/isaaclab_teleop/docs/README.md](source/isaaclab_teleop/docs/README.md)
- [source/isaaclab_teleop/isaaclab_teleop/__init__.pyi](source/isaaclab_teleop/isaaclab_teleop/__init__.pyi)
- [source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_cfg.py](source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_cfg.py)
- [source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_device.py](source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_device.py)
- [source/isaaclab_teleop/isaaclab_teleop/session_lifecycle.py](source/isaaclab_teleop/isaaclab_teleop/session_lifecycle.py)
- [source/isaaclab_teleop/pyproject.toml](source/isaaclab_teleop/pyproject.toml)
- [source/isaaclab_teleop/test/test_cloudxr_lifecycle.py](source/isaaclab_teleop/test/test_cloudxr_lifecycle.py)

</details>



This page provides an overview of the teleoperation and imitation-learning pipeline in Isaac Lab, moving from human demonstration collection and data annotation to synthetic dataset generation and policy training. As a parent page, it introduces core subsystems and links to specialized child pages for deep technical details.

Sources: [source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_device.py:32-156](), [source/isaaclab_mimic/config/extension.toml:1-30]()

---

## Pipeline Overview

The end-to-end data collection, augmentation, and imitation learning workflow in Isaac Lab consists of five primary stages:

### Pipeline Flow Diagram
```mermaid
graph TB
    subgraph "Stage1Teleop"
        TeleDevice["IsaacTeleopDevice"]
        TeleInterface["TeleoperationInput"]
        Robot["RobotSim"]
        RecorderMgr["RecorderManager"]
        RawHDF5["RawDemonstrationsHDF5"]
        
        TeleDevice --> TeleInterface
        TeleInterface --> Robot
        Robot --> RecorderMgr
        RecorderMgr --> RawHDF5
    end
    
    subgraph "Stage2Annotation"
        AnnotateScript["annotate_demos.py"]
        AutoMode["AutoAnnotationSignal"]
        ManualMode["ManualAnnotationKeyboard"]
        AnnotatedHDF5["AnnotatedHDF5Dataset"]
        
        RawHDF5 --> AnnotateScript
        AnnotateScript --> AutoMode
        AnnotateScript --> ManualMode
        AutoMode --> AnnotatedHDF5
        ManualMode --> AnnotatedHDF5
    end
    
    subgraph "Stage3DataGen"
        GenScript["generate_dataset.py"]
        DataGenPool["DataGenInfoPool"]
        DataGen["DataGenerator"]
        SubtaskCfg["SubTaskConfig"]
        WaypointTraj["WaypointTrajectory"]
        SynthHDF5["SyntheticDatasetHDF5"]
        
        AnnotatedHDF5 --> GenScript
        GenScript --> DataGenPool
        DataGenPool --> DataGen
        SubtaskCfg --> DataGen
        DataGen --> WaypointTraj
        WaypointTraj --> SynthHDF5
    end
    
    subgraph "Stage4Training"
        Robomimic["robomimicTrain"]
        Policy["TrainedPolicyModel"]
        
        SynthHDF5 --> Robomimic
        RawHDF5 --> Robomimic
        Robomimic --> Policy
    end
    
    subgraph "Stage5Deployment"
        PlayScript["play.py"]
        Policy --> PlayScript
    end
```
Sources: [source/isaaclab_mimic/config/extension.toml:1-30](), [scripts/imitation_learning/isaaclab_mimic/annotate_demos.py:1-210](), [scripts/imitation_learning/isaaclab_mimic/generate_dataset.py:1-206](), [source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_device.py:32-156]()

---

## Isaac Capture Teleoperation (`isaaclab_teleop`)

The modern teleoperation stack is built on **Isaac Capture** (`isaaccapture`), integrating XR input devices, OpenXR handle acquisition, XR anchor management, and NVIDIA CloudXR streaming. The primary entry point is :class:`~isaaclab_teleop.IsaacTeleopDevice`, which manages the session lifecycle via :class:`~isaaclab_teleop.session_lifecycle.TeleopSessionLifecycle` and handles coordinate frames via :class:`~isaaclab_teleop.xr_anchor_manager.XrAnchorSynchronizer`.

For details, see [Isaac Capture Teleoperation (isaaclab_teleop)](#8.1).

Sources: [source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_device.py:32-156](), [source/isaaclab_teleop/isaaclab_teleop/session_lifecycle.py:1-169](), [source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_cfg.py:1-166]()

---

## Devices and Retargeting

Isaac Lab provides support for diverse input modalities including keyboards, gamepads, SpaceMice, OpenXR hand tracking, Manus gloves, and Haply exoskeletons. The device factory maps configuration objects into active pipelines, while retargeters (such as :class:`Se3AbsRetargeter` and :class:`GripperRetargeter`) translate tracking data into normalized action tensors.

For details, see [Devices and Retargeting](#8.2).

Sources: [scripts/environments/teleoperation/teleop_se3_agent.py:1-25](), [docs/source/features/isaac_teleop.rst:1-166]()

---

## MimicEnv and Data Generation

The `isaaclab_mimic` extension introduces :class:`~isaaclab.envs.ManagerBasedRLMimicEnv` and :class:`~isaaclab.envs.MimicEnvCfg`, enabling task demonstration replay and trajectory synthesis. The :class:`DataGenerator` uses :class:`DataGenInfoPool` and task configurations to stitch and transform subtask segments into large synthetic demonstration datasets.

For details, see [MimicEnv and Data Generation](#8.3).

Sources: [source/isaaclab/isaaclab/envs/manager_based_rl_mimic_env.py:20-160](), [source/isaaclab/isaaclab/envs/mimic_env_cfg.py:80-207](), [scripts/imitation_learning/isaaclab_mimic/generate_dataset.py:120-180]()

---

## Recording, Annotation and Datasets

Demonstration recording is driven by `record_demos.py`, saving simulation states and actions into structured HDF5 datasets. Recorded files are processed via `annotate_demos.py` using automatic environment signal detectors or manual keyboard marking to define subtask boundaries. Replay workflows are supported through `replay_demos.py`.

For details, see [Recording, Annotation and Datasets](#8.4).

Sources: [scripts/tools/record_demos.py:1-25](), [scripts/imitation_learning/isaaclab_mimic/annotate_demos.py:1-210](), [scripts/tools/replay_demos.py:1-25]()

---

## Imitation Learning with Robomimic

Isaac Lab integrates the `robomimic` framework for behavior cloning and visuomotor policy training. Training scripts like `train.py` load raw or synthetic HDF5 datasets to optimize neural network policies, which are subsequently evaluated and deployed via `play.py`.

For details, see [Imitation Learning with Robomimic](#8.5).

Sources: [scripts/imitation_learning/robomimic/train.py:1-140](), [scripts/imitation_learning/robomimic/play.py:1-185]()

---

## SkillGen, Locomanipulation SDG and Cosmos

Advanced dataset generation pipelines include SkillGen (leveraging cuRobo motion planning for smooth waypoint synthesis), the locomanipulation Skill Domain Generator (SDG) pipeline for occupancy maps and scene utilities, and Cosmos visual augmentation for robust visuomotor policy learning.

For details, see [SkillGen, Locomanipulation SDG and Cosmos](#8.6).

Sources: [scripts/imitation_learning/isaaclab_mimic/generate_dataset.py:40-55](), [source/isaaclab_mimic/docs/CHANGELOG.rst:20-80]()

---

## Architecture to Code Mapping

### Teleop and Imitation Learning Code Architecture
```mermaid
graph TD
    subgraph "IsaacCaptureTeleop"
        A1["IsaacTeleopDevice\n(isaaclab_teleop.IsaacTeleopDevice)"]
        A2["TeleopSessionLifecycle\n(isaaclab_teleop.session_lifecycle)"]
        A3["XrAnchorManager\n(isaaclab_teleop.XrAnchorManager)"]
        A4["CloudXRProfiles\n(isaaclab_teleop.isaac_teleop_cfg)"]
    end
    
    subgraph "DevicesAndRetargeting"
        B1["DeviceFactory\n(isaaclab.devices)"]
        B2["LegacyDevices\n(keyboard, gamepad, SpaceMouse)"]
        B3["OpenXRPlugins\n(isaaclab.devices.openxr)"]
        B4["RetargeterGraphs\n(isaacteleop.retargeters)"]
    end
    
    subgraph "MimicEnvAndDataGen"
        C1["ManagerBasedRLMimicEnv\n(isaaclab.envs.ManagerBasedRLMimicEnv)"]
        C2["DataGenerator\n(scripts.imitation_learning.isaaclab_mimic.generate_dataset)"]
        C3["MimicEnvCfg\n(isaaclab.envs.MimicEnvCfg)"]
    end
    
    subgraph "RecordingAndDatasets"
        D1["RecordDemosScript\n(scripts.tools.record_demos)"]
        D2["AnnotateDemosScript\n(scripts.imitation_learning.isaaclab_mimic.annotate_demos)"]
        D3["HDF5DatasetHandlers\n(h5py)"]
    end
    
    subgraph "RobomimicTraining"
        E1["TrainScript\n(scripts.imitation_learning.robomimic.train)"]
        E2["PlayScript\n(scripts.imitation_learning.robomimic.play)"]
    end
    
    A1 --> A2
    A1 --> A3
    A1 --> A4
    B1 --> B2
    B1 --> B3
    B3 --> B4
    C1 --> C2
    C2 --> C3
    D1 --> D3
    D2 --> D3
    E1 --> E2
```
Sources: [source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_device.py:32-156](), [source/isaaclab_teleop/isaaclab_teleop/session_lifecycle.py:1-169](), [source/isaaclab/isaaclab/envs/manager_based_rl_mimic_env.py:20-160]()

---

## Summary and Links to Child Pages

- For device setup, XR anchors, CloudXR streaming, and session management, see [Isaac Capture Teleoperation (isaaclab_teleop)](#8.1).
- For supported input devices, the device factory, and retargeting graphs, see [Devices and Retargeting](#8.2).
- For environment integration, the Mimic environment interface, data generators, and subtask trajectory synthesis, see [MimicEnv and Data Generation](#8.3).
- For demonstration recording workflows, annotation operations, and HDF5 dataset handling, see [Recording, Annotation and Datasets](#8.4).
- For training imitation learning policies using robomimic, evaluation scripts, and visuomotor pipelines, see [Imitation Learning with Robomimic](#8.5).
- For SkillGen motion planning, locomanipulation SDG pipelines, and Cosmos visual augmentation, see [SkillGen, Locomanipulation SDG and Cosmos](#8.6).

Sources: [source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_device.py:32-156](), [source/isaaclab_mimic/config/extension.toml:1-30]()

---

# Page: Isaac Capture Teleoperation (isaaclab_teleop)

# Isaac Capture Teleoperation (isaaclab_teleop)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/features/isaac_teleop.rst](docs/source/features/isaac_teleop.rst)
- [docs/source/how-to/cloudxr_teleoperation.rst](docs/source/how-to/cloudxr_teleoperation.rst)
- [scripts/environments/teleoperation/teleop_replay_agent.py](scripts/environments/teleoperation/teleop_replay_agent.py)
- [scripts/environments/teleoperation/teleop_se3_agent.py](scripts/environments/teleoperation/teleop_se3_agent.py)
- [scripts/tools/record_demos.py](scripts/tools/record_demos.py)
- [source/isaaclab_teleop/docs/CHANGELOG.rst](source/isaaclab_teleop/docs/CHANGELOG.rst)
- [source/isaaclab_teleop/docs/README.md](source/isaaclab_teleop/docs/README.md)
- [source/isaaclab_teleop/isaaclab_teleop/__init__.pyi](source/isaaclab_teleop/isaaclab_teleop/__init__.pyi)
- [source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_cfg.py](source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_cfg.py)
- [source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_device.py](source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_device.py)
- [source/isaaclab_teleop/isaaclab_teleop/session_lifecycle.py](source/isaaclab_teleop/isaaclab_teleop/session_lifecycle.py)
- [source/isaaclab_teleop/pyproject.toml](source/isaaclab_teleop/pyproject.toml)
- [source/isaaclab_teleop/test/test_cloudxr_lifecycle.py](source/isaaclab_teleop/test/test_cloudxr_lifecycle.py)

</details>



## Purpose and Scope

This page documents the **Isaac Capture Teleoperation** integration within Isaac Lab under the `isaaclab_teleop` extension. Isaac Capture provides a unified teleoperation framework featuring OpenXR-based XR device support, flexible retargeting pipelines, CloudXR streaming for immersive operation, and seamless environment interfacing.

The `isaaclab_teleop` package exposes the `IsaacTeleopDevice` class that manages session lifecycles, teleoperation input, XR anchor synchronization, retargeting execution, camera feeds into the headset UI, and haptic feedback. It allows environment tasks to receive teleoperation actions as flattened PyTorch tensors matching their expected input spaces.

Sources: `source/isaaclab_teleop/docs/README.md:1-25](), `docs/source/features/isaac_teleop.rst:1-20`()

---

## Core Classes and Components

### IsaacTeleopDevice and Collaborators

The principal integration point is the `IsaacTeleopDevice` class [source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_device.py:37-112](), which composes three focused collaborators:

- `XrAnchorManager`: synchronizes an XR anchor prim in the USD world and computes transforms from XR device coordinates to simulation coordinates.
- `TeleopSessionLifecycle` [source/isaaclab_teleop/isaaclab_teleop/session_lifecycle.py:10-169](): builds and manages an Isaac Capture `TeleopSession`, handling OpenXR session creation/acquisition, deferred lifecycle, and generation of action tensors.
- `CommandHandler`: registers callbacks for teleoperation control commands (START, STOP, RESET).

The device provides an interface via `advance()` to step the teleop session and `add_callback()` to register execution hooks.

```mermaid
graph TB
    subgraph "Natural Language Concept"
        A["Teleoperation Device"]
        B["Anchor Manager"]
        C["Session Lifecycle"]
        D["Command Handler"]
    end
    subgraph "Code Entity Space"
        ITD["IsaacTeleopDevice"]
        XAM["XrAnchorManager"]
        TSL["TeleopSessionLifecycle"]
        CH["CommandHandler"]
    end
    A --> ITD
    B --> XAM
    C --> TSL
    D --> CH
```

Sources: `source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_device.py:37-112](), `source/isaaclab_teleop/isaaclab_teleop/session_lifecycle.py:10-169`()

---

## CloudXR Streaming Profiles

The teleoperation system supports immersive XR streaming by integrating with NVIDIA CloudXR. CloudXR streams rendered stereo images from Isaac Lab to XR devices like Apple Vision Pro, Meta Quest 3, or Pico 4 Ultra.

CloudXR environment profiles are `.env` files that configure the CloudXR runtime for various platforms. Isaac Lab provides built-in profile constants defined in `isaaclab_teleop` [source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_cfg.py:20-35]():

- `CLOUDXR_JS_ENV`: CloudXR JS-based WebRTC client (Quest/Pico).
- `CLOUDXR_AVP_ENV`: Native Apple Vision Pro client (`auto-native`).
- `CLOUDXR_STANDALONE_ENV`: Headless CloudXR runtime without an XR client.

The function `cloudxr_eula_accepted()` [source/isaaclab_teleop/isaaclab_teleop/session_lifecycle.py:44-62]() checks the `ISAACLAB_CXR_ACCEPT_EULA` environment variable to automate license acceptance in headless or containerized deployments.

Sources: `docs/source/how-to/cloudxr_teleoperation.rst:5-60](), `source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_cfg.py:20-35](), `source/isaaclab_teleop/isaaclab_teleop/session_lifecycle.py:44-62`()

---

## Teleop Message Processing

Control commands like START, STOP, and RESET are transmitted through an IPC control message channel mapped to `TELEOP_CONTROL_CHANNEL_UUID` [source/isaaclab_teleop/isaaclab_teleop/control_events.py](). The `TeleopMessageProcessor` processes and decodes messages sent between Isaac Lab and connected XR clients. It interfaces directly with `TeleopSessionLifecycle` to update session states.

Sources: `docs/source/features/isaac_teleop.rst:153-172](), `source/isaaclab_teleop/isaaclab_teleop/control_events.py`()

---

## Camera Feed Integration

Isaac Capture teleoperation supports displaying robot camera feeds inside the XR headset UI.

- `XrCameraFeedCfg` and `XrCameraFeedLayoutCfg` [source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_cfg.py:43-154]() declaratively specify camera parameters, multi-feed packing, and spatial layout modes (`manual`, `horizontal`, `vertical`, `grid`).
- `XrCameraFeedSession` [source/isaaclab_teleop/isaaclab_teleop/camera_feed.py]() manages runtime binding of scene cameras to XR render products and pipelines.

Sources: `source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_cfg.py:43-154](), `source/isaaclab_teleop/isaaclab_teleop/camera_feed.py`()

---

## Haptic Feedback Support

The system optionally supports haptic feedback targeting XR controllers or gloves via `HapticFeedbackCfg`, `HapticFeedbackDriver`, and `HapticFeedbackReceiver` [source/isaaclab_teleop/isaaclab_teleop/haptic_feedback.py](). Haptic rendering occurs concurrently with teleoperation polling to convey interaction forces.

Sources: `source/isaaclab_teleop/isaaclab_teleop/haptic_feedback.py`()

---

## Data Flow and Execution Architecture

```mermaid
graph LR
    subgraph "Execution Flow"
        XR["XR_Device"] -->|Tracking Data| TSL["TeleopSessionLifecycle"]
        TSL -->|Transforms| XAM["XrAnchorManager"]
        TSL -->|Actions| ITD["IsaacTeleopDevice"]
        ITD -->|Commands| CH["CommandHandler"]
        ITD -->|Feeds| XCF["XrCameraFeedSession"]
        ITD -->|Haptics| HF["HapticFeedbackDriver"]
    end
```

Sources: `source/isaaclab_teleop/isaaclab_teleop/isaac_teleop_device.py:37-156](), `source/isaaclab_teleop/docs/README.md:25-35`()

---

# Page: Devices and Retargeting

# Devices and Retargeting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/lab_teleop/isaaclab_teleop.rst](docs/source/api/lab_teleop/isaaclab_teleop.rst)
- [scripts/imitation_learning/robomimic/play.py](scripts/imitation_learning/robomimic/play.py)
- [scripts/imitation_learning/robomimic/robust_eval.py](scripts/imitation_learning/robomimic/robust_eval.py)
- [scripts/imitation_learning/robomimic/train.py](scripts/imitation_learning/robomimic/train.py)
- [scripts/tools/replay_demos.py](scripts/tools/replay_demos.py)
- [source/isaaclab/isaaclab/devices/device_base.py](source/isaaclab/isaaclab/devices/device_base.py)
- [source/isaaclab/isaaclab/devices/openxr/manus_vive.py](source/isaaclab/isaaclab/devices/openxr/manus_vive.py)
- [source/isaaclab/isaaclab/devices/openxr/openxr_device.py](source/isaaclab/isaaclab/devices/openxr/openxr_device.py)
- [source/isaaclab/isaaclab/devices/openxr/retargeters/__init__.py](source/isaaclab/isaaclab/devices/openxr/retargeters/__init__.py)
- [source/isaaclab/isaaclab/devices/openxr/retargeters/humanoid/fourier/gr1t2_retargeter.py](source/isaaclab/isaaclab/devices/openxr/retargeters/humanoid/fourier/gr1t2_retargeter.py)
- [source/isaaclab/isaaclab/devices/openxr/retargeters/manipulator/__init__.py](source/isaaclab/isaaclab/devices/openxr/retargeters/manipulator/__init__.py)
- [source/isaaclab/isaaclab/devices/openxr/retargeters/manipulator/gripper_retargeter.py](source/isaaclab/isaaclab/devices/openxr/retargeters/manipulator/gripper_retargeter.py)
- [source/isaaclab/isaaclab/devices/openxr/retargeters/manipulator/se3_abs_retargeter.py](source/isaaclab/isaaclab/devices/openxr/retargeters/manipulator/se3_abs_retargeter.py)
- [source/isaaclab/isaaclab/devices/openxr/retargeters/manipulator/se3_rel_retargeter.py](source/isaaclab/isaaclab/devices/openxr/retargeters/manipulator/se3_rel_retargeter.py)
- [source/isaaclab/isaaclab/devices/retargeter_base.py](source/isaaclab/isaaclab/devices/retargeter_base.py)
- [source/isaaclab/isaaclab/envs/utils/_manual_success.py](source/isaaclab/isaaclab/envs/utils/_manual_success.py)
- [source/isaaclab/test/cli/test_teleop_entrypoints.py](source/isaaclab/test/cli/test_teleop_entrypoints.py)
- [source/isaaclab/test/envs/test_manual_success.py](source/isaaclab/test/envs/test_manual_success.py)
- [source/isaaclab_teleop/test/test_device_selection.py](source/isaaclab_teleop/test/test_device_selection.py)
- [source/isaaclab_teleop/test/test_record_demos_commands.py](source/isaaclab_teleop/test/test_record_demos_commands.py)

</details>



This section documents the **devices** module in Isaac Lab, illustrating the integration and implementation of various teleoperation input devices and their associated retargeting pipelines. The devices covered include keyboard, gamepad, SpaceMouse, Haply haptic device, OpenXR hand tracking, Manus/Vive VR devices, and the device factory module that orchestrates construction and interfacing. Additionally, the retargeter graph implementations, primarily found in the OpenXR and `isaaclab_teleop` submodules, are described to explain how raw device data is mapped into robot commands.

---

## 1. Overview

The devices module provides a unified software interface for teleoperation input hardware used to control robotic agents or simulation systems. Devices produce raw input data streams, which are optionally transformed ("retargeted") into control signals tailored to the robot or environment. The module is carefully designed to accommodate multiple hardware types, input modalities, and retargeting strategies in a modular fashion.

Key components of the system are:

- **`DeviceBase`**: Abstract base class for all devices defining essential APIs [source/isaaclab/isaaclab/devices/device_base.py:43-55]().
- **Device Implementations**: Concrete device classes for keyboards, gamepads, SpaceMouse, Haply force-feedback devices, and VR hand tracking.
- **Retargeters**: Transform raw device data into robot task-space commands via subclasses of `RetargeterBase` [source/isaaclab/isaaclab/devices/retargeter_base.py]() (see also `isaaclab_teleop`).
- **Device Factory**: Facilitates dynamic construction and configuration of devices.
- **OpenXR and Manus/Vive support**: Specialized VR input devices and retargeting graphs.
  
The data flow from hardware input events to actionable robot commands is mediated by a coherent retargeting framework, allowing flexible chaining or parallel application of multiple retargeters.

Sources: `source/isaaclab/isaaclab/devices/device_base.py:22-164](), `docs/source/api/lab_teleop/isaaclab_teleop.rst:1-124`()

---

## 2. Device Base Class (`DeviceBase`) and Configurations

At the core is `DeviceBase`, an abstract class defined in `source/isaaclab/isaaclab/devices/device_base.py` [source/isaaclab/isaaclab/devices/device_base.py:43-163](). It prescribes the primary interface for teleoperation devices alongside configuration dataclasses `DeviceCfg` and `DevicesCfg` [source/isaaclab/isaaclab/devices/device_base.py:22-41]():

- **Initialization:** Accepts a list of `RetargeterBase` instances which convert raw device data into commands [source/isaaclab/isaaclab/devices/device_base.py:57-70]().
- **Core Methods:**
  - `reset()`: Reset internal state [source/isaaclab/isaaclab/devices/device_base.py:79-82]().
  - `add_callback(key, func)`: Register extra callbacks for button/key events [source/isaaclab/isaaclab/devices/device_base.py:84-93]().
  - `_get_raw_data()`: Internal method to fetch raw device data (device specific) [source/isaaclab/isaaclab/devices/device_base.py:95-109]().
  - `advance()`: Main step function; fetches raw data and applies retargeting if configured [source/isaaclab/isaaclab/devices/device_base.py:111-135]().
  
When no retargeters are specified, `advance()` returns the device-native raw data. Otherwise, it concatenates the outputs of all configured retargeters [source/isaaclab/isaaclab/devices/device_base.py:128-135]().

### Shared Data Layout Enums

`DeviceBase` defines embedded enums for standard tracking targets and controller input indexing used across common devices [source/isaaclab/isaaclab/devices/device_base.py:139-163]():

```mermaid
classDiagram
    class "DeviceBase" as CodeDeviceBase {
        <<abstract>>
        +reset()
        +add_callback(key, func)
        +_get_raw_data()
        +advance() : torch.Tensor
    }
    class "TrackingTarget" as CodeTrackingTarget {
        <<enumeration>>
        HAND_LEFT = 0
        HAND_RIGHT = 1
        HEAD = 2
        CONTROLLER_LEFT = 3
        CONTROLLER_RIGHT = 4
    }
    class "MotionControllerDataRowIndex" as CodeMotionControllerDataRowIndex {
        <<enumeration>>
        POSE = 0
        INPUTS = 1
    }
    class "MotionControllerInputIndex" as CodeMotionControllerInputIndex {
        <<enumeration>>
        THUMBSTICK_X = 0
        THUMBSTICK_Y = 1
        TRIGGER = 2
        SQUEEZE = 3
        BUTTON_0 = 4
        BUTTON_1 = 5
        PADDING = 6
    }

    CodeDeviceBase --> CodeTrackingTarget
    CodeDeviceBase --> CodeMotionControllerDataRowIndex
    CodeDeviceBase --> CodeMotionControllerInputIndex
```

Sources: `source/isaaclab/isaaclab/devices/device_base.py:22-164`()

---

## 3. Keyboard Devices

There are SE(2) and SE(3) keyboard interface devices implemented (e.g., `Se2Keyboard`, `Se3Keyboard`), providing velocity commands or delta poses via keyboard input (with corresponding configurations like `Se2KeyboardCfg` and `Se3KeyboardCfg`).

- **SE(2) Keyboard (`Se2Keyboard`)** outputs 3D vectors for base linear and angular velocities (`v_x`, `v_y`, `omega_z`).
- **SE(3) Keyboard (`Se3Keyboard`)** outputs 7D commands including position and orientation deltas plus optional gripper commands.

These devices use Omni’s keyboard interface for input events, binding specific keys to command axes. Implementation details and sensitivity parameters are configurable, supporting the addition of custom callbacks for keys.

Sources: `source/isaaclab_teleop/test/test_device_selection.py:21-31](), `docs/source/api/lab_teleop/isaaclab_teleop.rst:73-79`()

---

## 4. Gamepad Devices

Isaac Lab supports SE(2) and SE(3) gamepad controllers via the Omniverse gamepad interface:

- **`Se2Gamepad`** sends base linear (`x`, `y`) and angular (`yaw`) velocities.
- **`Se3Gamepad`** sends 6D delta poses plus gripper commands.

Both classes use callback subscriptions to listen for gamepad events:
- Events are mapped from sticks and buttons to command axes using defined bindings.
- Support dead zones and sensitivity scaling.
- Additional callbacks can be added.
- Output is a PyTorch tensor on a specified simulation device.

The `Se3Gamepad` class converts Euler angles (roll, pitch, yaw) from d-pad and stick inputs into rotation vectors before assembling the output command.

**Example of key/button binding table for `Se3Gamepad`:**

| Command                    | Positive Stick/Button | Negative Stick/Button |
|----------------------------|-----------------------|-----------------------|
| Toggle gripper (open/close)| X Button              | X Button              |
| Move X axis                | Left Stick Up         | Left Stick Down       |
| Move Y axis                | Left Stick Left       | Left Stick Right      |
| Move Z axis                | Right Stick Up        | Right Stick Down      |
| Rotate X axis              | D-Pad Left            | D-Pad Right           |
| Rotate Y axis              | D-Pad Down            | D-Pad Up              |
| Rotate Z axis              | Right Stick Left      | Right Stick Right     |

Sources: `source/isaaclab_teleop/test/test_device_selection.py:21-31](), `docs/source/api/lab_teleop/isaaclab_teleop.rst:80-86`()

---

## 5. SpaceMouse Devices

The SpaceMouse handlers include `Se2SpaceMouse` (for planar SE(2) commands) and `Se3SpaceMouse` (full SE(3) commands with gripper). They use the HID-API for USB and Bluetooth HID devices.

- **HID-API**: Provides multi-platform access to USB human interface devices.
- They search and open supported SpaceMouse devices with retry logic.
- Commands are read asynchronously in a dedicated thread polling device reports.
- `Se3SpaceMouse` emits 7D commands: 3 position deltas, 3 orientation deltas (converted to rotation vector), and 1 gripper binary command.
- `Se2SpaceMouse` produces 3D commands for base linear and angular velocities.
- Supports custom callback bindings for buttons, deadzones, and sensitivity scaling.
- Uses NumPy for buffer conversion and PyTorch tensors for outputs.

**SpaceMouse Supported Devices Examples:**
- SpaceMouse Compact
- SpaceMouse Wireless
- SpaceNavigator
- SpaceNavigator for Notebooks
- 3Dconnexion Universal Receiver

Sources: `source/isaaclab_teleop/test/test_device_selection.py:21-31](), `docs/source/api/lab_teleop/isaaclab_teleop.rst:87-93`()

---

## 6. Haply Haptic Device

Haply devices provide force feedback interfaces for teleoperation. The `HaplyDevice` class is integrated similarly to other devices, enabling the reading of positions and sending force feedback commands through dedicated driver layers conforming to `DeviceBase`.

Sources: `source/isaaclab/isaaclab/devices/device_base.py:43-55`()

---

## 7. OpenXR Hand Tracking and VR Devices

The OpenXR device support is housed in legacy/deprecated submodules under `isaaclab.devices.openxr` which forward to `isaaclab_teleop` implementations with appropriate deprecation warnings [source/isaaclab/isaaclab/devices/openxr/openxr_device.py:1-8]().

Key points:
- OpenXR devices capture hand and controller tracking with input features.
- Provides several retargeters for mapping input to robot commands:
  - `Se3AbsRetargeter` [source/isaaclab/isaaclab/devices/openxr/retargeters/manipulator/se3_abs_retargeter.py:1-8]()
  - `Se3RelRetargeter`
  - `GripperRetargeter`
  - `GR1T2Retargeter` (humanoid Fourier retargeter)
- Manus and Vive VR gloves/devices are implemented via the `ManusVive` class [source/isaaclab/isaaclab/devices/openxr/manus_vive.py]().

Sources: `source/isaaclab/isaaclab/devices/openxr/openxr_device.py:1-9](), `source/isaaclab/isaaclab/devices/openxr/retargeters/__init__.py:1-11](), `source/isaaclab/isaaclab/devices/openxr/retargeters/manipulator/se3_abs_retargeter.py:1-9`()

---

## 8. Device Factory

The device factory module (e.g. `create_isaac_teleop_device` / `select_teleop_cfg` in `isaaclab_teleop`) is responsible for:
- Parsing configuration specifying which devices and retargeters to instantiate.
- Dynamically importing and constructing device classes.
- Composing retargeters for each device.
- Providing a unified interface to create a set of devices accessible to teleoperation applications.

Sources: `docs/source/api/lab_teleop/isaaclab_teleop.rst:30-31](), `source/isaaclab_teleop/test/test_device_selection.py:18-20`()

---

## 9. Retargeters and Retargeting Graphs

Retargeters are components that convert raw device data into robot-centric action commands. They are subclasses of `RetargeterBase` [source/isaaclab/isaaclab/devices/retargeter_base.py]() and support transforming data such as poses, velocities, and button states.

Retargeters may operate on:
- Manipulator arms (e.g., absolute or relative SE(3) position retargeting).
- Hand/finger controls (e.g., gripper open/close).
- Mapping human hand or controller poses to robot joint angles or end-effector targets.

Retargeters form graph-like structures to chain or combine transformations. They frequently appear in the OpenXR device integration as submodules under `openxr.retargeters.*`.

Sources: `source/isaaclab/isaaclab/devices/device_base.py:19-20](), `source/isaaclab/isaaclab/devices/retargeter_base.py`()

---

## 10. Data and Command Flow Diagram

```mermaid
flowchart TD
    A["Hardware Input Devices"] -->|Raw Input| B["DeviceBase Subclasses"]
    B -->|Raw Data (numpy/torch tensors)| C["Retargeters RetargeterBase"]
    C -->|Command Tensors| D["Robot/Simulation Command Interface"]

    subgraph Devices
        KB["Se2Keyboard Se3Keyboard"]
        GP["Se2Gamepad Se3Gamepad"]
        SM["Se2SpaceMouse Se3SpaceMouse"]
        Hap["HaplyDevice"]
        OpenXR["OpenXRDevice ManusVive"]
    end

    A --> KB & GP & SM & Hap & OpenXR
    B -->|advance()| C
```

Sources: `source/isaaclab/isaaclab/devices/device_base.py:43-164](), `source/isaaclab/isaaclab/devices/retargeter_base.py`()

---

## 11. Summary Table of Device Classes and Configurations

| Device Category | Class Name | Configuration Class | Output Command Size | Input Interface | Key Files |
|-----------------|------------|---------------------|---------------------|-----------------|-----------|
| Keyboard SE(2) | `Se2Keyboard` | `Se2KeyboardCfg` | 3 | Omni keyboard | `keyboard/se2_keyboard.py` |
| Keyboard SE(3) | `Se3Keyboard` | `Se3KeyboardCfg` | 7 | Omni keyboard | `keyboard/se3_keyboard.py` |
| Gamepad SE(2) | `Se2Gamepad` | `Se2GamepadCfg` | 3 | Omniverse gamepad | `gamepad/se2_gamepad.py` |
| Gamepad SE(3) | `Se3Gamepad` | `Se3GamepadCfg` | 7 | Omniverse gamepad | `gamepad/se3_gamepad.py` |
| SpaceMouse SE(2)| `Se2SpaceMouse` | `Se2SpaceMouseCfg` | 3 | HID API USB | `spacemouse/se2_spacemouse.py` |
| SpaceMouse SE(3)| `Se3SpaceMouse` | `Se3SpaceMouseCfg` | 7 | HID API USB | `spacemouse/se3_spacemouse.py` |
| Haply Device | `HaplyDevice` | `HaplyDeviceCfg` | Varies | WebSocket / custom | `haply/se3_haply.py` |
| OpenXR Device | `OpenXRDevice` | `XrCfg` | Varies | OpenXR runtime | `openxr/openxr_device.py` |
| Manus/Vive VR | `ManusVive` | Internal | Varies | Manus/Vive SDK | `openxr/manus_vive.py` |

Sources: `source/isaaclab/isaaclab/devices/device_base.py:22-164](), `docs/source/api/lab_teleop/isaaclab_teleop.rst:1-124`()

---

## 12. Mapping Natural Language Devices to Code Entities

```mermaid
graph TD
    NLKeyboard["Keyboard Devices"]
    NLGamepad["Gamepad Devices"]
    NLSpacemouse["SpaceMouse Devices"]
    NLHaply["Haply Device"]
    NLOpenXR["OpenXR & Manus/Vive Devices"]

    CodeDeviceBase["DeviceBase"]
    CodeSe2Keyboard["Se2Keyboard"]
    CodeSe3Keyboard["Se3Keyboard"]
    CodeSe2Gamepad["Se2Gamepad"]
    CodeSe3Gamepad["Se3Gamepad"]
    CodeSe2SpaceMouse["Se2SpaceMouse"]
    CodeSe3SpaceMouse["Se3SpaceMouse"]
    CodeHaplyDevice["HaplyDevice"]
    CodeOpenXRDevice["OpenXRDevice"]
    CodeManusVive["ManusVive"]

    NLKeyboard --> CodeSe2Keyboard
    NLKeyboard --> CodeSe3Keyboard
    NLGamepad --> CodeSe2Gamepad
    NLGamepad --> CodeSe3Gamepad
    NLSpacemouse --> CodeSe2SpaceMouse
    NLSpacemouse --> CodeSe3SpaceMouse
    NLHaply --> CodeHaplyDevice
    NLOpenXR --> CodeOpenXRDevice
    NLOpenXR --> CodeManusVive
    CodeDeviceBase --> CodeSe2Keyboard
    CodeDeviceBase --> CodeSe3Keyboard
    CodeDeviceBase --> CodeSe2Gamepad
    CodeDeviceBase --> CodeSe3Gamepad
    CodeDeviceBase --> CodeSe2SpaceMouse
    CodeDeviceBase --> CodeSe3SpaceMouse
    CodeDeviceBase --> CodeHaplyDevice
    CodeDeviceBase --> CodeOpenXRDevice
    CodeDeviceBase --> CodeManusVive
```

Sources: `source/isaaclab/isaaclab/devices/device_base.py:43-164](), `source/isaaclab/isaaclab/devices/openxr/openxr_device.py:1-9`()

---

## 13. Retargeting Execution Flow

```mermaid
sequenceDiagram
    participant Device as "DeviceBase"
    participant Retargeter as "RetargeterBase"
    participant Robot as "RobotCommandInterface"

    Device->>Device: _get_raw_data()
    Device->>Retargeter: retarget(raw_data)
    Retargeter-->>Device: transformed command tensor
    Device->>Device: concat all retargeter outputs
    Device->>Robot: advance() output command tensor
```

Sources: `source/isaaclab/isaaclab/devices/device_base.py:111-135](), `source/isaaclab/isaaclab/devices/retargeter_base.py`()

---

# Page: MimicEnv and Data Generation

# MimicEnv and Data Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/lab_mimic/isaaclab_mimic.datagen.rst](docs/source/api/lab_mimic/isaaclab_mimic.datagen.rst)
- [scripts/imitation_learning/isaaclab_mimic/annotate_demos.py](scripts/imitation_learning/isaaclab_mimic/annotate_demos.py)
- [scripts/imitation_learning/isaaclab_mimic/consolidated_demo.py](scripts/imitation_learning/isaaclab_mimic/consolidated_demo.py)
- [scripts/imitation_learning/isaaclab_mimic/generate_dataset.py](scripts/imitation_learning/isaaclab_mimic/generate_dataset.py)
- [source/isaaclab/isaaclab/envs/manager_based_rl_mimic_env.py](source/isaaclab/isaaclab/envs/manager_based_rl_mimic_env.py)
- [source/isaaclab/isaaclab/envs/mimic_env_cfg.py](source/isaaclab/isaaclab/envs/mimic_env_cfg.py)
- [source/isaaclab_mimic/docs/CHANGELOG.rst](source/isaaclab_mimic/docs/CHANGELOG.rst)
- [source/isaaclab_mimic/isaaclab_mimic/datagen/data_generator.py](source/isaaclab_mimic/isaaclab_mimic/datagen/data_generator.py)
- [source/isaaclab_mimic/isaaclab_mimic/datagen/datagen_info.py](source/isaaclab_mimic/isaaclab_mimic/datagen/datagen_info.py)
- [source/isaaclab_mimic/isaaclab_mimic/datagen/datagen_info_pool.py](source/isaaclab_mimic/isaaclab_mimic/datagen/datagen_info_pool.py)
- [source/isaaclab_mimic/isaaclab_mimic/datagen/generation.py](source/isaaclab_mimic/isaaclab_mimic/datagen/generation.py)
- [source/isaaclab_mimic/isaaclab_mimic/datagen/utils.py](source/isaaclab_mimic/isaaclab_mimic/datagen/utils.py)
- [source/isaaclab_mimic/isaaclab_mimic/datagen/waypoint.py](source/isaaclab_mimic/isaaclab_mimic/datagen/waypoint.py)
- [source/isaaclab_mimic/isaaclab_mimic/envs/franka_stack_ik_rel_mimic_env.py](source/isaaclab_mimic/isaaclab_mimic/envs/franka_stack_ik_rel_mimic_env.py)
- [source/isaaclab_mimic/isaaclab_mimic/envs/franka_stack_ik_rel_mimic_env_cfg.py](source/isaaclab_mimic/isaaclab_mimic/envs/franka_stack_ik_rel_mimic_env_cfg.py)
- [source/isaaclab_mimic/isaaclab_mimic/envs/franka_stack_ik_rel_visuomotor_mimic_env_cfg.py](source/isaaclab_mimic/isaaclab_mimic/envs/franka_stack_ik_rel_visuomotor_mimic_env_cfg.py)
- [source/isaaclab_mimic/pyproject.toml](source/isaaclab_mimic/pyproject.toml)

</details>



## Purpose and Scope

This page details the MimicEnv data generation framework within Isaac Lab, designed for imitation learning workflows. It describes the key components, interfaces, configurations, and implementation details of the Mimic data generation system, which extends Isaac Lab's RL environment interfaces to enable synthetic augmentation of demonstration datasets. The system harnesses object-centric subtask segmentation, per-subtask trajectory synthesis, and asynchronous environment stepping for scalable, parallel trajectory generation, adhering to a strict contract via the `ManagerBasedRLMimicEnv` interface.

Sources: `source/isaaclab/isaaclab/envs/manager_based_rl_mimic_env.py:21-42` [source/isaaclab/isaaclab/envs/manager_based_rl_mimic_env.py:21-42](), `source/isaaclab_mimic/isaaclab_mimic/datagen/data_generator.py:147-157` [source/isaaclab_mimic/isaaclab_mimic/datagen/data_generator.py:147-157]()

---

## ManagerBasedRLMimicEnv Interface

`ManagerBasedRLMimicEnv` extends the `ManagerBasedRLEnv` interface, specifying the necessary API and optional hooks that Mimic-enabled tasks must implement [source/isaaclab/isaaclab/envs/manager_based_rl_mimic_env.py:21-42](). It formalizes pose query, action conversion, object pose retrieval, and subtask signal provision essential for Mimic's transformation and generation pipeline.

### Key Methods

- **`get_robot_eef_pose(eef_name: str, env_ids: Sequence[int] | None = None) -> torch.Tensor`**  
  Returns the current pose(s) of a robot end-effector(s) in the controller frame, as a tensor of shape `(len(env_ids), 4, 4)` [source/isaaclab/isaaclab/envs/manager_based_rl_mimic_env.py:44-54](). This is fundamental for referencing and transforming target poses during generation.

- **`target_eef_pose_to_action(target_eef_pose_dict, gripper_action_dict, action_noise_dict=None, env_id=0) -> torch.Tensor`**  
  Converts target poses and gripper commands into an executable action tensor, optionally injecting noise for robustness [source/isaaclab/isaaclab/envs/manager_based_rl_mimic_env.py:57-78](). The output action is compatible with `env.step()`.

- **`action_to_target_eef_pose(action: torch.Tensor) -> dict[str, torch.Tensor]`**  
  Inverse of above — reconstructs a mapping from EEF names to target poses from recorded environment actions, used for extracting trajectories from demonstrations [source/isaaclab/isaaclab/envs/manager_based_rl_mimic_env.py:80-92]().

- **`actions_to_gripper_actions(actions: torch.Tensor) -> dict[str, torch.Tensor]`**  
  Extracts gripper action components from a sequence of environment actions [source/isaaclab/isaaclab/envs/manager_based_rl_mimic_env.py:94-104]().

- **`get_object_poses(env_ids: Sequence[int] | None = None) -> dict[str, torch.Tensor]`**  
  Retrieves a dictionary associating object names to their 4×4 pose matrices in the environment [source/isaaclab/isaaclab/envs/manager_based_rl_mimic_env.py:106-125](). These object poses are used to define subtask-centric coordinate transformations during data generation.

### Optional Methods

- **`get_subtask_start_signals(env_ids: Sequence[int] | None = None) -> dict[str, torch.Tensor]`**  
  Returns binary flags signaling the start of subtasks [source/isaaclab/isaaclab/envs/manager_based_rl_mimic_env.py:127-142](). Used for automatic subtask start annotation and SkillGen integration.

- **`get_subtask_term_signals(env_ids: Sequence[int] | None = None) -> dict[str, torch.Tensor]`**  
  Provides termination signals for subtasks [source/isaaclab/isaaclab/envs/manager_based_rl_mimic_env.py:145-149](). Necessary for automatic annotation of subtask completion boundaries during dataset annotation.

### Class Diagram

```mermaid
graph TB
    MBRL["ManagerBasedRLEnv"]
    MBRLM["ManagerBasedRLMimicEnv"]
    MBRL --> MBRLM
    
    subgraph "ManagerBasedRLMimicEnv Required API"
        PTRAE["target_eef_pose_to_action()"]
        GREEFP["get_robot_eef_pose()"]
        ATTEFP["action_to_target_eef_pose()"]
        ATGA["actions_to_gripper_actions()"]
        GOP["get_object_poses()"]
    end
    
    subgraph "Optional Methods"
        SUBTSS["get_subtask_start_signals()"]
        SUBTTS["get_subtask_term_signals()"]
    end
    
    MBRLM --> PTRAE
    MBRLM --> GREEFP
    MBRLM --> ATTEFP
    MBRLM --> ATGA
    MBRLM --> GOP
    MBRLM --> SUBTSS
    MBRLM --> SUBTTS
```

Sources: `source/isaaclab/isaaclab/envs/manager_based_rl_mimic_env.py:21-149` [source/isaaclab/isaaclab/envs/manager_based_rl_mimic_env.py:21-149]()

---

## MimicEnvCfg and Configuration System

The Mimic environment configuration (`MimicEnvCfg`) structures parameters for dataset generation, subtask specification, and multi-effector coordination via constraints [source/isaaclab/isaaclab/envs/mimic_env_cfg.py:10-100]().

### DataGenConfig

Controls dataset generation parameters, including seed, trials, and generation guarantees [source/isaaclab/isaaclab/envs/mimic_env_cfg.py:22-99]().

### SubTaskConfig

Each subtask describes object references, subtask termination signals, selection strategy, noise parameters, and interpolation steps for data generation [source/isaaclab/isaaclab/envs/mimic_env_cfg.py:101-168]().

### Configuration Diagram

```mermaid
graph TB
    MimicEnvCfg["MimicEnvCfg"]
    DataGenCfg["DataGenConfig"]
    SubtaskConfigs["subtask_configs: dict[str, list[SubTaskConfig]]"]
    
    MimicEnvCfg --> DataGenCfg
    MimicEnvCfg --> SubtaskConfigs
```

Sources: `source/isaaclab/isaaclab/envs/mimic_env_cfg.py:19-168` [source/isaaclab/isaaclab/envs/mimic_env_cfg.py:19-168]()

---

## Data Generator and DataGenInfoPool

### DataGenInfoPool: Repository of Source Demonstrations

`DataGenInfoPool` maintains parsed demonstrations as time-series data including end-effector poses, object poses, target end-effector poses, and subtask signals.

### DataGenerator: Subtask Trajectory Synthesis

`DataGenerator` orchestrates the synthesis of new trajectories by composing object-centric subtask segments, applying transformations based on object poses, and interpolating between subtasks [source/isaaclab/isaaclab/envs/mimic_env_cfg.py:147-157]().

### Transform Source Segment Using Object Pose

```python
def transform_source_data_segment_using_object_pose(obj_pose, src_eef_poses, src_obj_pose):
    # Convert source EEF poses relative to source object frame
    src_eef_poses_rel_obj = PoseUtils.pose_in_A_to_pose_in_B(
        pose_in_A=src_eef_poses,
        pose_A_in_B=PoseUtils.pose_inv(src_obj_pose[None]),
    )
    # Apply relative poses to current object frame
    transformed_eef_poses = PoseUtils.pose_in_A_to_pose_in_B(
        pose_in_A=src_eef_poses_rel_obj,
        pose_A_in_B=obj_pose[None],
    )
    return transformed_eef_poses
```

### Data Generation Flow Diagram

```mermaid
graph TB
    Start["Start generation"]
    ResetEnv["Reset environment"]
    RandomOffsets["Randomize subtask boundaries"]
    
    ForEEFs["For each EEF"]
    ForSubtasks["For each Subtask"]
    
    SelectSrcDemo["select_source_demo()"]
    GenerateSubtaskTraj["generate_eef_subtask_trajectory()"]
    MergeTraj["merge_eef_subtask_trajectory()"]
    
    AfterMoreSubtasks{"More subtasks?"}
    AfterMoreEEFs{"More EEFs?"}
    
    ExecuteTraj["Execute trajectory"]
    CheckSuccess["Check generation success"]
    Record["Record and export episode"]
    Retry["Restart or exit"]
    
    Start --> ResetEnv --> RandomOffsets --> ForEEFs
    ForEEFs --> ForSubtasks
    ForSubtasks --> SelectSrcDemo --> GenerateSubtaskTraj --> MergeTraj --> AfterMoreSubtasks
    AfterMoreSubtasks -->|Yes| ForSubtasks
    AfterMoreSubtasks -->|No| AfterMoreEEFs
    AfterMoreEEFs -->|Yes| ForEEFs
    AfterMoreEEFs -->|No| ExecuteTraj
    ExecuteTraj --> CheckSuccess
    CheckSuccess -->|Success| Record --> Retry
    CheckSuccess -->|Failure| Retry
```

Sources: `source/isaaclab_mimic/isaaclab_mimic/datagen/data_generator.py:46-157` [source/isaaclab_mimic/isaaclab_mimic/datagen/data_generator.py:46-157]()

---

## Waypoints and Trajectory Representation

The data generation system uses a flexible, hierarchical waypoint representation spanning `Waypoint`, `WaypointSequence`, `WaypointTrajectory`, and `MultiWaypoint` classes [source/isaaclab_mimic/isaaclab_mimic/datagen/waypoint.py:21-419]().

Sources: `source/isaaclab_mimic/isaaclab_mimic/datagen/waypoint.py:21-430` [source/isaaclab_mimic/isaaclab_mimic/datagen/waypoint.py:21-419]()

---

## Data Generation: Asynchronous Execution

Data generation uses Python's `asyncio` to run multiple asynchronous generators in parallel with a synchronous environment stepping loop (`env_loop` and `run_data_generator`) [source/isaaclab_mimic/isaaclab_mimic/datagen/generation.py:30-157]().

Sources: `source/isaaclab_mimic/isaaclab_mimic/datagen/generation.py:30-157` [source/isaaclab_mimic/isaaclab_mimic/datagen/generation.py:30-157]()

---

## Annotation and Dataset Preparation

Isaac Lab provides `annotate_demos.py` to add subtask start/termination annotations to existing demonstration datasets using special recorder terms like `PreStepDatagenInfoRecorder` [scripts/imitation_learning/isaaclab_mimic/annotate_demos.py:105-164]().

Sources: `scripts/imitation_learning/isaaclab_mimic/annotate_demos.py:105-164` [scripts/imitation_learning/isaaclab_mimic/annotate_demos.py:105-164]()

---

# Page: Recording, Annotation and Datasets

# Recording, Annotation and Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/windows_ci_caches.py](.github/scripts/windows_ci_caches.py)
- [.github/workflows/install-ci.yml](.github/workflows/install-ci.yml)
- [.github/workflows/tools-tests.yml](.github/workflows/tools-tests.yml)
- [.github/workflows/windows-ci.yaml](.github/workflows/windows-ci.yaml)
- [conftest.py](conftest.py)
- [docs/source/api/lab_teleop/isaaclab_teleop.rst](docs/source/api/lab_teleop/isaaclab_teleop.rst)
- [scripts/imitation_learning/robomimic/play.py](scripts/imitation_learning/robomimic/play.py)
- [scripts/imitation_learning/robomimic/robust_eval.py](scripts/imitation_learning/robomimic/robust_eval.py)
- [scripts/imitation_learning/robomimic/train.py](scripts/imitation_learning/robomimic/train.py)
- [scripts/tools/replay_demos.py](scripts/tools/replay_demos.py)
- [source/isaaclab/isaaclab/envs/utils/_manual_success.py](source/isaaclab/isaaclab/envs/utils/_manual_success.py)
- [source/isaaclab/isaaclab/managers/recorder_manager.py](source/isaaclab/isaaclab/managers/recorder_manager.py)
- [source/isaaclab/isaaclab/utils/__init__.pyi](source/isaaclab/isaaclab/utils/__init__.pyi)
- [source/isaaclab/isaaclab/utils/configclass.py](source/isaaclab/isaaclab/utils/configclass.py)
- [source/isaaclab/isaaclab/utils/datasets/dataset_file_handler_base.py](source/isaaclab/isaaclab/utils/datasets/dataset_file_handler_base.py)
- [source/isaaclab/isaaclab/utils/datasets/episode_data.py](source/isaaclab/isaaclab/utils/datasets/episode_data.py)
- [source/isaaclab/isaaclab/utils/datasets/hdf5_dataset_file_handler.py](source/isaaclab/isaaclab/utils/datasets/hdf5_dataset_file_handler.py)
- [source/isaaclab/isaaclab/utils/dict.py](source/isaaclab/isaaclab/utils/dict.py)
- [source/isaaclab/test/cli/test_teleop_entrypoints.py](source/isaaclab/test/cli/test_teleop_entrypoints.py)
- [source/isaaclab/test/cli/test_test_orchestrator_result_handling.py](source/isaaclab/test/cli/test_test_orchestrator_result_handling.py)
- [source/isaaclab/test/envs/test_manager_based_env.py](source/isaaclab/test/envs/test_manager_based_env.py)
- [source/isaaclab/test/envs/test_manual_success.py](source/isaaclab/test/envs/test_manual_success.py)
- [source/isaaclab/test/install_ci/misc/cartpole_training_smoke.py](source/isaaclab/test/install_ci/misc/cartpole_training_smoke.py)
- [source/isaaclab/test/managers/test_event_manager.py](source/isaaclab/test/managers/test_event_manager.py)
- [source/isaaclab/test/managers/test_recorder_manager.py](source/isaaclab/test/managers/test_recorder_manager.py)
- [source/isaaclab/test/managers/test_recorder_manager_integration.py](source/isaaclab/test/managers/test_recorder_manager_integration.py)
- [source/isaaclab/test/managers/test_reward_manager.py](source/isaaclab/test/managers/test_reward_manager.py)
- [source/isaaclab/test/utils/test_configclass.py](source/isaaclab/test/utils/test_configclass.py)
- [source/isaaclab/test/utils/test_dict.py](source/isaaclab/test/utils/test_dict.py)
- [source/isaaclab/test/utils/test_episode_data.py](source/isaaclab/test/utils/test_episode_data.py)
- [source/isaaclab/test/utils/test_hdf5_dataset_file_handler.py](source/isaaclab/test/utils/test_hdf5_dataset_file_handler.py)
- [source/isaaclab_experimental/isaaclab_experimental/managers/event_manager.py](source/isaaclab_experimental/isaaclab_experimental/managers/event_manager.py)
- [source/isaaclab_teleop/test/test_device_selection.py](source/isaaclab_teleop/test/test_device_selection.py)
- [source/isaaclab_teleop/test/test_record_demos_commands.py](source/isaaclab_teleop/test/test_record_demos_commands.py)
- [tools/hang_dump.py](tools/hang_dump.py)
- [tools/test_crash_journal.py](tools/test_crash_journal.py)

</details>



This leaf page details demonstration recording, replay, annotation workflows, and dataset handling within Isaac Lab. It covers the core scripts, the `RecorderManager`, HDF5 dataset file handlers, and subtask annotation workflows essential for imitation learning pipelines.

---

## 1. Recording Demonstrations with `record_demos.py`

The demonstration recording subsystem captures expert trajectories by teleoperating Isaac Lab environments. It runs across multiple parallel environments and records fine-grained state and action logs per timestep.

### Key Capabilities and Data Flow

- Configurable task environments and parallel instance counts.
- Synchronized recording of actions, observations, and states via active recorder terms.
- Automatic flushing of collected episodes into HDF5 dataset files managed by `RecorderManager` [source/isaaclab/isaaclab/managers/recorder_manager.py:27-60]().

Sources:
- `source/isaaclab/isaaclab/managers/recorder_manager.py:27-60`()

---

## 2. Demonstration Replay via `replay_demos.py`

The `replay_demos.py` entrypoint script replays recorded demonstration episodes from HDF5 datasets back into Isaac Lab environments to validate state trajectories and dataset integrity [scripts/tools/replay_demos.py:1-25]().

### Implementation Details

- Loads episode streams using `HDF5DatasetFileHandler` [source/isaaclab/isaaclab/utils/datasets/hdf5_dataset_file_handler.py:43-128]().
- Feeds recorded actions step-by-step into the simulation loop.
- Validates runtime states against recorded observations.

Sources:
- `scripts/tools/replay_demos.py:1-26`()
- `source/isaaclab/isaaclab/utils/datasets/hdf5_dataset_file_handler.py:43-128`()

---

## 3. The `RecorderManager` and `RecorderTerm`

The `RecorderManager` orchestrates data collection across the environment lifecycle by managing multiple `RecorderTerm` instances [source/isaaclab/isaaclab/managers/recorder_manager.py:61-180]().

### Lifecycle Callbacks

Recorder terms define callbacks across distinct environment phases:
- `record_pre_reset`: Invoked at the beginning of `env.reset()` before state changes take effect [source/isaaclab/isaaclab/managers/recorder_manager.py:88-101]().
- `record_post_reset`: Invoked at the conclusion of `env.reset()` [source/isaaclab/isaaclab/managers/recorder_manager.py:103-114]().
- `record_pre_step`: Invoked at the start of `env.step()` after action processing [source/isaaclab/isaaclab/managers/recorder_manager.py:115-123]().
- `record_post_step`: Invoked at the end of `env.step()` [source/isaaclab/isaaclab/managers/recorder_manager.py:124-132]().
- `record_post_physics_decimation_step`: Invoked after substep physics execution [source/isaaclab/isaaclab/managers/recorder_manager.py:133-141]().

### Dataset Export Modes

Configured via `RecorderManagerBaseCfg`, `DatasetExportMode` defines how recorded episodes are exported:
- `EXPORT_NONE`: Disables export [source/isaaclab/isaaclab/managers/recorder_manager.py:30]().
- `EXPORT_ALL`: Exports all episodes to a single file [source/isaaclab/isaaclab/managers/recorder_manager.py:31]().
- `EXPORT_SUCCEEDED_FAILED_IN_SEPARATE_FILES`: Separates runs by success flag [source/isaaclab/isaaclab/managers/recorder_manager.py:32]().
- `EXPORT_SUCCEEDED_ONLY`: Keeps only successful runs [source/isaaclab/isaaclab/managers/recorder_manager.py:33]().

Sources:
- `source/isaaclab/isaaclab/managers/recorder_manager.py:61-180`()

---

## 4. HDF5 Dataset Handling (`HDF5DatasetFileHandler` and `EpisodeData`)

Isaac Lab utilizes HDF5 datasets to store episodic demonstration data [source/isaaclab/isaaclab/utils/datasets/hdf5_dataset_file_handler.py:43-151]().

### `HDF5DatasetFileHandler`

- Manages file streams (`h5py.File`), dataset groups, and attributes (e.g., format versions, environment arguments) [source/isaaclab/isaaclab/utils/datasets/hdf5_dataset_file_handler.py:43-104]().
- Automatically handles legacy quaternion format conversion (`WXYZ` to `XYZW` version 1 format) [source/isaaclab/isaaclab/utils/datasets/hdf5_dataset_file_handler.py:22-41]().
- Loads episodes into memory via `load_episode()` [source/isaaclab/isaaclab/utils/datasets/hdf5_dataset_file_handler.py:152-186]().

Sources:
- `source/isaaclab/isaaclab/utils/datasets/hdf5_dataset_file_handler.py:22-186`()

---

## 5. Subtask Annotation Workflows

Annotation augments raw demonstration files with semantic subtask boundaries, target end-effector poses, and start/termination signals required for advanced dataset generation and imitation learning pipelines.

### Modes of Annotation

| Mode | Description | Requirements |
|---|---|---|
| Automatic | Environment API detects subtask term and start signals | Environment implements subtask API methods |
| Manual | Human annotator sets boundaries during replay via keyboard | No environment method requirements |

Sources:
- `source/isaaclab/isaaclab/managers/recorder_manager.py:61-152`()

---

## 6. Recorder Terms for Annotation (`MimicRecorderManagerCfg`)

Specialized recorder terms capture trajectory metadata such as object poses, end-effector poses, and subtask completion flags. These are stored under structured observation namespaces (`obs/datagen_info/...`) within the dataset file.

Sources:
- `source/isaaclab/isaaclab/managers/recorder_manager.py:88-141`()

---

## 7. Data Structures in Annotated Datasets

Annotated datasets align temporal streams across episodes:

| Field Path | Shape | Description |
|---|---|---|
| `obs/datagen_info/eef_pose/{eef}` | `[T, 4, 4]` | End-effector pose matrices per timestep |
| `obs/datagen_info/object_pose/{obj}` | `[T, 4, 4]` | Object poses relative to the origin |
| `obs/datagen_info/subtask_term_signals/{signal_name}` | `[T, 1]` | Boolean subtask completion flags |

Sources:
- `source/isaaclab/isaaclab/utils/datasets/hdf5_dataset_file_handler.py:152-186`()

---

## 8. Integration Diagram: Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Recording["TeleoperationRecording"]
        NL_Replay["DemonstrationReplay"]
        NL_Datasets["HDF5DatasetStorage"]
    end

    subgraph "CodeEntitySpace"
        CD_RecordScript["scripts/tools/replay_demos.py"]
        CD_RecorderMgr["isaaclab.managers.recorder_manager:RecorderManager"]
        CD_HDF5Handler["isaaclab.utils.datasets.hdf5_dataset_file_handler:HDF5DatasetFileHandler"]
        CD_EpisodeData["isaaclab.utils.datasets.episode_data:EpisodeData"]
    end

    NL_Recording --> CD_RecorderMgr
    NL_Replay --> CD_RecordScript
    NL_Datasets --> CD_HDF5Handler
    CD_RecordScript --> CD_HDF5Handler
    CD_RecorderMgr --> CD_EpisodeData
    CD_HDF5Handler --> CD_EpisodeData
```

Sources:
- `scripts/tools/replay_demos.py:1-26`()
- `source/isaaclab/isaaclab/managers/recorder_manager.py:61-180`()
- `source/isaaclab/isaaclab/utils/datasets/hdf5_dataset_file_handler.py:43-186`()

---

## 9. Call Graph for Replay and Dataset Handling

```mermaid
flowchart TD
    subgraph "ExecutionEntrypoints"
        ReplayScript["scripts/tools/replay_demos.py"]
    end

    subgraph "DatasetHandlers"
        FileHandler["isaaclab.utils.datasets.hdf5_dataset_file_handler:HDF5DatasetFileHandler"]
        EpData["isaaclab.utils.datasets.episode_data:EpisodeData"]
    end

    subgraph "ManagerSubsystem"
        RecMgr["isaaclab.managers.recorder_manager:RecorderManager"]
        RecTerm["isaaclab.managers.recorder_manager:RecorderTerm"]
    end

    ReplayScript -->|"open()"| FileHandler
    FileHandler -->|"load_episode()"| EpData
    RecMgr -->|"instantiates"| RecTerm
    RecMgr -->|"writes"| FileHandler
```

Sources:
- `scripts/tools/replay_demos.py:1-26`()
- `source/isaaclab/isaaclab/managers/recorder_manager.py:61-180`()
- `source/isaaclab/isaaclab/utils/datasets/hdf5_dataset_file_handler.py:43-186`()

---

## 10. Summary

This page outlined Isaac Lab's recording, replay, and dataset handling facilities. The combination of `RecorderManager`, modular `RecorderTerm` callbacks, and `HDF5DatasetFileHandler` provides a robust framework for recording, structuring, and consuming expert demonstration data for imitation learning.

Sources:
- `scripts/tools/replay_demos.py:1-26`()
- `source/isaaclab/isaaclab/managers/recorder_manager.py:61-180`()
- `source/isaaclab/isaaclab/utils/datasets/hdf5_dataset_file_handler.py:43-186`()

---

# Page: Imitation Learning with Robomimic

# Imitation Learning with Robomimic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/lab_teleop/isaaclab_teleop.rst](docs/source/api/lab_teleop/isaaclab_teleop.rst)
- [docs/source/features/imitation-learning/humanoids_imitation.rst](docs/source/features/imitation-learning/humanoids_imitation.rst)
- [scripts/imitation_learning/locomanipulation_sdg/gr00t/convert_dataset.py](scripts/imitation_learning/locomanipulation_sdg/gr00t/convert_dataset.py)
- [scripts/imitation_learning/locomanipulation_sdg/gr00t/data_config.py](scripts/imitation_learning/locomanipulation_sdg/gr00t/data_config.py)
- [scripts/imitation_learning/locomanipulation_sdg/gr00t/policy.py](scripts/imitation_learning/locomanipulation_sdg/gr00t/policy.py)
- [scripts/imitation_learning/locomanipulation_sdg/gr00t/policy_client.py](scripts/imitation_learning/locomanipulation_sdg/gr00t/policy_client.py)
- [scripts/imitation_learning/locomanipulation_sdg/gr00t/requirements.txt](scripts/imitation_learning/locomanipulation_sdg/gr00t/requirements.txt)
- [scripts/imitation_learning/locomanipulation_sdg/gr00t/serve_policy.py](scripts/imitation_learning/locomanipulation_sdg/gr00t/serve_policy.py)
- [scripts/imitation_learning/locomanipulation_sdg/gr00t/test/test_policy_client.py](scripts/imitation_learning/locomanipulation_sdg/gr00t/test/test_policy_client.py)
- [scripts/imitation_learning/locomanipulation_sdg/plot_navigation_trajectory.py](scripts/imitation_learning/locomanipulation_sdg/plot_navigation_trajectory.py)
- [scripts/imitation_learning/robomimic/play.py](scripts/imitation_learning/robomimic/play.py)
- [scripts/imitation_learning/robomimic/robust_eval.py](scripts/imitation_learning/robomimic/robust_eval.py)
- [scripts/imitation_learning/robomimic/train.py](scripts/imitation_learning/robomimic/train.py)
- [scripts/tools/replay_demos.py](scripts/tools/replay_demos.py)
- [source/isaaclab/isaaclab/envs/utils/_manual_success.py](source/isaaclab/isaaclab/envs/utils/_manual_success.py)
- [source/isaaclab/test/cli/test_teleop_entrypoints.py](source/isaaclab/test/cli/test_teleop_entrypoints.py)
- [source/isaaclab/test/envs/test_manual_success.py](source/isaaclab/test/envs/test_manual_success.py)
- [source/isaaclab_teleop/test/test_device_selection.py](source/isaaclab_teleop/test/test_device_selection.py)
- [source/isaaclab_teleop/test/test_record_demos_commands.py](source/isaaclab_teleop/test/test_record_demos_commands.py)

</details>



## Purpose and Scope

This page details the integration and usage of the `robomimic` library within Isaac Lab for imitation learning. It covers the end-to-end pipeline from dataset recording of human demonstrations, training policies using `robomimic` algorithms, visuomotor learning incorporating image observations and visual augmentation, to robust evaluation of trained policies. The focus is on technical implementation, data flow, primary classes, functions, and script utilities.

Sources: [scripts/imitation_learning/robomimic/train.py:28-44](), [scripts/imitation_learning/robomimic/play.py:6-18](), [scripts/imitation_learning/robomimic/robust_eval.py:6-25]()

---

## Robomimic Integration Architecture and Data Flow

Isaac Lab integrates `robomimic` by generating demonstration datasets in HDF5 format compatible with `robomimic`’s data schema. Policies trained with `robomimic` algorithms operate on environments managed by Isaac Lab, enabling seamless deployment of imitation learning.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        A["Environment Simulation"]
        B["Sensor Data Capture"]
        C["Dataset Serialization"]
        D["Policy Training"]
        E["Policy Evaluation"]
    end

    subgraph "CodeEntitySpace"
        F["ManagerBasedRLEnv"]
        G["RecorderManager"]
        H["HDF5DatasetFileHandler"]
        I["train.py:train()"]
        J["play.py:rollout()"]
        K["robust_eval.py:evaluate_model()"]
    end

    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
    E --> K
```
*Figure 1: Bridging Natural Language Space concepts to Code Entity Space components.*

### Data Flow Overview

```mermaid
graph TB
    subgraph "IsaacLabEnvironment"
        Env["ManagerBasedRLEnv"]
        Sensors["Sensors"]
        Recorder["RecorderManager"]
    end

    subgraph "DataStorage"
        HDF5["HDF5 Dataset"]
        Handler["HDF5DatasetFileHandler"]
    end

    subgraph "RobomimicTraining"
        TrainScript["scripts/imitation_learning/robomimic/train.py"]
        AlgoFactory["robomimic.algo.algo_factory"]
        Policy["Trained Policy Checkpoint"]
    end

    subgraph "Evaluation"
        EvalScript["scripts/imitation_learning/robomimic/play.py"]
        RobustEval["scripts/imitation_learning/robomimic/robust_eval.py"]
    end

    Env --> Sensors
    Sensors --> Recorder
    Recorder --> Handler
    Handler --> HDF5
    HDF5 --> TrainScript
    TrainScript --> AlgoFactory
    AlgoFactory --> Policy
    Policy --> EvalScript
    Policy --> RobustEval
    EvalScript --> Env
```
*Figure 2: Data flow from environment execution and recording to robomimic training and evaluation.*

Sources: [scripts/imitation_learning/robomimic/train.py:124-153](), [scripts/imitation_learning/robomimic/play.py:126-153](), [scripts/imitation_learning/robomimic/robust_eval.py:145-180]()

---

## Dataset Recording and Format

Isaac Lab employs `RecorderManager` to collect demonstration data from interactions controlled by human teleoperation or scripted policy rollouts.

### Dataset Structure

`robomimic` datasets follow a hierarchical HDF5 schema compatible with standard tooling:
- Root group `data/` contains sub-groups per demo (`demo_0/`, `demo_1/`, etc.).
- Each demo contains `obs/` (observation dictionary per timestep), `actions/`, `next_obs/`, and `states/`.

### Dataset Utilities

`HDF5DatasetFileHandler` (invoked via [scripts/tools/replay_demos.py:16]() and related tools) facilitates inspection, playback, and metadata querying of recordings, interfacing directly with Isaac Lab environments.

Sources: [scripts/tools/replay_demos.py:1-25]()

---

## Training Workflows

The `robomimic` policy training script `train.py` integrates with Isaac Lab to support multiple configuration options, dataset normalization, and algorithm variants.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        L1["Action Normalization"]
        L2["Metadata Extraction"]
        L3["Validation Rollouts"]
        L4["Algorithm Instantiation"]
        L5["Epoch Training Loop"]
    end

    subgraph "CodeEntitySpace"
        C1["normalize_hdf5_actions"]
        C2["FileUtils.get_env_metadata_from_dataset"]
        C3["gym.make / OrderedDict"]
        C4["algo_factory"]
        C5["TrainUtils.run_epoch"]
    end

    L1 --> C1
    L2 --> C2
    L3 --> C3
    L4 --> C4
    L5 --> C5
```
*Figure 3: Training workflow components mapped from functional requirements to code entities.*

### Key Workflow Elements
- **Action Normalization**: Actions in the dataset are normalized to $[-1, 1]$ via `normalize_hdf5_actions` [scripts/imitation_learning/robomimic/train.py:78-121]().
- **Metadata Extraction**: Environment names and shape metadata are extracted using `FileUtils.get_env_metadata_from_dataset` and `FileUtils.get_shape_metadata_from_dataset` [scripts/imitation_learning/robomimic/train.py:160-165]().
- **Algorithm Instantiation**: Instantiates algorithms via `algo_factory` (e.g., BC, BC-RNN) [scripts/imitation_learning/robomimic/train.py:66-70]().
- **Training Loop**: Runs epochs using `TrainUtils.run_epoch` with PyTorch `DataLoader` batching [scripts/imitation_learning/robomimic/train.py:64-70]().

Sources: [scripts/imitation_learning/robomimic/train.py:60-121](), [scripts/imitation_learning/robomimic/train.py:160-200]()

---

## Visuomotor Learning and Augmentation

### Processing Visual Observations

Policies expecting images operate on observations converted from Isaac Lab image outputs. In `play.py` and `robust_eval.py`, images are converted from Isaac Lab’s `[H, W, C]` `uint8` format to `[C, H, W]` normalized float tensors suitable for model input.

Sources: [scripts/imitation_learning/robomimic/play.py:78-115](), [scripts/imitation_learning/robomimic/robust_eval.py:98-116]()

---

## Policy Evaluation and Robustness

Evaluating imitation learning policies includes single-checkpoint playback and robust multi-seed, multi-setting evaluations.

### Play Trained Policies (`play.py`)
- The `rollout` function executes policies step-by-step in Isaac Lab environments [scripts/imitation_learning/robomimic/play.py:61-124]().
- Observations are deep-copied and image observations are normalized for inference [scripts/imitation_learning/robomimic/play.py:78-95]().
- Actions are unnormalized using training-time normalization bounds if provided [scripts/imitation_learning/robomimic/play.py:101-106]().

### Robust Evaluation (`robust_eval.py`)
- Evaluates checkpoints across multiple seeds and environmental variations (lighting, textures) [scripts/imitation_learning/robomimic/robust_eval.py:6-25]().
- Supports enabling or disabling Fabric physics backends and exports evaluation trajectories [scripts/imitation_learning/robomimic/robust_eval.py:27-57]().

```mermaid
graph LR
    Obs["env.reset()"] --> Pre["Process Observations / Images"]
    Pre --> Model["policy(obs)"]
    Model --> Post["Unnormalize Actions"]
    Post --> Act["env.step(actions)"]
    Act --> Check{"Success / Terminated?"}
    Check -- No --> Pre
    Check -- Yes --> End["End Rollout"]
```
*Figure 4: Policy evaluation rollout loop.*

Sources: [scripts/imitation_learning/robomimic/play.py:61-124](), [scripts/imitation_learning/robomimic/robust_eval.py:80-143]()

---

## Key Implementation Entities

| Class / Function | File Path | Role |
| :--- | :--- | :--- |
| `normalize_hdf5_actions` | `scripts/imitation_learning/robomimic/train.py:78-121` | Normalizes dataset actions to $[-1, 1]$. |
| `train` | `scripts/imitation_learning/robomimic/train.py:124-153` | Main training orchestration routine. |
| `rollout` | `scripts/imitation_learning/robomimic/play.py:61-124` | Executes single policy rollout loop in the environment. |
| `main` | `scripts/imitation_learning/robomimic/play.py:126-153` | Parses configuration, initializes environments, and loads checkpoints. |
| `rollout` | `scripts/imitation_learning/robomimic/robust_eval.py:80-143` | Evaluates a single policy rollout for robustness testing. |
| `evaluate_model` | `scripts/imitation_learning/robomimic/robust_eval.py:145-168` | Evaluates a model checkpoint across rollouts and seeds. |

Sources: [scripts/imitation_learning/robomimic/train.py:78-153](), [scripts/imitation_learning/robomimic/play.py:61-153](), [scripts/imitation_learning/robomimic/robust_eval.py:80-168]()

---

# Page: SkillGen, Locomanipulation SDG and Cosmos

# SkillGen, Locomanipulation SDG and Cosmos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/features/imitation-learning/humanoids_imitation.rst](docs/source/features/imitation-learning/humanoids_imitation.rst)
- [scripts/imitation_learning/locomanipulation_sdg/generate_data.py](scripts/imitation_learning/locomanipulation_sdg/generate_data.py)
- [scripts/imitation_learning/locomanipulation_sdg/gr00t/convert_dataset.py](scripts/imitation_learning/locomanipulation_sdg/gr00t/convert_dataset.py)
- [scripts/imitation_learning/locomanipulation_sdg/gr00t/data_config.py](scripts/imitation_learning/locomanipulation_sdg/gr00t/data_config.py)
- [scripts/imitation_learning/locomanipulation_sdg/gr00t/no_flash_attn.patch](scripts/imitation_learning/locomanipulation_sdg/gr00t/no_flash_attn.patch)
- [scripts/imitation_learning/locomanipulation_sdg/gr00t/policy.py](scripts/imitation_learning/locomanipulation_sdg/gr00t/policy.py)
- [scripts/imitation_learning/locomanipulation_sdg/gr00t/policy_client.py](scripts/imitation_learning/locomanipulation_sdg/gr00t/policy_client.py)
- [scripts/imitation_learning/locomanipulation_sdg/gr00t/requirements.txt](scripts/imitation_learning/locomanipulation_sdg/gr00t/requirements.txt)
- [scripts/imitation_learning/locomanipulation_sdg/gr00t/rollout_policy.py](scripts/imitation_learning/locomanipulation_sdg/gr00t/rollout_policy.py)
- [scripts/imitation_learning/locomanipulation_sdg/gr00t/serve_policy.py](scripts/imitation_learning/locomanipulation_sdg/gr00t/serve_policy.py)
- [scripts/imitation_learning/locomanipulation_sdg/gr00t/test/test_policy_client.py](scripts/imitation_learning/locomanipulation_sdg/gr00t/test/test_policy_client.py)
- [scripts/imitation_learning/locomanipulation_sdg/plot_navigation_trajectory.py](scripts/imitation_learning/locomanipulation_sdg/plot_navigation_trajectory.py)
- [source/isaaclab/isaaclab/sim/views/base_frame_view.py](source/isaaclab/isaaclab/sim/views/base_frame_view.py)
- [source/isaaclab/isaaclab/sim/views/usd_frame_view.py](source/isaaclab/isaaclab/sim/views/usd_frame_view.py)
- [source/isaaclab/isaaclab/utils/warp/fabric.py](source/isaaclab/isaaclab/utils/warp/fabric.py)
- [source/isaaclab/test/sim/frame_view_contract_utils.py](source/isaaclab/test/sim/frame_view_contract_utils.py)
- [source/isaaclab_mimic/isaaclab_mimic/locomanipulation_sdg/envs/__init__.py](source/isaaclab_mimic/isaaclab_mimic/locomanipulation_sdg/envs/__init__.py)
- [source/isaaclab_mimic/isaaclab_mimic/locomanipulation_sdg/envs/g1_locomanipulation_sdg_env.py](source/isaaclab_mimic/isaaclab_mimic/locomanipulation_sdg/envs/g1_locomanipulation_sdg_env.py)
- [source/isaaclab_mimic/isaaclab_mimic/locomanipulation_sdg/envs/g1_locomanipulation_sdg_env_cfg.py](source/isaaclab_mimic/isaaclab_mimic/locomanipulation_sdg/envs/g1_locomanipulation_sdg_env_cfg.py)
- [source/isaaclab_mimic/isaaclab_mimic/locomanipulation_sdg/scene_utils.py](source/isaaclab_mimic/isaaclab_mimic/locomanipulation_sdg/scene_utils.py)
- [source/isaaclab_mimic/test/test_locomanipulation_sdg_cfg.py](source/isaaclab_mimic/test/test_locomanipulation_sdg_cfg.py)

</details>



This page explains the technical implementation, data pipelines, and class architectures of three integrated components in Isaac Lab's imitation learning and synthetic data generation ecosystem: **SkillGen** for motion-planning-based data generation, the **locomanipulation Semantic Data Generation (SDG)** pipeline built around occupancy maps and scene utilities, and **Cosmos / LeRobot (GNx)** visual data conversion and augmentation pipelines.

---

## 1. SkillGen: Motion-Planning-Based Demonstration Generation

SkillGen uses GPU-accelerated motion planning via cuRobo to synthesize smooth, kinematically feasible robot trajectories bridging human-annotated skill segments. It extends Isaac Lab’s imitation learning pipeline by producing high-quality demonstrations for training visuomotor policies.

### Implementation Overview

- SkillGen relies on **cuRobo** to fill in motion between discrete manually segmented skill steps such as grasps or placements.
- It processes annotated trajectories by splitting them into skill subtasks, then plans collision-free interpolation between these segments respecting robot kinematics.
- Optional streaming via the `rerun-sdk` visualizes planned end-effector trajectories, workspace obstacles, and collision checks in real time for debugging.

### Data Flow

1. **Skill Annotations**: Human demonstrations are segmented by skill transition signals (e.g., `grasp_1`, `stack_1`, `grasp_2`) implemented as binary terms in environment observations.
2. **Motion Planning Calls**: cuRobo plans trajectories between these segmented points, outputting continuous trajectory data in joint-space and Cartesian space.
3. **Trajectory Merging**: These planned trajectories are merged with original skill segments into a single high-fidelity demonstration dataset.

### Key Classes and Configuration

- Environment observation terms include joint states, end-effector poses, and multi-modal sensors defined in configurations like `FrankaCubeStackVisuomotorCosmosEnvCfg`.
- Mimic configurations such as `FrankaCubeStackIKRelVisuomotorCosmosMimicEnvCfg` map subtask configs to underlying data generation routines.

### SkillGen Code Entity Diagram

```mermaid
graph TD
    EnvCfg["FrankaCubeStackVisuomotorCosmosEnvCfg"]
    SubtasksCfg["SubtaskCfg: grasp_1, stack_1, grasp_2"]
    MimicEnvCfg["FrankaCubeStackIKRelVisuomotorCosmosMimicEnvCfg"]
    MimicSubtaskCfg["SubTaskConfig"]
    DatagenCfg["datagen_config"]

    EnvCfg -->|defines observations| SubtasksCfg
    SubtasksCfg -->|mapped to| MimicSubtaskCfg
    MimicEnvCfg --> MimicSubtaskCfg
    MimicEnvCfg --> DatagenCfg
    EnvCfg --> MimicEnvCfg
```

Sources:
- `source/isaaclab_tasks/isaaclab_tasks/manager_based/manipulation/stack/config/franka/stack_ik_rel_visuomotor_cosmos_env_cfg.py:20-123`
- `source/isaaclab_mimic/isaaclab_mimic/envs/franka_stack_ik_rel_visuomotor_cosmos_mimic_env_cfg.py:15-128`

---

## 2. Locomanipulation SDG Pipeline: Occupancy Maps, Scene Utilities and the G1 Environment

The Locomanipulation Semantic Data Generation (SDG) pipeline generates augmented task data synthesizing spatiosensorimotor sequences by decomposing tasks into discrete states, occupancy representations, and navigation-control-driven path planning.

### Pipeline Components

- **Occupancy Maps**: Represent workspace obstacles and free-space as 2D occupancy grids, enabling collision-aware path planning (`OccupancyMap`).
- **Scene Utilities**: Abstraction classes such as `SceneAsset`, `SceneBody`, `SceneFixture`, and `RelativePose` manage pose transformations and occupancy data associations at runtime [source/isaaclab_mimic/isaaclab_mimic/locomanipulation_sdg/scene_utils.py:20-191]().
- **LocomanipulationSDGEnv**: The environment class that wraps locomotion and manipulation phases, incorporating robot actuation policies controlled via classical path-following algorithms.

### SDG State Machine

Locomanipulation tasks are managed via `LocomanipulationSDGDataGenerationState` [scripts/imitation_learning/locomanipulation_sdg/generate_data.py:171-191]():

- `GRASP_OBJECT`: Robot grasps object at start position (`0`).
- `LIFT_OBJECT`: Robot lifts object while stationary (`1`).
- `NAVIGATE`: Robot navigates to approach position with object (`2`).
- `APPROACH`: Robot approaches final goal position (`3`).
- `DROP_OFF_OBJECT`: Robot places object at end position (`4`).
- `DONE`: Task completed (`5`).

### Navigation Control Configuration

Proportional control parameters for navigation velocity commands are defined via `LocomanipulationSDGControlConfig` [scripts/imitation_learning/locomanipulation_sdg/generate_data.py:193-206](), configuring `angular_gain`, `linear_gain`, `linear_max`, and `distance_threshold`.

### G1 Environment and Scene Configuration

The `G1LocomanipulationSDGEnv` class and its configuration `G1LocomanipulationSDGEnvCfg` extend the base SDG environment to support humanoid robots like the Unitree G1 [source/isaaclab_mimic/isaaclab_mimic/locomanipulation_sdg/envs/g1_locomanipulation_sdg_env.py:26-49]():
- Loads background assets (`background_usd_path`), forklifts, and boxes dynamically [source/isaaclab_mimic/isaaclab_mimic/locomanipulation_sdg/envs/g1_locomanipulation_sdg_env_cfg.py:72-106]().
- Implements `load_input_data()` to extract actions and states from recorded episodes [source/isaaclab_mimic/isaaclab_mimic/locomanipulation_sdg/envs/g1_locomanipulation_sdg_env.py:57-82]().
- Implements `build_action_vector()` to pack upper-body hand poses, finger joint targets, and base velocity into the simulation action space [source/isaaclab_mimic/isaaclab_mimic/locomanipulation_sdg/envs/g1_locomanipulation_sdg_env.py:84-147]().
- Uses `UsdFrameView` for batched transform reads and writes on static scene fixtures and assets [source/isaaclab/isaaclab/sim/views/usd_frame_view.py:25-60]() and [source/isaaclab_mimic/isaaclab_mimic/locomanipulation_sdg/scene_utils.py:98-157]().

### Locomanipulation SDG Pipeline Code Entity Diagram

```mermaid
flowchart TD
    OccupancyMap["OccupancyMap"]
    SceneUtils["SceneBody, SceneFixture, RelativePose"]
    ControlCfg["LocomanipulationSDGControlConfig"]
    SDGEnv["LocomanipulationSDGEnv"]
    G1Env["G1LocomanipulationSDGEnv"]
    G1EnvCfg["G1LocomanipulationSDGEnvCfg"]

    OccupancyMap --> SceneUtils
    SceneUtils --> SDGEnv
    ControlCfg --> SDGEnv
    SDGEnv --> G1Env
    G1EnvCfg --> G1Env
```

Sources:
- `scripts/imitation_learning/locomanipulation_sdg/generate_data.py:171-206`
- `source/isaaclab_mimic/isaaclab_mimic/locomanipulation_sdg/scene_utils.py:20-191`
- `source/isaaclab_mimic/isaaclab_mimic/locomanipulation_sdg/envs/g1_locomanipulation_sdg_env.py:26-157`
- `source/isaaclab_mimic/isaaclab_mimic/locomanipulation_sdg/envs/g1_locomanipulation_sdg_env_cfg.py:37-165`
- `source/isaaclab/isaaclab/sim/views/usd_frame_view.py:25-60`

---

## 3. Cosmos and Dataset Conversion Pipelines (GR00T / LeRobot)

Datasets generated through the locomanipulation SDG pipeline can be converted, rolled out, and augmented using external policy runtimes (such as GR00T N1.5) and LeRobot (GNx) dataset formats [scripts/imitation_learning/locomanipulation_sdg/gr00t/requirements.txt:1-19]().

### Dataset Conversion (`convert_dataset.py`)
- Converts HDF5 locomanipulation datasets into LeRobot GNx format containing parquet tables, MP4 videos, and metadata [scripts/imitation_learning/locomanipulation_sdg/gr00t/convert_dataset.py:6-22]().
- Uses `pose_to_transform()` and `pose_from_transform()` leveraging SciPy's `RigidTransform` and `Rotation` to convert 7D poses (position + scalar-last quaternion) [scripts/imitation_learning/locomanipulation_sdg/gr00t/convert_dataset.py:23-52]().
- Computes relative poses via `compute_relative_pose()` for target objects expressed in local base or fixture frames [scripts/imitation_learning/locomanipulation_sdg/gr00t/convert_dataset.py:71-84]().

### Policy Rollout and Initial State Replay (`rollout_policy.py` & `policy.py`)
- `Policy` wraps `Gr00tPolicy` with data configuration maps (`DATA_CONFIG_MAP["g1_locomanipulation_sdg"]`) to retrieve actions from model checkpoints [scripts/imitation_learning/locomanipulation_sdg/gr00t/policy.py:11-35]().
- `build_initial_state_for_replay()` aligns robot and object poses relative to the current scene's start fixture coordinate frame during environment resets [scripts/imitation_learning/locomanipulation_sdg/gr00t/rollout_policy.py:103-168]().

### Cosmos Visual Augmentation Pipeline

Cosmos enables visual domain randomization for synthetic imitation-learning datasets by transforming recorded robot sensor data into video sequences, augmenting them with generative world models, and reintegrating augmented frames back into HDF5 datasets.

1. **HDF5 to MP4 Conversion**: Extracts multi-modal arrays (RGB, depth, normals, segmentation) and encodes them as MP4 video files.
2. **Prompt Generation**: Uses JSON templates (`templates.json`) to generate lighting, styling, and color prompts.
3. **Generative World Model Augmentation**: Applies generative models to synthesize novel visual appearances without re-simulating physics.
4. **MP4 to HDF5 Reintegration**: Decodes augmented videos back into frame arrays and merges them into new HDF5 datasets while retaining original robot states and actions.

### Cosmos and Policy Rollout Code Entity Diagram

```mermaid
graph LR
    HDF5Data["HDF5 Dataset"]
    ConvertScript["convert_dataset.py"]
    GNxDataset["LeRobot GNx Dataset"]
    RolloutScript["rollout_policy.py"]
    PolicyWrapper["Policy (gr00t.model.policy.Gr00tPolicy)"]
    CosmosModel["Cosmos Generative World Model"]

    HDF5Data --> ConvertScript --> GNxDataset
    GNxDataset --> RolloutScript
    RolloutScript --> PolicyWrapper
    HDF5Data --> CosmosModel
```

Sources:
- `scripts/imitation_learning/locomanipulation_sdg/gr00t/requirements.txt:1-20`
- `scripts/imitation_learning/locomanipulation_sdg/gr00t/convert_dataset.py:23-84`
- `scripts/imitation_learning/locomanipulation_sdg/gr00t/policy.py:11-36`
- `scripts/imitation_learning/locomanipulation_sdg/gr00t/rollout_policy.py:103-168`

---

# Page: Experimental Features and Community Contributions

# Experimental Features and Community Contributions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/isaaclab_contrib/docs/CHANGELOG.rst](source/isaaclab_contrib/docs/CHANGELOG.rst)
- [source/isaaclab_contrib/pyproject.toml](source/isaaclab_contrib/pyproject.toml)

</details>



This page provides a high-level overview of experimental packages and community-contributed extensions integrated within Isaac Lab. These components extend core capabilities with advanced physics simulations, novel environment frontends, and specialized robotics assets. This parent page bridges high-level concepts to specific child pages, where detailed documentation and usage instructions reside.

---

## 9.1 isaaclab_experimental and Warp MDP Frontend

The `isaaclab_experimental` package together with `isaaclab_tasks_experimental` introduces research-level experimental features that leverage NVIDIA Warp for environment simulation. Key highlights include:

- A Warp-based environment frontend that implements MDP terms for rewards, terminators, and observations directly in Warp kernels, enabling reduced CPU-GPU synchronization overhead.
- Parity testing of Warp-based terms against the traditional Torch implementations, ensuring numerical and behavioral equivalence while enhancing performance.
- Experimental API designs aiming to explore next-generation MDP workflows within Isaac Lab.

This Warp-first design allows rapid prototyping of physics and control environments tightly integrated with the high-performance Newton backend. For complete details, see the dedicated [isaaclab_experimental and Warp MDP Frontend](#9.1) child page.

Sources:
- [source/isaaclab_contrib/pyproject.toml:1-25]()

---

## 9.2 Community Contributions (isaaclab_contrib)

The `isaaclab_contrib` extension is the primary staging ground for community-driven features and specialized robotics workflows maintained alongside the core Isaac Lab framework [source/isaaclab_contrib/pyproject.toml:10-13]. Its design follows standard package structures, allowing seamless inclusion into Isaac Lab simulations.

Some notable contributions in `isaaclab_contrib` include:

- **Multirotor Assets and Thruster Actions**: Realistic drone models leveraging thrust allocation matrices and dynamic motor controllers that simulate asymmetric rise/fall time constants [source/isaaclab_contrib/docs/CHANGELOG.rst:185-187].
- **Lee and Geometric Drone Controllers**: Control algorithms for multirotor vehicles based on geometric and Lee control theory.
- **TacSL Visuo-Tactile Sensing**: Tactile image rendering sensors implementing the Taxim visuo-tactile sensor model for manipulability and feedback tasks.
- **Solver Coupling and Extensions**: Examples and mechanisms supporting coupling of multiple Newton solvers, including coupled MJWarp-VBD solvers for deformable-rigid interactions [source/isaaclab_contrib/docs/CHANGELOG.rst:20-27].
- **RLinf Extension**: Advanced reinforcement learning integration enabling GR00T native model/processor loading and flexible action mapping [source/isaaclab_contrib/docs/CHANGELOG.rst:118-120].
- **Contribution Guidance**: Documentation and conventions for adding new features and extensions as community contributions.

Below is a diagram illustrating the mapping from natural-language drone concepts to concrete classes in `isaaclab_contrib`:

```mermaid
graph LR
    subgraph "Natural Language Robotics Concepts"
        Drone["Drone / Multirotor Vehicle"]
        Motor["Propeller Motor Dynamics"]
        ControlAllocation["Control Allocation Matrix"]
    end

    subgraph "Code Entities in isaaclab_contrib"
        MultirotorClass["Multirotor"]
        ThrusterActuator["Thruster"]
        AllocationMatrix["Allocation Matrix"]
        ThrustActionCfg["ThrustActionCfg"]
    end

    Drone --> MultirotorClass
    Motor --> ThrusterActuator
    ControlAllocation --> AllocationMatrix

    MultirotorClass -- "utilizes" --> ThrusterActuator
    MultirotorClass -- "applies forces through" --> AllocationMatrix
    ThrustActionCfg -- "configures" --> MultirotorClass
```

Sources:
- [source/isaaclab_contrib/pyproject.toml:1-39]()
- [source/isaaclab_contrib/docs/CHANGELOG.rst:20-120]()

For full technical details and usage, see the [Community Contributions (isaaclab_contrib)](#9.2) child page.

---

## 9.3 Examples and Demo Scripts

Isaac Lab includes numerous example environments, demos, and tutorial scripts that showcase both experimental features and core system functionality, often leveraging community contributions. Key example domains covered include:

- Sensor demonstrations featuring cameras, visuo-tactile sensors, and multimodal feedback.
- Deformables, cables, and implicit MPM physics simulations.
- Multi-asset spawning and procedurally generated terrain.
- Newton viewer demos facilitating lightweight OpenGL visualization of Newton backend scenes.
- Scripts and tutorials for learning workflows, environment configuration, and task composition.
- The integrated documentation demo browser providing a curated interface for demonstrations.

These examples serve both as learning tools and validation for experimental feature sets and community modules.

Sources:
- [source/isaaclab_contrib/docs/CHANGELOG.rst:163-166]()

For pointers to detailed examples and how to run them, see the [Examples and Demo Scripts](#9.3) child page.

---

# Summary Diagram: Experimental and Community Module Relationships in Isaac Lab

```mermaid
graph TD
    subgraph "Isaac Lab Core"
        isaaclab["isaaclab (Core)"]
        newton["isaaclab_newton (Newton Backend)"]
        torchMDP["Torch MDP Terms (isaaclab_tasks)"]
    end

    subgraph "Experimental Package"
        exp["isaaclab_experimental"]
        warpMDP["Warp MDP Terms (isaaclab_tasks_experimental)"]
    end

    subgraph "Community Extensions"
        contrib["isaaclab_contrib"]
        multirotor["Multirotor, Thruster"]
        tacsl["TacSL Sensor"]
        coupling["Solver Coupling"]
        rlinf["RLinf Extension"]
    end

    isaaclab --> newton
    newton --> exp
    isaaclab_tasks["isaaclab_tasks"] --> torchMDP
    newton -- "Warp integration" --> warpMDP
    exp -- "Warp MDP frontend" --> warpMDP
    contrib --> multirotor
    contrib --> tacsl
    contrib --> coupling
    contrib --> rlinf

    warpMDP -. parity test .-> torchMDP
```

Sources:
- [source/isaaclab_contrib/pyproject.toml:1-25]()
- [source/isaaclab_contrib/docs/CHANGELOG.rst:20-120]()

---

# References

- isaaclab_experimental Warp-based MDP frontend and parity testing.
- Community contributions including multirotor assets, controllers, TacSL sensor, solver coupling, and RLinf extension.
- Examples and demos for sensors, deformables, multi-asset, procedural terrain, and Newton visualizer.

For deeper technical details and API references, navigate to the child pages linked herein.

Sources:
- [source/isaaclab_contrib/pyproject.toml:1-39]()
- [source/isaaclab_contrib/docs/CHANGELOG.rst:1-217]()

---

# Page: isaaclab_experimental and Warp MDP Frontend

# isaaclab_experimental and Warp MDP Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/lab/isaaclab.managers.rst](docs/source/api/lab/isaaclab.managers.rst)
- [docs/source/how-to/create_manager_base_env.rst](docs/source/how-to/create_manager_base_env.rst)
- [source/isaaclab/isaaclab/envs/leapp_deployment_env.py](source/isaaclab/isaaclab/envs/leapp_deployment_env.py)
- [source/isaaclab/isaaclab/managers/action_manager.py](source/isaaclab/isaaclab/managers/action_manager.py)
- [source/isaaclab/isaaclab/managers/command_manager.py](source/isaaclab/isaaclab/managers/command_manager.py)
- [source/isaaclab/isaaclab/managers/manager_base.py](source/isaaclab/isaaclab/managers/manager_base.py)
- [source/isaaclab/isaaclab/managers/manager_term_cfg.py](source/isaaclab/isaaclab/managers/manager_term_cfg.py)
- [source/isaaclab/isaaclab/managers/observation_manager.py](source/isaaclab/isaaclab/managers/observation_manager.py)
- [source/isaaclab/isaaclab/managers/scene_entity_cfg.py](source/isaaclab/isaaclab/managers/scene_entity_cfg.py)
- [source/isaaclab/isaaclab/test/utils/actuator_equivalence.py](source/isaaclab/isaaclab/test/utils/actuator_equivalence.py)
- [source/isaaclab/test/managers/test_manager_base.py](source/isaaclab/test/managers/test_manager_base.py)
- [source/isaaclab/test/managers/test_observation_manager.py](source/isaaclab/test/managers/test_observation_manager.py)
- [source/isaaclab/test/managers/test_scene_entity_cfg.py](source/isaaclab/test/managers/test_scene_entity_cfg.py)
- [source/isaaclab_experimental/isaaclab_experimental/envs/direct_rl_env_warp.py](source/isaaclab_experimental/isaaclab_experimental/envs/direct_rl_env_warp.py)
- [source/isaaclab_experimental/isaaclab_experimental/envs/manager_based_env_warp.py](source/isaaclab_experimental/isaaclab_experimental/envs/manager_based_env_warp.py)
- [source/isaaclab_experimental/isaaclab_experimental/envs/mdp/actions/joint_actions.py](source/isaaclab_experimental/isaaclab_experimental/envs/mdp/actions/joint_actions.py)
- [source/isaaclab_experimental/isaaclab_experimental/managers/observation_manager.py](source/isaaclab_experimental/isaaclab_experimental/managers/observation_manager.py)
- [source/isaaclab_experimental/isaaclab_experimental/utils/modifiers/__init__.py](source/isaaclab_experimental/isaaclab_experimental/utils/modifiers/__init__.py)
- [source/isaaclab_experimental/isaaclab_experimental/utils/warp/__init__.py](source/isaaclab_experimental/isaaclab_experimental/utils/warp/__init__.py)
- [source/isaaclab_experimental/isaaclab_experimental/utils/warp/utils.py](source/isaaclab_experimental/isaaclab_experimental/utils/warp/utils.py)

</details>



This page details the **isaaclab_experimental** and **isaaclab_tasks_experimental** packages' contributions to Warp-based environment frontends. It explains the implementation and usage of Warp-native MDP rewards, terminations, and observations alongside parity testing against established torch implementations. The goal of this experimental frontend is to provide GPU-accelerated, CUDA-graph-capturable MDP terms that integrate tightly with Isaac Lab's multi-backend architecture — exploiting Warp to accelerate reward/termination calculations for reinforcement learning environments.

---

## Purpose and Scope

- Present the Warp-based **MDP (Markov Decision Process) frontends** implemented in `isaaclab_experimental` and `isaaclab_tasks_experimental`.
- Understand the design for Warp-native reward, termination, and observation functions that operate directly on Warp-managed data.
- Explain how these Warp kernels replace or parallel existing PyTorch implementations for performance.
- Cover the parity testing infrastructure ensuring output correctness between Warp and torch terms.
- Define key classes and functions, including manager classes and term implementations.
- Illustrate data flow, interaction, and compatibility validation.
- Provide insight into configuration adaptation from stable tasks to Warp frontend.

**Note:** This is an experimental area of the Isaac Lab codebase, reflecting ongoing development targeted at boosting performance and flexibility for robotics RL research.

Sources: `[source/isaaclab_experimental/isaaclab_experimental/envs/manager_based_env_warp.py:6-14]()`, `[source/isaaclab_experimental/isaaclab_experimental/managers/observation_manager.py:6-45]()`

---

## 1. Overview of Warp MDP Frontend in isaaclab_experimental

The Warp MDP frontend reimplements essential MDP constructs (rewards, terminations, observations) using NVIDIA's **Warp** programming model for GPU kernels. This aims to enable ultra-high-performance execution inside CUDA graph captures, minimizing CPU-GPU synchronization overheads for RL training.

### Key features:

- **Warp-compatible function signatures**: All MDP terms follow the pattern  

  ```python
  func(env, out, **params) -> None
  ```
  
  where:
  - `env` is the manager-based environment,
  - `out` is a pre-allocated Warp array to write results,
  - `params` supplies runtime parameters.
  
- **Direct Warp kernels for rewards, terminations, observations**: They access scene data via Warp views bypassing PyTorch tensors and reduce overhead.

- **Caching of command and sensor buffers as zero-copy Warp views** to allow persistent, graph-capturable pointers.

- **Integration with Isaac Lab environment and manager interfaces**, particularly `ManagerBasedRLEnv` variants adapted for Warp.

- **Parity testing framework** validates Warp terms produce outputs close to existing stable PyTorch counterparts, ensuring correctness.

### Package structure:

- `isaaclab_experimental.envs.mdp`: Core Warp MDP terms (rewards, terminations, observations).
- `isaaclab_tasks_experimental.core.*.mdp`: Warp reward implementations specialized for task suites like velocity locomotion.
- `isaaclab_experimental.envs.frontend`: Frontend classes adapting stable task configs for Warp usage.
- `isaaclab_experimental.managers`: Manager definitions supporting Warp MDP terms.
- Tests in `source/isaaclab_experimental/test/envs/mdp` implement parity and capture safety validation.

Sources: `[source/isaaclab_experimental/isaaclab_experimental/managers/observation_manager.py:35-45]()`, `[source/isaaclab_experimental/isaaclab_experimental/envs/manager_based_env_warp.py:61-68]()`

---

## 2. Warp MDP Rewards, Terminations, and Observations

### Diagram 1: Conceptual Architecture to Code Entities

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        WarpEnv["WarpEnvironmentFrontend"]
        WarpObs["WarpObservationManager"]
    end
    subgraph CodeEntitySpace
        EnvWarp["ManagerBasedEnvWarp"]
        ObsManager["ObservationManager"]
    end
    WarpEnv -->|"maps_to"| EnvWarp
    WarpObs -->|"maps_to"| ObsManager
```
Sources: `[source/isaaclab_experimental/isaaclab_experimental/envs/manager_based_env_warp.py:61-68]()`, `[source/isaaclab_experimental/isaaclab_experimental/managers/observation_manager.py:106-115]()`

### 2.1 Reward Terms Implementation

Warp rewards are defined as kernel functions, usually decorated with `@wp.kernel`, which execute on GPU threads to compute per-environment rewards in parallel.

Example:

- `feet_air_time` reward computes a sum over selected foot bodies for air time above a threshold, gated by command magnitude.

```python
@wp.kernel
def _feet_air_time_kernel(
    last_air_time: wp.array(dtype=wp.float32, ndim=2),
    first_contact: wp.array(dtype=wp.float32, ndim=2),
    body_ids: wp.array(dtype=wp.int32),
    cmd_xy: wp.array(dtype=wp.float32, ndim=2),
    threshold: float,
    out: wp.array(dtype=wp.float32),
):
    i = wp.tid()
    s = 0.0
    for k in range(body_ids.shape[0]):
        b = body_ids[k]
        s += (last_air_time[i, b] - threshold) * first_contact[i, b]
    cmd_norm = wp.sqrt(cmd_xy[i,0]*cmd_xy[i,0] + cmd_xy[i,1]*cmd_xy[i,1])
    out[i] = wp.where(cmd_norm > 0.1, s, 0.0)
```

- The host-facing function caches command buffers as Warp arrays on first call and launches kernel with environment parallelism.

There are variants such as `feet_air_time_positive_biped` and `feet_air_time_variance` penalizing variance of foot air/contact time for balanced gait.

Similar Warp kernels exist for rewards related to linear/angular velocity tracking, foot sliding, and joint deviations.

Sources: `[source/isaaclab_experimental/isaaclab_experimental/managers/observation_manager.py:72-85]()`

### 2.2 Termination Terms Implementation

Warp terminations follow a similar pattern but output boolean arrays indicating which environments ended.

Example: 

- `pose_command_success` termination flags when an articulated body meets position and/or orientation goal thresholds from a cached command.

```python
@wp.kernel
def _pose_command_success_kernel(...):
    ...
    success = True
    if check_position:
        ...
        success = success and (position_error < threshold)
    if check_orientation:
        ...
        success = success and (orientation_error < threshold)
    out[i] = success
    # Mark success sticky buffer for replay.
    if success:
        succeeded[i] = True
```

- Managed by a specialized `pose_command_success` class that resolves parameters and zero-copy Warp command buffers, enabling efficient graph capture.

- Timeout terminations are implemented inside `_time_out_kernel` checking episode lengths against max allowed with operation on Warp arrays.

Sources: `[source/isaaclab_experimental/isaaclab_experimental/envs/manager_based_env_warp.py:150-162]()`

### 2.3 Observation Terms Implementation

Observations provide environment state snapshots in Warp arrays, suitable for agent input.

- Implemented as Warp kernels such as `_base_lin_vel_kernel` that extract root linear velocity or joint states.
- Tensor processors, clipping, and scaling are handled in place via specialized Warp kernels such as `_apply_clip` and `_apply_scale` `[source/isaaclab_experimental/isaaclab_experimental/managers/observation_manager.py:72-85]()`.

Sources: `[source/isaaclab_experimental/isaaclab_experimental/managers/observation_manager.py:72-105]()`

---

## 3. Manager-Based Warp Environment and Frontend Adapters

### 3.1 ManagerBasedRLEnvWarp Frontend

The Warp MDP frontend creates a Warp-native environment class `ManagerBasedEnvWarp` (and corresponding RL variants) that:

- Inherits from or mirrors the stable environment base classes (`ManagerBasedEnv`, `DirectRLEnv`) `[source/isaaclab_experimental/isaaclab_experimental/envs/manager_based_env_warp.py:61-68]`, `[source/isaaclab_experimental/isaaclab_experimental/envs/direct_rl_env_warp.py:73-88]()`.
- Initializes per-environment Warp RNG states via `initialize_rng_state` kernels `[source/isaaclab_experimental/isaaclab_experimental/envs/manager_based_env_warp.py:50-60]()`.
- Adapts task MDP term configurations to point to Warp functions and kernels.

Sources: `[source/isaaclab_experimental/isaaclab_experimental/envs/manager_based_env_warp.py:61-166]()`, `[source/isaaclab_experimental/isaaclab_experimental/envs/direct_rl_env_warp.py:73-175]()`

---

## 4. Parity Testing: Ensuring Warp and Torch Outputs Match

A critical reliability strategy is **parity testing**, where Warp implementations are repeatedly verified against their stable PyTorch counterparts for behavioral equivalence within tolerances.

### 4.1 Testing Utilities and Fixtures

- Helper classes mock articulations, scenes, commands, and sensor data as both warp arrays and torch tensors.
- Functions run Warp kernels and convert outputs back to torch tensors for comparison against reference torch implementations.

Sources: `[source/isaaclab_experimental/isaaclab_experimental/utils/torch_utils.py]()` (implied)

---

## 5. Data Flow and Key Components

### Diagram 2: Runtime Execution and Kernel Dispatch

```mermaid
graph TD
    subgraph EnvironmentExecution
        Env[ManagerBasedEnvWarp] --> Scene[InteractiveSceneWarp]
        Scene --> WarpBuffer["wp.array (Device Storage)"]
    end
    subgraph ManagerProcessing
        Env --> ObsMgr[ObservationManager]
        ObsMgr --> Kernel["_apply_clip / _apply_scale"]
    end
    Kernel --> WarpBuffer
```
Sources: `[source/isaaclab_experimental/isaaclab_experimental/envs/manager_based_env_warp.py:150-162]`, `[source/isaaclab_experimental/isaaclab_experimental/managers/observation_manager.py:72-85]()`

---

## 6. Summary of Key Classes and Functions

| Entity                              | Role/Responsibility                                                                                     | Location                                             |
|-----------------------------------|------------------------------------------------------------------------------------------------------|------------------------------------------------------|
| `ManagerBasedEnvWarp`            | Warp-native base environment class, replaces term functions with Warp kernels                        | `isaaclab_experimental.envs.manager_based_env_warp.py` |
| `DirectRLEnvWarp`                | Direct-workflow Warp RL environment class                                                             | `isaaclab_experimental.envs.direct_rl_env_warp.py`   |
| Observation Manager               | Warp-based observation manager supporting in-place clip/scale kernels                                 | `isaaclab_experimental.managers.observation_manager.py` |
| Reward kernels (e.g. `_feet_air_time_kernel`) | Warp kernels calculating reward components per environment in parallel                        | `isaaclab_tasks_experimental/core/velocity/mdp/rewards.py` |

Sources: `[source/isaaclab_experimental/isaaclab_experimental/envs/manager_based_env_warp.py:61-68]()`, `[source/isaaclab_experimental/isaaclab_experimental/managers/observation_manager.py:106-115]()`

---

## 7. Compatibility and Task Adaptation

- Warp MDP frontends dynamically adapt existing stable manager tasks by scanning their reward, termination, and observation terms.
- Tasks outside supported subsets raise exceptions upon adaptation, preventing silent failures.

Sources: `[source/isaaclab_experimental/isaaclab_experimental/envs/manager_based_env_warp.py:90-100]()`

---

## 8. Additional Notes on Performance and Capture Safety

- Warp kernels are designed with CUDA graph capture safety in mind.
- Graph capture ensures that kernel launches and pointer values are recorded and replayed efficiently, avoiding Python-side synchronization costs at runtime.

Sources: `[source/isaaclab_experimental/isaaclab_experimental/envs/direct_rl_env_warp.py:38-52]()`

---

# References and Sources

- Warp manager-based environment: `source/isaaclab_experimental/isaaclab_experimental/envs/manager_based_env_warp.py:1-166`
- Warp direct RL environment: `source/isaaclab_experimental/isaaclab_experimental/envs/direct_rl_env_warp.py:1-175`
- Warp observation manager: `source/isaaclab_experimental/isaaclab_experimental/managers/observation_manager.py:1-131`

---

# Page: Community Contributions (isaaclab_contrib)

# Community Contributions (isaaclab_contrib)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/refs.bib](docs/source/_static/refs.bib)
- [docs/source/api/index.rst](docs/source/api/index.rst)
- [scripts/tools/check_instanceable.py](scripts/tools/check_instanceable.py)
- [source/isaaclab/isaaclab/sensors/ray_caster/base_ray_caster.py](source/isaaclab/isaaclab/sensors/ray_caster/base_ray_caster.py)
- [source/isaaclab/isaaclab/utils/warp/ops.py](source/isaaclab/isaaclab/utils/warp/ops.py)
- [source/isaaclab/test/sensors/test_multi_mesh_ray_caster.py](source/isaaclab/test/sensors/test_multi_mesh_ray_caster.py)
- [source/isaaclab/test/sensors/test_ray_caster_integration.py](source/isaaclab/test/sensors/test_ray_caster_integration.py)
- [source/isaaclab_assets/isaaclab_assets/robots/arl_robot_1.py](source/isaaclab_assets/isaaclab_assets/robots/arl_robot_1.py)
- [source/isaaclab_contrib/docs/CHANGELOG.rst](source/isaaclab_contrib/docs/CHANGELOG.rst)
- [source/isaaclab_contrib/docs/README.md](source/isaaclab_contrib/docs/README.md)
- [source/isaaclab_contrib/isaaclab_contrib/__init__.py](source/isaaclab_contrib/isaaclab_contrib/__init__.py)
- [source/isaaclab_contrib/isaaclab_contrib/actuators/__init__.py](source/isaaclab_contrib/isaaclab_contrib/actuators/__init__.py)
- [source/isaaclab_contrib/isaaclab_contrib/assets/__init__.py](source/isaaclab_contrib/isaaclab_contrib/assets/__init__.py)
- [source/isaaclab_contrib/isaaclab_contrib/assets/multirotor/__init__.py](source/isaaclab_contrib/isaaclab_contrib/assets/multirotor/__init__.py)
- [source/isaaclab_contrib/isaaclab_contrib/assets/multirotor/multirotor_cfg.py](source/isaaclab_contrib/isaaclab_contrib/assets/multirotor/multirotor_cfg.py)
- [source/isaaclab_contrib/isaaclab_contrib/assets/multirotor/multirotor_data.py](source/isaaclab_contrib/isaaclab_contrib/assets/multirotor/multirotor_data.py)
- [source/isaaclab_contrib/isaaclab_contrib/mdp/__init__.py](source/isaaclab_contrib/isaaclab_contrib/mdp/__init__.py)
- [source/isaaclab_contrib/isaaclab_contrib/mdp/actions/__init__.py](source/isaaclab_contrib/isaaclab_contrib/mdp/actions/__init__.py)
- [source/isaaclab_contrib/isaaclab_contrib/mdp/actions/thrust_actions.py](source/isaaclab_contrib/isaaclab_contrib/mdp/actions/thrust_actions.py)
- [source/isaaclab_contrib/isaaclab_contrib/mdp/actions/thrust_actions_cfg.py](source/isaaclab_contrib/isaaclab_contrib/mdp/actions/thrust_actions_cfg.py)
- [source/isaaclab_contrib/isaaclab_contrib/sensors/tacsl_sensor/visuotactile_sensor.py](source/isaaclab_contrib/isaaclab_contrib/sensors/tacsl_sensor/visuotactile_sensor.py)
- [source/isaaclab_contrib/pyproject.toml](source/isaaclab_contrib/pyproject.toml)

</details>



The `isaaclab_contrib` extension serves as an incubator for experimental and specialized features contributed by the community [source/isaaclab_contrib/docs/README.md:7-12](). It extends the core framework with specialized robot types, actuator models, sensors, solver coupling, extended reinforcement learning, and other multi-backend-compatible components not yet part of the main `isaaclab` package but maintained and supported by the community [source/isaaclab_contrib/docs/README.md:1-4]().

---

## System Architecture

The extension follows the standard Isaac Lab package structure, organizing contributions into sub-modules reflecting core framework functionality [source/isaaclab_contrib/docs/README.md:33-36]():

| Sub-Module           | Description                                                     |
|---------------------|-----------------------------------------------------------------|
| `actuators/`         | Contributed low-level actuator models (e.g. motor/thruster).    |
| `assets/`            | Specialized articulated asset classes (e.g. multirotors).        |
| `controllers/`       | Geometric and Lee-based drone controllers.                      |
| `coupling/`          | Solver coupling utilities for Newton and ADMM coupled solvers [source/isaaclab_contrib/docs/CHANGELOG.rst:40-70](). |
| `mdp/`               | MDP components like RL action terms for thrust control.        |
| `rl/`                | Reinforcement learning extensions, including RLinf model support [source/isaaclab_contrib/docs/CHANGELOG.rst:20-40]().|
| `sensors/`           | Scientific sensors including TacSL visuo-tactile sensor [source/isaaclab_contrib/docs/README.md:26-31](). |
| `utils/`             | Utility functionality for contributed components.               |

### Sub-Module to Code Entity Mapping

```mermaid
graph TD
    subgraph "isaaclab_contrib Namespace"
        MR["Multirotor (Asset)"] --> MR_CFG["MultirotorCfg"]
        MR --> MR_DATA["MultirotorData"]
        
        TH["Thruster (Actuator)"] --> TH_CFG["ThrusterCfg"]
        
        TA["ThrustAction (MDP Action)"] --> TA_CFG["ThrustActionCfg"]
        
        VT["VisuoTactileSensor (Sensor)"] --> VT_CFG["VisuoTactileSensorCfg"]
        
        DC["Drone Controllers"] --> DC_Lee["LeeDroneController"]
        DC --> DC_Geo["GeometricDroneController"]

        CP["Solver Coupling"] --> CP_Solver["CouplerSolver"]
        CP --> CP_ADMM["CouplerAdmmCfg"]

        RL["RL Extensions"] --> RL_RLINF["RLinfEnvFactory"]
    end

    subgraph "Primary File Paths"
        MR_PATH["source/isaaclab_contrib/isaaclab_contrib/assets/multirotor/multirotor_cfg.py"]
        TH_PATH["source/isaaclab_contrib/isaaclab_contrib/actuators/thruster_cfg.py"]
        TA_PATH["source/isaaclab_contrib/isaaclab_contrib/mdp/actions/thrust_actions_cfg.py"]
        VT_PATH["source/isaaclab_contrib/isaaclab_contrib/sensors/tacsl_sensor/visuotactile_sensor.py"]
        DC_PATH["source/isaaclab_contrib/isaaclab_contrib/controllers/"]
        CP_PATH["source/isaaclab_contrib/isaaclab_contrib/coupling/"]
        RL_PATH["source/isaaclab_contrib/isaaclab_contrib/rl/"]
    end

    MR_CFG --- MR_PATH
    TH_CFG --- TH_PATH
    TA_CFG --- TA_PATH
    VT_CFG --- VT_PATH
    DC_Lee --- DC_PATH
    DC_Geo --- DC_PATH
    CP_Solver --- CP_PATH
    CP_ADMM --- CP_PATH
    RL_RLINF --- RL_PATH
```

**Sources:** [source/isaaclab_contrib/docs/README.md:33-49](), [source/isaaclab_contrib/isaaclab_contrib/mdp/actions/thrust_actions.py:30-170]()

---

## Multirotor Systems (Assets, Actuators, MDP)

The `isaaclab_contrib` extension provides comprehensive support for multirotor vehicles (quadcopters, hexacopters, octocopters, etc.) via specialized assets, actuators, and reinforcement learning action terms [source/isaaclab_contrib/docs/README.md:16-24]().

### Multirotor Asset

- The `Multirotor` class extends the base `Articulation` asset to represent multirotor vehicles controlled by multiple thruster actuators [source/isaaclab_contrib/docs/README.md:77-81]().
- It manages an allocation matrix (6xN) that maps individual thruster forces into a 6D wrench (forces and torques) applied to the multirotor's base link [source/isaaclab_contrib/docs/README.md:167-180]().
- Thruster states such as applied thrust, computed thrust, and target values are stored and tracked in `MultirotorData` (an extension of `ArticulationData`) [source/isaaclab_contrib/docs/README.md:81]().

### Thruster Actuator

- The `Thruster` actuator simulates motor/thruster behavior with realistic asymmetric rise and fall time constants to model motor winding-up and spin-down dynamics [source/isaaclab_contrib/docs/README.md:85-90]().
- Thrust limits can be configured to enforce safe minimum and maximum thrust values [source/isaaclab_contrib/docs/README.md:109-114]().

### Thrust Action Term (MDP)

- The `ThrustAction` class implements an action term designed for multirotor control, converting normalized actions into thrust commands with optional scaling, offset (hover thrust stabilization), and clipping [source/isaaclab_contrib/docs/README.md:93-98]().
- It supports regex-based selection of thrusters to flexibly target subsets of the thruster array.

### Data Flow: From Actions to Physics Forces

```mermaid
sequenceDiagram
    participant RL as RL Policy / Script
    participant ThAct as ThrustAction (ActionTerm)
    participant Thr as Thruster (Actuator)
    participant MR as Multirotor (Asset)
    participant Sim as Simulation backend (PhysX/Newton)

    RL->>ThAct: Provide normalized thrust actions
    ThAct->>Thr: Preprocess actions (scale, offset, clip)
    Thr->>MR: Compute computed_thrust with asymmetric dynamics
    MR->>Sim: Apply wrench = allocation_matrix @ computed_thrust
    Sim->>Physics: Simulate forces on multirotor base link
```

This flow illustrates how high-level policy commands propagate through the `ThrustAction` preprocessing, actuator dynamics, and multirotor asset force application into physics-level wrench forces applied each simulation step.

### Example Usage: Creating a Multirotor and Thruster Config

```python
import isaaclab.sim as sim_utils
from isaaclab_contrib.assets import MultirotorCfg
from isaaclab_contrib.actuators import ThrusterCfg

thruster_cfg = ThrusterCfg(
    thruster_names_expr=["rotor_[0-3]"],
    thrust_range=(0.0, 10.0),
    rise_time_constant=0.12,
    fall_time_constant=0.25,
)

multirotor_cfg = MultirotorCfg(
    prim_path="/World/envs/env_.*/Quadcopter",
    spawn=sim_utils.UsdFileCfg(usd_path="path/to/quadcopter.usd"),
    init_state=MultirotorCfg.InitialStateCfg(
        pos=(0.0, 0.0, 1.0),
        rps={".*": 110.0},  # hover speed for all thrusters
    ),
    actuators={"thrusters": thruster_cfg},
    allocation_matrix=[
        [1.0, 1.0, 1.0, 1.0],       # vertical thrust
        [0.0, 0.0, 0.0, 0.0],       # lateral X force
        [0.0, 0.0, 0.0, 0.0],       # lateral Y force
        [0.0, 0.13, 0.0, -0.13],    # roll torque
        [-0.13, 0.0, 0.13, 0.0],    # pitch torque
        [0.01, -0.01, 0.01, -0.01]  # yaw torque
    ],
    rotor_directions=[1, -1, 1, -1]
)
```
**Sources:**  
- Multirotor asset and data: [source/isaaclab_contrib/docs/README.md:77-81]()  
- Thruster actuator: [source/isaaclab_contrib/docs/README.md:85-90](), [source/isaaclab_contrib/docs/README.md:109-114]()  
- ThrustAction: [source/isaaclab_contrib/docs/README.md:93-98]()  
- Usage sample: [source/isaaclab_contrib/docs/README.md:103-138]()

---

## Lee and Geometric Drone Controllers

The extension provides contributed controllers for drone assets implementing classical Lee and Geometric control laws, supporting 6-DOF pose tracking with thrust and torque commands.

- These controllers encapsulate nonlinear feedback control using geometric methods on $SO(3)$ to compute motor thrust commands from pose and velocity errors.
- The implementations integrate with the multirotor assets to control the vehicle state in simulation.

### Code Location

- `isaaclab_contrib/controllers/lee_drone_controller.py` (Lee controller implementation)
- `isaaclab_contrib/controllers/geometric_drone_controller.py` (Geometric controller implementation)

**Sources:**  
- Inferred from extension namespace and module layout in [source/isaaclab_contrib/docs/README.md:33-49]()

---

## TacSL Visuo-Tactile Sensor

The `isaaclab_contrib` extension includes a state-of-the-art visuo-tactile sensor based on the TacSL model developed by Akinola et al., 2025 [source/isaaclab_contrib/docs/README.md:26-31]().

### Sensor Features

- Provides camera-like tactile sensing by rendering depth images of contact surfaces [source/isaaclab_contrib/isaaclab_contrib/sensors/tacsl_sensor/visuotactile_sensor.py:39-55]().
- Supports force-field tactile sensing by computing penalty-based normal and shear contact forces using Signed Distance Field (SDF) queries [source/isaaclab_contrib/isaaclab_contrib/sensors/tacsl_sensor/visuotactile_sensor.py:43-55]().
- GPU-accelerated using Isaac Lab's physics simulation context and Warp kernels.
- Configured via `VisuoTactileSensorCfg` with options for enabling camera or force-field tactile modalities [source/isaaclab_contrib/isaaclab_contrib/sensors/tacsl_sensor/visuotactile_sensor.py:68-85]().
- Integrates with Isaac Lab's sensor base and simulation context for seamless data updating and retrieval [source/isaaclab_contrib/isaaclab_contrib/sensors/tacsl_sensor/visuotactile_sensor.py:38-189]().

### Data and Visualization

- Provides high-fidelity RGB tactile images for vision-based policies.
- Also outputs tactile contact force vectors per contact point.
- Supports debug visualization with markers and callbacks for sensor state inspection.

**Sources:**  
[source/isaaclab_contrib/isaaclab_contrib/sensors/tacsl_sensor/visuotactile_sensor.py:38-189](), [source/isaaclab_contrib/docs/README.md:26-31]()

---

## Solver Coupling and Custom Coupling Examples

The extension contains a coupling framework to compose and manage coupled solvers inside the Newton physics backend [source/isaaclab_contrib/docs/CHANGELOG.rst:20-35]().

- Implements solvers like `CouplerSolver` and configuration classes like `CouplerAdmmCfg` for configuring ADMM-based solver coupling [source/isaaclab_contrib/docs/CHANGELOG.rst:21-34]().
- Provides custom coupling integration via modules such as `coupled_mjwarp_vbd_solver` in the sub-package `custom_coupling` [source/isaaclab_contrib/docs/CHANGELOG.rst:21-27]().
- Supports CUDA graph capture for coupled solvers and enables complex simulations involving deformables and rigid bodies [source/isaaclab_contrib/docs/CHANGELOG.rst:182-189]().
- Includes enhancements to buffer sizing and reaction forces constraining particle contacts [source/isaaclab_contrib/docs/CHANGELOG.rst:143-148]().

**Sources:**  
[source/isaaclab_contrib/docs/CHANGELOG.rst:20-190]()

---

## RLinf Extension and Reinforcement Learning Contributions

The extension adds to the Isaac Lab reinforcement learning ecosystem with:

- Native support for RLinf models including GR00T N1.7, featuring configurable language and action mapping for observation and action conversion [source/isaaclab_contrib/docs/CHANGELOG.rst:117-120]().
- A factory to launch Isaac Lab RL environments without starting Isaac Sim, enabling lightweight, kitless training workflows [source/isaaclab_contrib/docs/CHANGELOG.rst:157-159]().

These contributions enhance the standard RL frameworks like SkRL, TorchRL, and SB3 to support multi-modal robotic environments with advanced sensor and actuator integrations.

**Sources:**  
[source/isaaclab_contrib/docs/CHANGELOG.rst:112-160]()

---

## Contribution Guidelines and Best Practices

The `isaaclab_contrib` extension is structured to incubate and rapidly integrate externally contributed features with the following best practices:

- Use `@configclass` decorators on all new configuration data classes to ensure consistent serialization and Hydra integration.
- Follow the naming conventions and organization into logical sub-folders: assets, actuators, sensors, mdp, controllers, etc. [source/isaaclab_contrib/docs/README.md:33-49]().
- Register new sensor, actuator, and action terms with Isaac Lab via the shared manager systems for seamless environment integration.
- Utilize Isaac Lab standard simulation context and physics backend abstractions for multi-backend compatibility.
- Write comprehensive documentation and unit tests as shown in existing contrib sensors and actuators [source/isaaclab_contrib/isaaclab_contrib/sensors/tacsl_sensor/visuotactile_sensor.py:85-130]().

### New Asset or Actuator Addition Workflow

```mermaid
flowchart TD
    A["Define ConfigClass"] --> B["Implement Class Subclassing Asset/ActuatorBase"]
    B --> C["Integrate with Isaac Lab SimulationContext"]
    C --> D["Register with Manager/Environment"]
    D --> E["Write Unit Tests and Documentation"]
    E --> F["Submit PR for Review"]
```

### Recommended Testing Strategy

- Run unit tests with simulation contexts on CPU and GPU devices.
- Validate sensor data correctness and visualizer outputs.
- Verify performance and memory behavior in multi-environment batched simulations.

---

# Summary

The `isaaclab_contrib` extension provides vital community-contributed features to Isaac Lab, enabling easy experimentation and integration of advanced robotic assets like multirotors with thruster actuators, novel sensor modalities like TacSL tactile sensing, geometric drone controllers, solver coupling frameworks, and enhanced RL integration including RLinf support [source/isaaclab_contrib/docs/README.md:1-12]().

Users and developers should utilize `isaaclab_contrib` as a staging ground for specialized robotics components and contribute back to grow and stabilize these components for eventual main Isaac Lab inclusion [source/isaaclab_contrib/docs/README.md:7-12]().

---

**Overall Architecture Overview**

```mermaid
graph TD
    RLinf["RLinf Extension"] --> RL["Reinforcement Learning MDP"]
    Coupling["Solver Coupling"] --> Newton["Newton Physics Backend"]
    
    Sensors["TacSL Visuo-Tactile Sensor"] --> SensorsBase["SensorBase (Isaac Lab)"]
    SensorsBase --> SimCtx["SimulationContext"]

    MultiRotorAsset["Multirotor Asset"] --> ThrusterActuator["Thruster Actuator"]
    ThrusterActuator --> Physics["PhysX/Newton Solver"]
    
    DroneCtrls["Lee/Geometric Drone Controllers"] --> MultiRotorAsset

    RL --> MultiRotorAsset
    RL --> SensorsBase
    
    subgraph IsaacLabContrib
        MultiRotorAsset
        ThrusterActuator
        DroneCtrls
        Sensors
        Coupling
        RLinf
    end

    IsaacLabCore["isaaclab Core Framework"] --> IsaacLabContrib
    IsaacLabContrib --> SimCtx 
```

**Sources:** Aggregated from [source/isaaclab_contrib/docs/README.md:1-509](), [source/isaaclab_contrib/docs/CHANGELOG.rst:1-217](), and [source/isaaclab_contrib/isaaclab_contrib/sensors/tacsl_sensor/visuotactile_sensor.py:38-189]().

---

# Page: Examples and Demo Scripts

# Examples and Demo Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/examples/tablecloth_h2.jpg](docs/source/_static/examples/tablecloth_h2.jpg)
- [docs/source/_static/tutorials/tutorial_policy_inference_in_usd.jpg](docs/source/_static/tutorials/tutorial_policy_inference_in_usd.jpg)
- [docs/source/concepts/using_mpm.rst](docs/source/concepts/using_mpm.rst)
- [docs/source/how-to/mpm_tutorials.rst](docs/source/how-to/mpm_tutorials.rst)
- [docs/source/isaaclab/demos.rst](docs/source/isaaclab/demos.rst)
- [examples/_rizon_sharpa_teapot_coupler.py](examples/_rizon_sharpa_teapot_coupler.py)
- [examples/demos/sonic.py](examples/demos/sonic.py)
- [examples/demos/teapot_fill.py](examples/demos/teapot_fill.py)
- [examples/g1_terrain.py](examples/g1_terrain.py)
- [examples/haply_teleoperation.py](examples/haply_teleoperation.py)
- [examples/rizon_sharpa_teapot.py](examples/rizon_sharpa_teapot.py)
- [examples/tablecloth.py](examples/tablecloth.py)
- [scripts/tutorials/03_envs/create_cartpole_base_env.py](scripts/tutorials/03_envs/create_cartpole_base_env.py)
- [scripts/tutorials/03_envs/create_cube_base_env.py](scripts/tutorials/03_envs/create_cube_base_env.py)
- [scripts/tutorials/03_envs/create_quadruped_base_env.py](scripts/tutorials/03_envs/create_quadruped_base_env.py)
- [scripts/tutorials/03_envs/policy_inference_in_usd.py](scripts/tutorials/03_envs/policy_inference_in_usd.py)
- [scripts/tutorials/03_envs/run_cartpole_rl_env.py](scripts/tutorials/03_envs/run_cartpole_rl_env.py)
- [scripts/tutorials/05_controllers/run_diff_ik.py](scripts/tutorials/05_controllers/run_diff_ik.py)
- [scripts/tutorials/05_controllers/run_osc.py](scripts/tutorials/05_controllers/run_osc.py)
- [source/isaaclab/isaaclab/app/loading_screen.py](source/isaaclab/isaaclab/app/loading_screen.py)
- [source/isaaclab/isaaclab/programs.py](source/isaaclab/isaaclab/programs.py)
- [source/isaaclab/test/app/standalone_script_cases.py](source/isaaclab/test/app/standalone_script_cases.py)
- [source/isaaclab/test/app/test_loading_screen.py](source/isaaclab/test/app/test_loading_screen.py)
- [source/isaaclab/test/app/test_standalone_scripts.py](source/isaaclab/test/app/test_standalone_scripts.py)
- [source/isaaclab/test/controllers/test_differential_ik.py](source/isaaclab/test/controllers/test_differential_ik.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/g1_terrain/terrain_env.py](source/isaaclab_tasks/isaaclab_tasks/contrib/g1_terrain/terrain_env.py)
- [source/isaaclab_visualizers/isaaclab_visualizers/newton/particle_surface.py](source/isaaclab_visualizers/isaaclab_visualizers/newton/particle_surface.py)

</details>



This page surveys the key examples and demo scripts shipped with Isaac Lab, located in the `examples/` and `scripts/tutorials/` directories. These scripts serve multiple purposes: cataloging packaged programs via `isaaclab.programs`, demonstrating sensor usage, illustrating deformables, cables, and implicit MPM solvers with coupled rigid bodies, managing multi-asset spawning, rendering reusable visualization markers, generating procedural terrain, and validating robust standalone execution through automated test matrices.

---

## 1. Directory Structure and Program Catalog

Isaac Lab organizes examples and demos under structured directories, managed programmatically by `isaaclab.programs` [source/isaaclab/isaaclab/programs.py:6-191]():

- `examples/`
  - `demos/` — curated polished showcases (e.g., `zoo.py`, `teapot_fill.py`, `snowball_smash.py`, `rizon_sharpa_coffee.py`) highlighting end-to-end features.
  - `mpm/`, `sensors/` — specialized component examples such as `newton_mpm_granular.py` [source/isaaclab/test/app/test_standalone_scripts.py:120-120]() and multi-mesh raycasters [source/isaaclab/test/app/test_standalone_scripts.py:62-66]().
- `scripts/tutorials/` — step-by-step instructional scripts covering sensors, environments, controllers, and MPM parameters [source/isaaclab/test/app/standalone_script_cases.py:30-30]().

The `DEMOS` and `EXAMPLES` tuples in `isaaclab.programs` map CLI program names (like `teapot-fill`, `cables`, `deformables`, `tablecloth`) to their relative file paths and runtime requirements [source/isaaclab/isaaclab/programs.py:84-191]().

Sources: [source/isaaclab/isaaclab/programs.py:6-191](), [source/isaaclab/test/app/standalone_script_cases.py:25-36]()

---

## 2. Sensors Demos

Sensor tutorials and examples exercise ray casting and camera capture pipelines across supported rendering backends.

### 2.1 Camera Sensor Demo

The camera tutorial demonstrates defining camera sensors using `CameraCfg`, attaching them to prims in the USD stage, configuring data output (RGB, depth, segmentation, normals), and unprojecting depth buffers into world-space 3D point clouds via PyTorch utilities.

#### Key classes and functions:
- `CameraCfg` — configures sensor resolution, rendering frequency, and output render variables [scripts/tutorials/04_sensors/run_usd_camera.py:87-108]()
- `instantiate` — constructs scene and sensors from configuration [scripts/tutorials/04_sensors/run_usd_camera.py:110-112]()
- `VisualizationMarkers` — renders unprojected point clouds in the active viewport.

Sources: [scripts/tutorials/04_sensors/run_usd_camera.py:21-188]()

### 2.2 Ray Caster Demos

Ray casters specialize in distance and collision sensing. Scripts such as `multi_mesh_raycaster.py` and `newton_raycast.py` exercise ray casting APIs across PhysX and Newton backends, streaming intersection reports and distance profiles [source/isaaclab/test/app/test_standalone_scripts.py:62-71]().

Sources: [source/isaaclab/test/app/test_standalone_scripts.py:62-71]()

---

## 3. Deformables, Cables, MPM, and Coupled Solver Demos

Isaac Lab features advanced solvers for soft bodies, cables, and implicit Material Point Method (MPM) simulations [docs/source/concepts/using_mpm.rst:3-10]().

### 3.1 Implicit MPM and Teapot Fill Demo

The `teapot_fill.py` demo models water pouring from a Utah teapot using Newton's implicit MPM solver [examples/demos/teapot_fill.py:6-19](). Because the teapot is a hollow double-walled shell, fluid particles are seeded directly inside its enclosed cavity using cavity sampling rather than surface winding numbers [examples/demos/teapot_fill.py:6-9]().

- `MPMSolverCfg` — governs solver-wide particle and grid settings [docs/source/concepts/using_mpm.rst:160-164]().
- `MPMObjectCfg` — defines particle assets using grid or explicit point spawners (`MPMGridCfg`, `MPMPointsCfg`) [docs/source/concepts/using_mpm.rst:147-156]().
- Fluid visualization supports raw particles, reconstructed surface meshes (`ParticleSurfaceRenderer`), or both [examples/demos/teapot_fill.py:121-125]().

### 3.2 Two-Way Coupling and Tablecloth Pulls

Coupled simulations utilize `isaaclab_contrib.coupling` to link rigid-body articulations (such as MJWarp robots or objects) with MPM particles or VBD soft bodies [docs/source/concepts/using_mpm.rst:120-139](). For instance, `tablecloth.py` simulates contact-driven bimanual humanoid tablecloth pulls using Newton VBD for cloths and tableware, combined with GPU Newton IK inside the physics CUDA graph [examples/tablecloth.py:6-16]().

Sources: [docs/source/concepts/using_mpm.rst:1-173](), [examples/demos/teapot_fill.py:6-188](), [examples/tablecloth.py:6-181](), [examples/rizon_sharpa_teapot.py:6-20]()

---

## 4. Multi-Asset Spawning and Heterogeneous Scenes

Multi-asset spawning enables batching multiple distinct rigid objects via `RigidObjectCollectionCfg` or declaring multiple variant geometries, materials, and articulations for a single spawn point using `MultiAssetSpawnerCfg` and `MultiUsdFileCfg` [source/isaaclab/isaaclab/programs.py:134-191]().

- Cloner subsystems assign variants across cloned environments.
- PhysX supports heterogeneous variants across environments, whereas Newton requires uniform topology layouts across cloned worlds.

Sources: [source/isaaclab/isaaclab/programs.py:134-191]()

---

## 5. Standalone Script Supervision and Test Infrastructure

The test suite validates the robustness of packaged programs and standalone tutorial scripts through automated supervision [source/isaaclab/test/app/test_standalone_scripts.py:6-20]().

- `standalone_script_cases.py` manages script discovery, CLI argument injection, backend matrices, and readiness pattern detection [source/isaaclab/test/app/standalone_script_cases.py:25-44]().
- Scripts either execute a finite number of steps via `--max_steps` or signal readiness (`Setup complete`) for soak testing [source/isaaclab/test/app/test_standalone_scripts.py:9-10]().
- Permutations across visualizers (`kit`, `newton_gl`, `newton_rtx`, `rerun`, `viser`) and physics backends are verified automatically [source/isaaclab/test/app/standalone_script_cases.py:37-38]().

Sources: [source/isaaclab/test/app/standalone_script_cases.py:6-187](), [source/isaaclab/test/app/test_standalone_scripts.py:6-168]()

---

## 6. Relationships Between Natural Language Demos and Code Entities

### Diagram 1: Program Catalog Mapping to Code Entities

```mermaid
graph TD
    ProgramCatalog["ProgramCatalog"] --> Demos["isaaclab.programs.DEMOS"]
    ProgramCatalog --> Examples["isaaclab.programs.EXAMPLES"]

    Demos --> TeapotFill["teapot_fill.py examples/demos/teapot_fill.py"]
    Demos --> SnowballSmash["snowball_smash.py examples/demos/snowball_smash.py"]
    
    Examples --> Cables["cables.py examples/cables.py"]
    Examples --> Deformables["deformables.py examples/deformables.py"]
    Examples --> Tablecloth["tablecloth.py examples/tablecloth.py"]

    TeapotFill --> MPMSolver["MPMSolverCfg isaaclab_newton.physics"]
    Tablecloth --> VBDModule["VBDSolverCfg isaaclab_newton.physics"]
```

Sources: [source/isaaclab/isaaclab/programs.py:84-191]()

### Diagram 2: MPM Simulation and Coupling Architecture

```mermaid
graph TB
    subgraph SceneConfiguration ["Scene Configuration"]
        MPMCfg["MPMObjectCfg isaaclab_newton.assets"]
        GridCfg["MPMGridCfg isaaclab_newton.sim.spawners.mpm"]
        PointsCfg["MPMPointsCfg isaaclab_newton.sim.spawners.mpm"]
    end

    subgraph SimulationExecution ["Execution and Coupling"]
        Solver["MPMSolverCfg isaaclab_newton.physics"]
        Coupler["CouplerProxyCfg isaaclab_contrib.coupling"]
        Renderer["ParticleSurfaceRenderer isaaclab_visualizers.newton"]
    end

    MPMCfg --> GridCfg
    MPMCfg --> PointsCfg
    GridCfg --> Solver
    PointsCfg --> Solver
    Solver --> Coupler
    Solver --> Renderer
```

Sources: [docs/source/concepts/using_mpm.rst:1-173](), [examples/demos/teapot_fill.py:21-42]()

---

# References

- Program catalog and metadata: [source/isaaclab/isaaclab/programs.py:21-191]()
- Standalone script smoke tests and case generation: [source/isaaclab/test/app/standalone_script_cases.py:60-174]()
- Implicit MPM concepts and asset configuration: [docs/source/concepts/using_mpm.rst:1-173]()
- Teapot fill demo implementation: [examples/demos/teapot_fill.py:6-188]()
- Tablecloth multi-speed pull implementation: [examples/tablecloth.py:6-181]()

---

# Page: Development Tools and Workflows

# Development Tools and Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/actions/_lib/stage-browser-demos.sh](.github/actions/_lib/stage-browser-demos.sh)
- [.github/scripts/backport.py](.github/scripts/backport.py)
- [.github/scripts/resolve_backport_conflicts.py](.github/scripts/resolve_backport_conflicts.py)
- [.github/workflows/backport-release-3.0.yml](.github/workflows/backport-release-3.0.yml)
- [.github/workflows/run-docker-ci.yml](.github/workflows/run-docker-ci.yml)
- [docs/source/_static/browser_demos/previews/microduck.jpg](docs/source/_static/browser_demos/previews/microduck.jpg)
- [docs/source/concepts/deformables.rst](docs/source/concepts/deformables.rst)
- [docs/source/concepts/visualization.rst](docs/source/concepts/visualization.rst)
- [docs/source/refs/contributing.rst](docs/source/refs/contributing.rst)
- [tools/docs/media/visualizers/capture_visualizer.py](tools/docs/media/visualizers/capture_visualizer.py)

</details>



This page provides a high-level overview of the contributor infrastructure, development tools, continuous integration, testing, benchmarking, documentation systems, and migration pathways for Isaac Lab. It serves as an orientation guide for contributors and maintainers, linking to detailed child pages for comprehensive instructions.

For details on specific workflows, see the child pages:
- Documentation System: [Documentation System](#10.1)
- Contributing & Agent Skills: [Contributing, Coding Style and Agent Skills](#10.2)
- CI/CD Pipelines: [CI/CD Pipelines](#10.3)
- Testing Infrastructure: [Testing Infrastructure](#10.4)
- Benchmarking & Performance: [Benchmarking and Performance](#10.5)
- Troubleshooting: [Known Issues and Troubleshooting](#10.6)
- Migration Guides: [Migration Guides](#10.7)
- Developer Utilities: [Developer Utilities and Editor Setup](#10.8)

---

## 1. Documentation System

Isaac Lab uses Sphinx with `sphinx-book-theme` and `sphinx_multiversion` to build multi-version API documentation and user guides from reStructuredText (`.rst`) and Markdown (`.md`) files [docs/source/refs/contributing.rst:106-115]().

```mermaid
graph TB
  subgraph "NaturalLanguageSpace"
    Docs["DocumentationBuild"]
    Conf["ConfigurationSetup"]
  end

  subgraph "CodeEntitySpace"
    ConfPy["docs/conf.py"]
    RstFiles["docs/source/*.rst"]
    BuildScript[".github/actions/_lib/stage-browser-demos.sh"]
  end

  Docs --> ConfPy
  ConfPy --> RstFiles
  Conf --> BuildScript
```

For full details on building docs, extension setup, and media generation, see [Documentation System](#10.1).

Sources: [docs/source/refs/contributing.rst:106-115](), [.github/actions/_lib/stage-browser-demos.sh:1-65]()

---

## 2. Contributing, Coding Style and Agent Skills

Isaac Lab maintains strict code quality standards, automated linting via `ruff`, PR templates, and changelog management [docs/source/refs/contributing.rst:1-48](), [.github/PULL_REQUEST_TEMPLATE.md:43-55](). Contributor workflows and developer agent skills are located under `skills/developer/` [docs/source/refs/contributing.rst:4-10]().

```mermaid
graph TB
  subgraph "NaturalLanguageSpace"
    ContributionWorkflow["ContributionWorkflow"]
    CodeQuality["CodeQualityEnforcement"]
  end

  subgraph "CodeEntitySpace"
    PRTemplate[".github/PULL_REQUEST_TEMPLATE.md"]
    ContributingRst["docs/source/refs/contributing.rst"]
    BackportScript[".github/scripts/backport.py"]
  end

  ContributionWorkflow --> PRTemplate
  ContributionWorkflow --> ContributingRst
  CodeQuality --> BackportScript
```

For step-by-step contribution guidelines, see [Contributing, Coding Style and Agent Skills](#10.2).

Sources: [docs/source/refs/contributing.rst:1-48](), [.github/PULL_REQUEST_TEMPLATE.md:43-55](), [.github/scripts/backport.py:1-50]()

---

## 3. CI/CD Pipelines

GitHub Actions workflows automate testing matrices, license checks, Docker image generation, and ECR artifact publishing. Config resolution handles multi-GPU runners and installation verification.

For workflow definitions and execution details, see [CI/CD Pipelines](#10.3).

Sources: [.github/workflows/backport-release-3.0.yml:37-46](), [.github/workflows/run-docker-ci.yml:23-31]()

---

## 4. Testing Infrastructure

The testing architecture relies on `pytest` suites orchestrated via `conftest.py`, featuring test subsets, timeout handlers, and rendering/golden-image comparison tests [docs/source/refs/contributing.rst:46-48]().

For running local test suites and environment configuration, see [Testing Infrastructure](#10.4).

Sources: [docs/source/refs/contributing.rst:46-48]()

---

## 5. Benchmarking and Performance

The `isaaclab.benchmark` package provides schema-driven performance capture, custom recorders, and metrics dispatch across physics backends and renderers [tools/docs/media/visualizers/capture_visualizer.py:1-36]().

```mermaid
graph TB
  subgraph "NaturalLanguageSpace"
    Benchmarking["PerformanceBenchmarking"]
    MediaCapture["VisualizerMediaCapture"]
  end

  subgraph "CodeEntitySpace"
    CaptureVisualizer["tools/docs/media/visualizers/capture_visualizer.py"]
    BenchmarkPackage["isaaclab.benchmark"]
  end

  Benchmarking --> BenchmarkPackage
  MediaCapture --> CaptureVisualizer
```

For framework benchmark entrypoints and smoke testing, see [Benchmarking and Performance](#10.5).

Sources: [tools/docs/media/visualizers/capture_visualizer.py:1-36]()

---

## 6. Known Issues and Troubleshooting

Common installation pitfalls, rendering backend quirks, physics backend differences (PhysX vs. Newton), and asset import workarounds are documented to assist developers [docs/source/refs/contributing.rst:16-18]().

For practical guides and troubleshooting steps, see [Known Issues and Troubleshooting](#10.6).

Sources: [docs/source/refs/contributing.rst:16-18]()

---

## 7. Migration Guides

Guides cover upgrading projects to Isaac Lab 3.0 (including uv workspace adoption, CLI updates, and multi-backend APIs) as well as legacy transitions from OmniIsaacGymEnvs or Orbit [docs/source/concepts/deformables.rst:48-52]().

For version transition steps, see [Migration Guides](#10.7).

Sources: [docs/source/concepts/deformables.rst:48-52]()

---

## 8. Developer Utilities and Editor Setup

Includes configuration utilities, buffer management, VS Code workspace settings, template generation scripts, and extension dependency analyzers [tools/docs/media/visualizers/capture_visualizer.py:37-78]().

For environment setup and editor integrations, see [Developer Utilities and Editor Setup](#10.8).

Sources: [tools/docs/media/visualizers/capture_visualizer.py:37-78]()

---

## Summary of Child Pages

- [Documentation System](#10.1)
- [Contributing, Coding Style and Agent Skills](#10.2)
- [CI/CD Pipelines](#10.3)
- [Testing Infrastructure](#10.4)
- [Benchmarking and Performance](#10.5)
- [Known Issues and Troubleshooting](#10.6)
- [Migration Guides](#10.7)
- [Developer Utilities and Editor Setup](#10.8)

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-links.yml](.github/workflows/check-links.yml)
- [.github/workflows/docs.yaml](.github/workflows/docs.yaml)
- [.github/workflows/license-check.yaml](.github/workflows/license-check.yaml)
- [.github/workflows/license-exceptions.json](.github/workflows/license-exceptions.json)
- [.github/workflows/pre-commit.yaml](.github/workflows/pre-commit.yaml)
- [.github/workflows/wheel.yml](.github/workflows/wheel.yml)
- [docs/Makefile](docs/Makefile)
- [docs/README.md](docs/README.md)
- [docs/_extensions/isaaclab_docs.py](docs/_extensions/isaaclab_docs.py)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/source/_static/demos/multi_asset.jpg](docs/source/_static/demos/multi_asset.jpg)
- [docs/source/_static/refs.bib](docs/source/_static/refs.bib)
- [docs/source/api/index.rst](docs/source/api/index.rst)
- [docs/source/concepts/reinforcement_learning.rst](docs/source/concepts/reinforcement_learning.rst)
- [docs/source/how-to/configure_rendering.rst](docs/source/how-to/configure_rendering.rst)
- [docs/source/how-to/haply_teleoperation.rst](docs/source/how-to/haply_teleoperation.rst)
- [docs/source/how-to/index.rst](docs/source/how-to/index.rst)
- [docs/source/how-to/multi_asset_spawning.rst](docs/source/how-to/multi_asset_spawning.rst)
- [docs/source/how-to/record_animation.rst](docs/source/how-to/record_animation.rst)
- [docs/source/policy_deployment/06_so101_typing/so101_typing_policy.rst](docs/source/policy_deployment/06_so101_typing/so101_typing_policy.rst)
- [docs/source/policy_deployment/index.rst](docs/source/policy_deployment/index.rst)
- [scripts/tools/check_instanceable.py](scripts/tools/check_instanceable.py)
- [source/isaaclab/isaaclab/cli/commands/misc.py](source/isaaclab/isaaclab/cli/commands/misc.py)
- [source/isaaclab/test/cli/test_misc_commands.py](source/isaaclab/test/cli/test_misc_commands.py)
- [source/isaaclab/test/cli/test_wheel_builder_metadata.py](source/isaaclab/test/cli/test_wheel_builder_metadata.py)
- [source/isaaclab_assets/isaaclab_assets/robots/arl_robot_1.py](source/isaaclab_assets/isaaclab_assets/robots/arl_robot_1.py)
- [source/isaaclab_contrib/docs/README.md](source/isaaclab_contrib/docs/README.md)
- [source/isaaclab_contrib/isaaclab_contrib/__init__.py](source/isaaclab_contrib/isaaclab_contrib/__init__.py)
- [source/isaaclab_contrib/isaaclab_contrib/actuators/__init__.py](source/isaaclab_contrib/isaaclab_contrib/actuators/__init__.py)
- [source/isaaclab_contrib/isaaclab_contrib/assets/__init__.py](source/isaaclab_contrib/isaaclab_contrib/assets/__init__.py)
- [source/isaaclab_contrib/isaaclab_contrib/assets/multirotor/__init__.py](source/isaaclab_contrib/isaaclab_contrib/assets/multirotor/__init__.py)
- [source/isaaclab_contrib/isaaclab_contrib/assets/multirotor/multirotor_cfg.py](source/isaaclab_contrib/isaaclab_contrib/assets/multirotor/multirotor_cfg.py)
- [source/isaaclab_contrib/isaaclab_contrib/assets/multirotor/multirotor_data.py](source/isaaclab_contrib/isaaclab_contrib/assets/multirotor/multirotor_data.py)
- [source/isaaclab_contrib/isaaclab_contrib/mdp/__init__.py](source/isaaclab_contrib/isaaclab_contrib/mdp/__init__.py)
- [source/isaaclab_contrib/isaaclab_contrib/mdp/actions/__init__.py](source/isaaclab_contrib/isaaclab_contrib/mdp/actions/__init__.py)
- [source/isaaclab_contrib/isaaclab_contrib/mdp/actions/thrust_actions.py](source/isaaclab_contrib/isaaclab_contrib/mdp/actions/thrust_actions.py)
- [source/isaaclab_contrib/isaaclab_contrib/mdp/actions/thrust_actions_cfg.py](source/isaaclab_contrib/isaaclab_contrib/mdp/actions/thrust_actions_cfg.py)
- [tools/test/test_doc_redirects.py](tools/test/test_doc_redirects.py)
- [tools/wheel_builder/build.sh](tools/wheel_builder/build.sh)
- [tools/wheel_builder/gen_pyproject.py](tools/wheel_builder/gen_pyproject.py)

</details>



This page explains the Sphinx-based documentation system for Isaac Lab, covering the configuration (`docs/conf.py`), custom extensions (`docs/_extensions/isaaclab_docs.py`), multi-version builds (`sphinx-multiversion` in `.github/workflows/docs.yaml` and `docs/Makefile`), API document generation, environment and demo browsers, link checking (`.github/workflows/check-links.yml`), license validation (`.github/workflows/license-check.yaml`), and documentation media tooling.

Sources: [docs/conf.py:1-168](), [docs/_extensions/isaaclab_docs.py:1-159](), [.github/workflows/docs.yaml:6-148]()

---

## Sphinx Documentation Build System and Configuration

The build system is orchestrated via `docs/conf.py`, which defines Sphinx settings, package source paths, external mappings, and mock imports for packages missing in non-simulation build environments.

### Source Paths and Module Access

To support autodocumentation across all Isaac Lab packages without requiring a prior installation, `conf.py` injects source directories into `sys.path`. This includes core packages and backend extensions (`isaaclab`, `isaaclab_assets`, `isaaclab_tasks`, `isaaclab_physx`, `isaaclab_newton`, `isaaclab_ov`, `isaaclab_visualizers`, `isaaclab_rl`, `isaaclab_mimic`, `isaaclab_contrib`, `isaaclab_teleop`, `isaaclab_experimental`, `isaaclab_tasks_experimental`).

| Package | Paths Added to `sys.path` |
| :--- | :--- |
| `isaaclab` | `../source/isaaclab`, `../source/isaaclab/isaaclab` [docs/conf.py:25-26]() |
| `isaaclab_physx` | `../source/isaaclab_physx`, `../source/isaaclab_physx/isaaclab_physx` [docs/conf.py:33-34]() |
| `isaaclab_newton` | `../source/isaaclab_newton`, `../source/isaaclab_newton/isaaclab_newton` [docs/conf.py:35-36]() |
| `isaaclab_ov` | `../source/isaaclab_ov`, `../source/isaaclab_ov/isaaclab_ov` [docs/conf.py:47-48]() |
| `isaaclab_visualizers` | `../source/isaaclab_visualizers`, `../source/isaaclab_visualizers/isaaclab_visualizers` [docs/conf.py:49-50]() |

Sources: [docs/conf.py:21-51]()

### Custom Extensions (`isaaclab_docs`)

The documentation utilizes standard Sphinx extensions along with a custom extension module, `isaaclab_docs` (`docs/_extensions/isaaclab_docs.py`), which implements:
- `IsaacLabHTMLBuilder`: Subclasses `StandaloneHTMLBuilder` to optimize static image handling by referencing assets directly under `_static/` [docs/_extensions/isaaclab_docs.py:33-50]().
- `IsaacLabBenchmarkData`: Embeds JSON performance CSV snapshots for offline browser viewing [docs/_extensions/isaaclab_docs.py:112-126]().
- `IsaacLabDemos`: Embeds staged interactive gallery demos via query parameters [docs/_extensions/isaaclab_docs.py:128-159]().
- `linkcode_resolve`: Dynamically links documented Python objects to their GitHub source lines at the pinned Git ref [docs/_extensions/isaaclab_docs.py:68-101]().

Sources: [docs/conf.py:115-136](), [docs/_extensions/isaaclab_docs.py:1-159]()

```mermaid
graph TB
  subgraph "Sphinx Core Engine"
  Conf["docs/conf.py"]
  Exts["extensions list\n(autodoc, myst_parser, sphinx_multiversion, isaaclab_docs)"]
  end

  subgraph "Custom Extension isaaclab_docs"
  HTMLBuilder["IsaacLabHTMLBuilder\n(post_process_images)"]
  BenchmarkDir["IsaacLabBenchmarkData\n(environment-performance-*.csv)"]
  DemoDir["IsaacLabDemos\n(interactive gallery)"]
  LinkResolver["_configure_source_links\n(linkcode_resolve -> GitHub blob)"]
  end

  Conf --> Exts
  Exts --> HTMLBuilder
  Exts --> BenchmarkDir
  Exts --> DemoDir
  Exts --> LinkResolver
```

Sources: [docs/conf.py:115-136](), [docs/_extensions/isaaclab_docs.py:33-101]()

---

## Multi-Version Documentation and CLI Workflows

Documentation builds can be executed via `sphinx-multiversion` or through the unified CLI command `isaaclab --build_docs` [source/isaaclab/isaaclab/cli/commands/misc.py:86-143]().

### Build Targets and Makefile

The `docs/Makefile` defines three primary targets:
- `multi-docs`: Runs `sphinx-multiversion`, pins historical versions using `tools/docs/pin_historical_versions.py`, and validates the default reference index [docs/Makefile:13-20]().
- `current-docs`: Builds a single-version documentation set using `sphinx-build` with strict warning checks (`-W --keep-going`) [docs/Makefile:21-25]().
- `incremental-docs`: Uses a separate build cache for rapid developer preview [docs/Makefile:27-29]().

Sources: [docs/Makefile:1-29](), [source/isaaclab/isaaclab/cli/commands/misc.py:86-143]()

### CI Pipeline (`.github/workflows/docs.yaml`)

The GitHub Actions workflow detects whether a multi-version deploy or single-version build should run based on event triggers (pushes vs. nightly cron/workflow dispatch).

```mermaid
flowchart TD
  Trigger["Workflow Trigger (push, schedule, workflow_dispatch)"] --> Detect["job: Detect Doc Build Type"]
  Detect -- "Push to main/PR" --> BuildLatest["job: Build Latest Docs\n(make current-docs)"]
  Detect -- "Nightly Cron / Dispatch" --> BuildMulti["job: Build Multi-Version Docs\n(make multi-docs with SMV whitelists)"]
  BuildMulti --> Deploy["job: Deploy Docs\n(GitHub Pages)"]
```

Sources: [.github/workflows/docs.yaml:6-167]()

---

## API Documentation Generation

API references are generated via `sphinx.ext.autodoc` and `sphinx.ext.autosummary` driven by index files such as `docs/source/api/index.rst`. 

### Key Functions and Modules
- `docs/source/api/index.rst` [docs/source/api/index.rst:1-258]() aggregates autosummary directives for `isaaclab`, `isaaclab_physx`, `isaaclab_newton`, `isaaclab_ov`, `isaaclab_tasks`, `isaaclab_rl`, `isaaclab_mimic`, `isaaclab_contrib`, `isaaclab_teleop`, `isaaclab_visualizers`, and `isaaclab_experimental`.
- `_configure_source_links` in `docs/_extensions/isaaclab_docs.py` inspects live objects, unwraps decorators/properties via `inspect.unwrap()`, and maps them to their respective GitHub repository line ranges [docs/_extensions/isaaclab_docs.py:68-101]().

Sources: [docs/source/api/index.rst:1-258](), [docs/_extensions/isaaclab_docs.py:68-101]()

---

## Environment and Demo Browsers

Isaac Lab provides interactive browser widgets embedded in documentation pages for environments and guides.

- **Environment Browser**: Automatically parses registered Gym environments and metadata via `tools/environ_docs.py`.
- **Guide & Demo Browser**: Implemented via HTML/CSS toolbars in `docs/source/how-to/index.rst` and custom directives like `IsaacLabDemos` in `docs/_extensions/isaaclab_docs.py` [docs/source/how-to/index.rst:16-37](), [docs/_extensions/isaaclab_docs.py:128-159]().

Sources: [docs/source/how-to/index.rst:1-37](), [docs/_extensions/isaaclab_docs.py:128-159]()

---

## Link Checking and License Validation

Automated validation pipelines ensure documentation integrity and dependency compliance.

### Link Checker (`.github/workflows/check-links.yml`)
- Executes `lychee-action` to scan Markdown and reStructuredText documents for broken URLs [.github/workflows/check-links.yml:6-139]().
- Uses regex exclusions for local paths, loopback addresses, placeholder URIs, and transient rate-limit endpoints [.github/workflows/check-links.yml:79-128]().

### License Check (`.github/workflows/license-check.yaml`)
- Runs `pip-licenses` to verify installed python dependencies against approved licenses (`MIT`, `Apache`, `BSD`, `ISC`, `Zlib`) [.github/workflows/license-check.yaml:6-123]().
- Cross-references exceptions defined in `.github/workflows/license-exceptions.json` [.github/workflows/license-exceptions.json:1-328]().

Sources: [.github/workflows/check-links.yml:6-139](), [.github/workflows/license-check.yaml:6-123](), [.github/workflows/license-exceptions.json:1-328]()

---

## Bridging Natural Language to Code Entities

```mermaid
graph LR
  NL_SphinxConfig["Sphinx Conf Setup"] --> Code_Conf["docs/conf.py"]
  NL_Exts["Custom Extensions"] --> Code_IsaacLabDocs["docs/_extensions/isaaclab_docs.py"]
  NL_MultiVersion["Multi-Version Build"] --> Code_DocsYaml[".github/workflows/docs.yaml"]
  NL_Makefile["Makefile Build Targets"] --> Code_Makefile["docs/Makefile"]
  NL_CLIBuild["CLI Build Command"] --> Code_MiscCLI["source/isaaclab/isaaclab/cli/commands/misc.py:command_build_docs"]
  NL_LinkCheck["Link Validation"] --> Code_CheckLinks[".github/workflows/check-links.yml"]
  NL_LicenseCheck["License Verification"] --> Code_LicenseCheck[".github/workflows/license-check.yaml"]
```

Sources: [docs/conf.py:1-168](), [docs/_extensions/isaaclab_docs.py:1-159](), [.github/workflows/docs.yaml:6-148](), [docs/Makefile:1-29](), [source/isaaclab/isaaclab/cli/commands/misc.py:86-143](), [.github/workflows/check-links.yml:6-139](), [.github/workflows/license-check.yaml:6-123]()

---

# References

- `docs/conf.py` — Sphinx configuration file [docs/conf.py:1-168]()
- `docs/_extensions/isaaclab_docs.py` — Custom Sphinx extensions and link resolution [docs/_extensions/isaaclab_docs.py:1-159]()
- `docs/Makefile` — Sphinx build rules (`multi-docs`, `current-docs`) [docs/Makefile:1-29]()
- `source/isaaclab/isaaclab/cli/commands/misc.py` — CLI documentation build command implementation [source/isaaclab/isaaclab/cli/commands/misc.py:86-143]()
- `.github/workflows/docs.yaml` — GitHub Actions multi-version documentation build and deployment workflow [.github/workflows/docs.yaml:6-148]()
- `.github/workflows/check-links.yml` — Lychee link checker workflow [.github/workflows/check-links.yml:6-139]()
- `.github/workflows/license-check.yaml` — Python dependency license validation workflow [.github/workflows/license-check.yaml:6-123]()
- `.github/workflows/license-exceptions.json` — License exception allowances [.github/workflows/license-exceptions.json:1-328]()

---

# Page: Contributing, Coding Style and Agent Skills

# Contributing, Coding Style and Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/actions/_lib/stage-browser-demos.sh](.github/actions/_lib/stage-browser-demos.sh)
- [.github/actions/_lib/with-python-package-retries.sh](.github/actions/_lib/with-python-package-retries.sh)
- [.github/actions/install-ci-collect/action.yml](.github/actions/install-ci-collect/action.yml)
- [.github/actions/install-ci-run/action.yml](.github/actions/install-ci-run/action.yml)
- [.github/scripts/backport.py](.github/scripts/backport.py)
- [.github/scripts/resolve_backport_conflicts.py](.github/scripts/resolve_backport_conflicts.py)
- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/backport-release-3.0.yml](.github/workflows/backport-release-3.0.yml)
- [.github/workflows/changelog-check.yml](.github/workflows/changelog-check.yml)
- [.github/workflows/nightly-changelog.yml](.github/workflows/nightly-changelog.yml)
- [.github/workflows/run-docker-ci.yml](.github/workflows/run-docker-ci.yml)
- [.github/workflows/skills-check.yml](.github/workflows/skills-check.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [docker/cluster/osmo_multi_gpu_workflow.yaml](docker/cluster/osmo_multi_gpu_workflow.yaml)
- [docs/_redirect/index.html](docs/_redirect/index.html)
- [docs/source/_static/browser_demos/previews/microduck.jpg](docs/source/_static/browser_demos/previews/microduck.jpg)
- [docs/source/concepts/deformables.rst](docs/source/concepts/deformables.rst)
- [docs/source/concepts/visualization.rst](docs/source/concepts/visualization.rst)
- [docs/source/developer-tools/agent_skills.rst](docs/source/developer-tools/agent_skills.rst)
- [docs/source/features/hpc_clusters.rst](docs/source/features/hpc_clusters.rst)
- [docs/source/how-to/manage_asset_downloads.rst](docs/source/how-to/manage_asset_downloads.rst)
- [docs/source/isaaclab/installation.rst](docs/source/isaaclab/installation.rst)
- [docs/source/refs/contributing.rst](docs/source/refs/contributing.rst)
- [skills/README.md](skills/README.md)
- [skills/developer/changelog-fragments/SKILL.md](skills/developer/changelog-fragments/SKILL.md)
- [skills/developer/coding-style/SKILL.md](skills/developer/coding-style/SKILL.md)
- [skills/developer/isaaclab-updating-environment-docs/SKILL.md](skills/developer/isaaclab-updating-environment-docs/SKILL.md)
- [skills/developer/pr-workflow/SKILL.md](skills/developer/pr-workflow/SKILL.md)
- [skills/developer/pr-workflow/examples.md](skills/developer/pr-workflow/examples.md)
- [skills/user/domain-randomization-events/SKILL.md](skills/user/domain-randomization-events/SKILL.md)
- [skills/user/domain-randomization-events/evaluations.md](skills/user/domain-randomization-events/evaluations.md)
- [skills/user/domain-randomization-events/examples.md](skills/user/domain-randomization-events/examples.md)
- [tools/changelog/cli.py](tools/changelog/cli.py)
- [tools/changelog/test/test_cli.py](tools/changelog/test/test_cli.py)
- [tools/docs/media/visualizers/capture_visualizer.py](tools/docs/media/visualizers/capture_visualizer.py)
- [tools/skills/cli.py](tools/skills/cli.py)
- [tools/skills/test/test_validate.py](tools/skills/test/test_validate.py)

</details>



This page details the contribution workflow, pull request (PR) preparation, changelog fragments, pre-commit and `ruff` linting setup, `AGENTS.md`, and the organization of the `skills/` and `.agents/` directories for user and developer agent skills within Isaac Lab.

---

## Purpose and Scope

Contributing to Isaac Lab requires adhering to structured development guidelines, automated formatting and linting checks via pre-commit and `ruff`, towncrier-based changelog fragments, and repository-owned agent skills (`skills/` and `.agents/`). This page acts as a technical reference for contributors and autonomous agents maintaining codebase integrity, formatting rules, and release protocols.

Sources: `docs/source/refs/contributing.rst:1-131` [docs/source/refs/contributing.rst:1-131](), `AGENTS.md:1-42` [AGENTS.md:1-42]()

---

## Contribution Workflow & PR Template

Isaac Lab follows an issue-first contribution process where ideas are discussed on GitHub Discussions, tracked via GitHub Issues, developed on feature forks/branches, and submitted to the main repository via Pull Requests [docs/source/refs/contributing.rst:16-43]().

```mermaid
graph TB
    subgraph Natural_Language_Space ["Natural Language Space"]
        Idea["New Idea or Bug Report"]
        Discussion["GitHub Discussions"]
        Issue["GitHub Issue Tracker"]
    end

    subgraph Code_Entity_Space ["Code & Repository Space"]
        Fork["Fork Repository & Feature Branch"]
        LocalEdits["Code Modifications & Script Execution"]
        PreCommit["Pre-commit & Ruff Checks\n.pre-commit-config.yaml"]
        PR["Pull Request\n.github/PULL_REQUEST_TEMPLATE.md"]
        CI["CI Validation Pipelines"]
    end

    Idea --> Discussion
    Idea --> Issue
    Discussion --> Issue
    Issue --> Fork
    Fork --> LocalEdits
    LocalEdits --> PreCommit
    PreCommit --> PR
    PR --> CI
```

- **Discussion & Issues:** Open an issue in the issue tracker before starting substantial changes to prevent duplicate work and ensure architectural alignment [docs/source/refs/contributing.rst:34-36]().
- **Worktrees and Environments:** When working on multiple concurrent tasks, isolate changes using a separate worktree and assign it an independent `uv` environment. Verify the interpreter root using Python [docs/source/refs/contributing.rst:79-88]():
  ```bash
  uv run python -c "import sys; from isaaclab.paths import ISAACLAB_ROOT; print(sys.executable); print(ISAACLAB_ROOT)"
  ```
- **Pull Request Template:** Every PR must adhere to the checklist specified in [.github/PULL_REQUEST_TEMPLATE.md:43-55](), ensuring pre-commit checks pass, documentation is updated, and changelog fragments are included.

Sources: `docs/source/refs/contributing.rst:16-105` [docs/source/refs/contributing.rst:16-105](), `.github/PULL_REQUEST_TEMPLATE.md:1-63` [.github/PULL_REQUEST_TEMPLATE.md:1-62]()

---

## Changelog Fragments and Package Versioning

Each Isaac Lab extension manages its own changelog and semantic versioning. Changes require adding a changelog fragment under `source/<pkg>/changelog.d/` rather than modifying `CHANGELOG.rst` directly [tools/changelog/cli.py:6-16]().

```mermaid
flowchart TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        Author["Developer / Agent Authoring Feature"]
        FragmentContent["Write bullet points in RST under changelog.d/"]
    end

    subgraph Code_Entity_Space ["Code & Tooling Space"]
        FragmentFile["source/<pkg>/changelog.d/<slug>.<type>.rst"]
        CliCheck["tools/changelog/cli.py check"]
        PreCommitHook["Pre-commit hook: check-changelog-fragments"]
        NightlyCompile["tools/changelog/cli.py compile (Nightly Cron)"]
        ChangelogRst["source/<pkg>/docs/CHANGELOG.rst"]
    end

    Author --> FragmentContent
    FragmentContent --> FragmentFile
    FragmentFile --> CliCheck
    CliCheck --> PreCommitHook
    NightlyCompile --> ChangelogRst
```

- **Fragment Types:** Fragments must match `<slug>.<type>.rst` where types include `added`, `changed`, `deprecated`, `removed`, and `fixed`, containing `* ` bullet points [tools/changelog/cli.py:8-10](). Alternatively, an empty `<slug>.skip`, `<slug>.minor`, or `<slug>.major` controls version bumps [tools/changelog/cli.py:9-10]().
- **Validation:** The validation tool `tools/changelog/cli.py` is invoked by pre-commit hooks and CI to guarantee that every touched package includes a valid, immutable fragment [tools/changelog/cli.py:14-16](), [.pre-commit-config.yaml:80-85]().

Sources: `tools/changelog/cli.py:1-149` [tools/changelog/cli.py:1-149](), `.pre-commit-config.yaml:78-85` [.pre-commit-config.yaml:78-85]()

---

## Pre-commit Hooks and Code Style

Code formatting and style enforcement are managed automatically via `.pre-commit-config.yaml` using `ruff`, `codespell`, license header insertion, and repository hygiene checks [.pre-commit-config.yaml:6-77]().

```mermaid
graph TD
    subgraph Natural_Language_Space ["Developer Workflow"]
        GitCommit["git commit command"]
    end

    subgraph Code_Entity_Space ["Pre-commit Pipeline (.pre-commit-config.yaml)"]
        RuffLint["astral-sh/ruff-pre-commit (id: ruff)"]
        RuffFormat["id: ruff-format"]
        Codespell["codespell-project/codespell"]
        License["Lucas-C/pre-commit-hooks (insert-license)"]
        ChangelogCheck["local: check-changelog-fragments"]
    end

    GitCommit --> RuffLint
    RuffLint --> RuffFormat
    RuffFormat --> Codespell
    Codespell --> License
    License --> ChangelogCheck
```

- **Ruff & Formatting:** `ruff` runs with `--fix` enabled alongside `ruff-format` to maintain strict adherence to line-length limits and import ordering [.pre-commit-config.yaml:11-14]().
- **License Headers:** SPDX license headers are automatically inserted into Python and YAML files using `.github/LICENSE_HEADER.txt` via `insert-license` [.pre-commit-config.yaml:53-60]().
- **Manual Formatting:** Developers can execute formatting and lint checks locally using the CLI [skills/developer/pr-workflow/SKILL.md](), [.github/PULL_REQUEST_TEMPLATE.md:49-49]():
  ```bash
  uv run isaaclab --format
  ```

Sources: `.pre-commit-config.yaml:1-97` [.pre-commit-config.yaml:1-97](), `.github/PULL_REQUEST_TEMPLATE.md:43-55` [.github/PULL_REQUEST_TEMPLATE.md:43-55]()

---

## `AGENTS.md` Project Guide

The `AGENTS.md` file serves as a high-level developer and agent entrypoint located at the repository root [AGENTS.md:1-42](). It outlines core contribution guidelines, agent execution rules, commit standards, and repository skill integration [AGENTS.md:3-42]().

- **Workflow Rules:** Agents and contributors must work on feature branches, keep commits atomic with imperative subjects, use the `uv`-managed environment (`uv run python`), and avoid adding AI attribution lines [AGENTS.md:18-37]().
- **Warp Kernel Restrictions:** When defining Warp kernels, avoid `python -c` execution; write temporary standalone Python files so Warp can inspect source code properly [AGENTS.md:26-27]().

Sources: `AGENTS.md:1-42` [AGENTS.md:1-42]()

---

## User and Developer Agent Skills (`skills/` and `.agents/`)

Isaac Lab utilizes repository-owned agent skills under the `skills/` directory to encode reusable workflows, best practices, and validation criteria [AGENTS.md:38-42]().

```mermaid
graph LR
    subgraph Natural_Language_Space ["Agent Instruction Space"]
        SkillMD["SKILL.md (YAML Frontmatter + Workflow)"]
        Examples["examples.md / reference.md"]
        Evaluations["evaluations.md (User Skills Only)"]
    end

    subgraph Code_Entity_Space ["Repository & Automation Space"]
        SkillsDir["skills/ (developer/ and user/)"]
        AgentsDir[".agents/ directory"]
        SkillCli["tools/skills/cli.py check"]
        CI_SkillCheck[".github/workflows/skills-check.yml"]
    end

    SkillsDir --> SkillMD
    SkillMD --> Examples
    SkillMD --> Evaluations
    SkillMD --> SkillCli
    SkillCli --> CI_SkillCheck
```

- **Skill Organization:** Skills are split into `developer/` (e.g., `pr-workflow`, `coding-style`, `changelog-fragments`, `test-audit`) and `user/` categories [docs/source/refs/contributing.rst:6-10]().
- **Validation:** Skill definitions are checked via the repository tooling command [AGENTS.md:41-41]():
  ```bash
  uv run --no-project python tools/skills/cli.py check
  ```

Sources: `docs/source/refs/contributing.rst:4-12` [docs/source/refs/contributing.rst:4-12](), `AGENTS.md:38-42` [AGENTS.md:38-42](), `.pre-commit-config.yaml:34-34` [.pre-commit-config.yaml:34-34]()

---

# References

- **Contribution Guidelines Source:** `docs/source/refs/contributing.rst` [docs/source/refs/contributing.rst:1-131]()
- **Developer Guidelines:** `AGENTS.md` [AGENTS.md:1-42]()
- **Pre-commit Configuration:** `.pre-commit-config.yaml` [.pre-commit-config.yaml:1-97]()
- **Pull Request Template:** `.github/PULL_REQUEST_TEMPLATE.md` [.github/PULL_REQUEST_TEMPLATE.md:1-62]()
- **Changelog CLI Tool:** `tools/changelog/cli.py` [tools/changelog/cli.py:1-150]()

Sources: `docs/source/refs/contributing.rst:1-131` [docs/source/refs/contributing.rst:1-131](), `AGENTS.md:1-42` [AGENTS.md:1-42](), `.pre-commit-config.yaml:1-97` [.pre-commit-config.yaml:1-97](), `.github/PULL_REQUEST_TEMPLATE.md:1-63` [.github/PULL_REQUEST_TEMPLATE.md:1-62](), `tools/changelog/cli.py:1-150` [tools/changelog/cli.py:1-150]()

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/_lib/compute-deps-hash/action.yml](.github/actions/_lib/compute-deps-hash/action.yml)
- [.github/actions/_lib/setup-docker-config/action.yml](.github/actions/_lib/setup-docker-config/action.yml)
- [.github/actions/_lib/test_registry_credential_fallback.py](.github/actions/_lib/test_registry_credential_fallback.py)
- [.github/actions/docker-build/action.yml](.github/actions/docker-build/action.yml)
- [.github/actions/ecr-build-push-pull/README.md](.github/actions/ecr-build-push-pull/README.md)
- [.github/actions/ecr-build-push-pull/action.yml](.github/actions/ecr-build-push-pull/action.yml)
- [.github/actions/multi-gpu/multi_gpu_host_launcher.sh](.github/actions/multi-gpu/multi_gpu_host_launcher.sh)
- [.github/actions/multi-gpu/multi_gpu_shard_runner.sh](.github/actions/multi-gpu/multi_gpu_shard_runner.sh)
- [.github/actions/run-package-tests/action.yml](.github/actions/run-package-tests/action.yml)
- [.github/actions/run-package-tests/warp_cache_inventory.py](.github/actions/run-package-tests/warp_cache_inventory.py)
- [.github/actions/run-tests/action.yml](.github/actions/run-tests/action.yml)
- [.github/actions/run-tests/run_tests.sh](.github/actions/run-tests/run_tests.sh)
- [.github/actions/validate-kitless-image/action.yml](.github/actions/validate-kitless-image/action.yml)
- [.github/actions/warp-cache-key/action.yml](.github/actions/warp-cache-key/action.yml)
- [.github/scripts/windows_ci_caches.py](.github/scripts/windows_ci_caches.py)
- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/config.yaml](.github/workflows/config.yaml)
- [.github/workflows/install-ci.yml](.github/workflows/install-ci.yml)
- [.github/workflows/kitless-docker.yml](.github/workflows/kitless-docker.yml)
- [.github/workflows/nightly-isaacsim-image.yml](.github/workflows/nightly-isaacsim-image.yml)
- [.github/workflows/publish-images.yaml](.github/workflows/publish-images.yaml)
- [.github/workflows/tools-tests.yml](.github/workflows/tools-tests.yml)
- [.github/workflows/windows-ci.yaml](.github/workflows/windows-ci.yaml)
- [conftest.py](conftest.py)
- [docker/.env.kitless](docker/.env.kitless)
- [docker/Dockerfile.kitless](docker/Dockerfile.kitless)
- [docker/test/test_run_install_ci.py](docker/test/test_run_install_ci.py)
- [docker/test/test_security_dependencies.py](docker/test/test_security_dependencies.py)
- [source/isaaclab/isaaclab/utils/__init__.pyi](source/isaaclab/isaaclab/utils/__init__.pyi)
- [source/isaaclab/isaaclab/utils/configclass.py](source/isaaclab/isaaclab/utils/configclass.py)
- [source/isaaclab/isaaclab/utils/datasets/hdf5_dataset_file_handler.py](source/isaaclab/isaaclab/utils/datasets/hdf5_dataset_file_handler.py)
- [source/isaaclab/isaaclab/utils/dict.py](source/isaaclab/isaaclab/utils/dict.py)
- [source/isaaclab/test/cli/test_test_orchestrator_result_handling.py](source/isaaclab/test/cli/test_test_orchestrator_result_handling.py)
- [source/isaaclab/test/install_ci/Dockerfile.installci](source/isaaclab/test/install_ci/Dockerfile.installci)
- [source/isaaclab/test/install_ci/conftest.py](source/isaaclab/test/install_ci/conftest.py)
- [source/isaaclab/test/install_ci/misc/cartpole_training_smoke.py](source/isaaclab/test/install_ci/misc/cartpole_training_smoke.py)
- [source/isaaclab/test/install_ci/pytest.ini](source/isaaclab/test/install_ci/pytest.ini)
- [source/isaaclab/test/utils/test_configclass.py](source/isaaclab/test/utils/test_configclass.py)
- [source/isaaclab/test/utils/test_dict.py](source/isaaclab/test/utils/test_dict.py)
- [source/isaaclab/test/utils/test_episode_data.py](source/isaaclab/test/utils/test_episode_data.py)
- [source/isaaclab/test/utils/test_hdf5_dataset_file_handler.py](source/isaaclab/test/utils/test_hdf5_dataset_file_handler.py)
- [tools/conftest.py](tools/conftest.py)
- [tools/hang_dump.py](tools/hang_dump.py)
- [tools/run_install_ci.py](tools/run_install_ci.py)
- [tools/test_crash_journal.py](tools/test_crash_journal.py)
- [tools/test_settings.py](tools/test_settings.py)
- [tools/verify_warp_cache.py](tools/verify_warp_cache.py)

</details>



This page details the continuous integration and continuous deployment (CI/CD) pipelines utilized by Isaac Lab. These pipelines are implemented primarily using GitHub Actions workflows that orchestrate building, testing, and publishing Isaac Lab artifacts across various configurations and runtime environments. The pipelines include build and test matrices, docker image publishing and caching in Amazon ECR, Python wheel building, license compliance checks, installation integration tests, and multi-GPU runners.

---

## Scope and Purpose

The CI/CD pipelines maintain Isaac Lab's code quality, reproducibility, and release management across multi-backend physics simulations (`isaaclab_physx`, `isaaclab_ov`, `isaaclab_newton`) and various hardware architectures (x86, ARM, Windows). They automate:

- Building and verifying Docker images aligned to Isaac Sim base images [`.github/workflows/build.yaml:55-171`](), [`.github/workflows/config.yaml:1-14]()`
- Running tests selectively and in parallel across package subsets using custom pytest orchestration [`.github/actions/run-package-tests/action.yml:1-178`](), [`tools/conftest.py:1-175]()`
- Publishing images and caching layers in Amazon ECR [`.github/actions/ecr-build-push-pull/action.yml:1-165]()`
- Managing installation CI workflows for wheel, source, and container setups on x86, ARM (`aarch64`), and Windows [`.github/workflows/install-ci.yml:1-188]()`
- Nightly updates of Isaac Sim base image digests [`.github/workflows/nightly-isaacsim-image.yml:1-172]()`

---

## 1. Workflow Structure and Triggering

Isaac Lab's CI workflows (`build.yaml`, `install-ci.yml`, `nightly-isaacsim-image.yml`) are triggered by pushes, pull requests (often gated by labels like `ci:run-docker`), schedules, or manual dispatches [`.github/workflows/build.yaml:57-89`](), [`.github/workflows/install-ci.yml:7-25`](), [`.github/workflows/nightly-isaacsim-image.yml:19-30]()`.

Concurrency controls ensure that parallel runs on the same PR or ref are managed, with `cancel-in-progress` enabled for specific pull request events [`.github/workflows/build.yaml:83-89`](), [`.github/workflows/install-ci.yml:26-29]()`.

The `changes` job in `build.yaml` and `install-ci.yml` performs path-based filtering to detect modified source code, docker files, tools, or dependencies, avoiding unnecessary runner allocations [`.github/workflows/build.yaml:100-135`](), [`.github/workflows/install-ci.yml:35-126]()`.

Sources: [`.github/workflows/build.yaml:55-135`](), [`.github/workflows/install-ci.yml:7-126`](), [`.github/workflows/nightly-isaacsim-image.yml:17-30]()`

---

## 2. Configuration Resolution (`config.yaml`)

Shared CI image parameters—such as `isaacsim_image_name`, `isaacsim_image_tag` (pinned via multi-arch manifest list digest), `isaaclab_image_name`, and `ovphysx_wheelhouse_image`—are centralized in `.github/workflows/config.yaml` [`.github/workflows/config.yaml:1-14]()`.

At runtime, the `config` job uses `yq` to parse `config.yaml` and export these values as job outputs for downstream container builds and test matrices [`.github/workflows/build.yaml:136-160]()`. The nightly update workflow (`nightly-isaacsim-image.yml`) automatically queries the registry for the latest immutable manifest digest of `latest-release-6-3` and opens a draft PR when updates occur [`.github/workflows/nightly-isaacsim-image.yml:83-172]()`.

Sources: [`.github/workflows/config.yaml:1-14`](), [`.github/workflows/build.yaml:136-160`](), [`.github/workflows/nightly-isaacsim-image.yml:83-172]()`

---

## 3. Docker Image Build, Caching, and ECR Actions

Container images are managed using custom composite actions that handle ECR authentication, layer caching, and verification.

### 3.1 ECR Build-Push-Pull Action (`ecr-build-push-pull`)
The action `ecr-build-push-pull` implements layer caching and image reuse [`.github/actions/ecr-build-push-pull/action.yml:6-66`]()):
1. Sets up temporary Docker configuration with credential store bypasses [`.github/actions/ecr-build-push-pull/action.yml:79-83]()`.
2. Resolves the ECR URL via inputs, `ECR_CACHE_URL` environment variables, or AWS SSM parameter store `/github-runner/<instance-id>/ecr-cache-url` [`.github/actions/ecr-build-push-pull/action.yml:89-133]()`.
3. Performs AWS ECR login and evaluates tag existence [`.github/actions/ecr-build-push-pull/action.yml:139-165]()`.

Sources: [`.github/actions/ecr-build-push-pull/action.yml:1-165]()`

---

## 4. Test Orchestration and Pytest Infrastructure

Test suites inside the container are coordinated by `tools/conftest.py` and configured via `tools/test_settings.py` [`.github/workflows/build.yaml:29-50`](), [`tools/conftest.py:1-175`](), [`tools/test_settings.py:1-157]()`.

### 4.1 Test Settings and Timeouts (`tools/test_settings.py`)
`tools/test_settings.py` defines default and per-test timeouts (`PER_TEST_TIMEOUTS`), worker counts (`PYTEST_WORKERS`), exclusive tests (`EXCLUSIVE_TESTS`), cuRobo integration tests (`CUROBO_TESTS`), and quarantined test lists (`QUARANTINED_TESTS`) [`tools/test_settings.py:15-157]()`.

### 4.2 Conftest and Crash Diagnostics (`tools/conftest.py`)
`tools/conftest.py` implements robust process supervision, startup hang detection (`STARTUP_DEADLINE`), JUnit XML report generation, and exit code mapping [`tools/conftest.py:48-168]()`:
- `resolve_exit_code()` computes exit codes based on failure modes (`EXIT_CRASHED`, `EXIT_TIMEOUT`, `EXIT_STARTUP_HANG`, `EXIT_TESTS_FAILED`) [`tools/conftest.py:140-168]()`.
- Integrates stack dump collection via `hang_dump.py` and crash reporting via `crash_journal.py` [`tools/conftest.py:26-30]()`.

Sources: [`tools/test_settings.py:1-157`](), [`tools/conftest.py:1-175]()`

---

## 5. Composite Action: `run-tests` and `run-package-tests`

Test execution composite actions (`.github/actions/run-tests/action.yml` and `.github/actions/run-package-tests/action.yml`) wrap the container lifecycle [`.github/actions/run-tests/action.yml:1-169`](), [`.github/actions/run-package-tests/action.yml:1-178`]()].
The script `run_tests.sh` handles signal trapping (`HUP`, `INT`, `TERM`), environment variable forwarding (`OMNI_KIT_ACCEPT_EULA`, `ISAAC_SIM_HEADLESS`), container naming, and cleanup [`.github/actions/run-tests/run_tests.sh:1-186]().

Sources: [`.github/actions/run-tests/action.yml:1-169`](), [`.github/actions/run-package-tests/action.yml:1-178`](), [`.github/actions/run-tests/run_tests.sh:1-186]()`

---

## 6. Installation CI and Multi-Platform Runners

The `install-ci.yml` workflow verifies installation integrity across x86, ARM (`aarch64`), and Windows self-hosted runners [`.github/workflows/install-ci.yml:1-188]()`.
- `install-tests-x86` and `install-tests-arm` run inside GPU-enabled Docker runners [`.github/workflows/install-ci.yml:127-169]()`.
- `install-tests-windows` executes natively on Windows runners [`.github/workflows/install-ci.yml:179-188]()`.
- Performs runner health checks and page-cache drops on ARM runners to prevent CUDA initialization memory exhaustion [`.github/workflows/install-ci.yml:159-175]()`.

Sources: [`.github/workflows/install-ci.yml:1-188]()`

---

## 7. Natural Language to Code Entity Mapping

### Diagram 1: CI Workflow Architecture to Code Entities
```mermaid
flowchart TD
    BuildWorkflow["Build Workflow\n.github/workflows/build.yaml"] -->|Loads Config| ConfigJob[Config Job\nyq parser]
    ConfigJob -->|Reads| ConfigFile["Config File\n.github/workflows/config.yaml"]
    BuildWorkflow -->|Builds Image| ECRAction["ECR Build Action\n.github/actions/ecr-build-push-pull"]
    BuildWorkflow -->|Runs Tests| RunPkg["Run Package Tests Action\n.github/actions/run-package-tests"]
    RunPkg -->|Executes Shell| RunTestsScript["Test Runner Script\n.github/actions/run-tests/run_tests.sh"]
    RunTestsScript -->|Invokes Pytest| Conftest["Pytest Orchestrator\ntools/conftest.py"]
    Conftest -->|Reads Settings| TestSettings["Test Settings\ntools/test_settings.py"]
```
Sources: [`.github/workflows/build.yaml:55-171`](), [`.github/workflows/config.yaml:1-14`](), [`.github/actions/ecr-build-push-pull/action.yml:6-66`](), [`.github/actions/run-package-tests/action.yml:1-178`](), [`.github/actions/run-tests/run_tests.sh:1-46`](), [`tools/conftest.py:26-30`](), [`tools/test_settings.py:15-59]()`

### Diagram 2: Test Orchestration and Failure Handling Data Flow
```mermaid
sequenceDiagram
    participant GH as GitHub Actions Runner
    participant Script as run_tests.sh
    participant Pytest as pytest (tools/conftest.py)
    participant Settings as test_settings.py
    participant Diagnostics as hang_dump.py / crash_journal.py

    GH->>Script: Execute container test job
    Script->>Pytest: Launch test file with environment variables
    Pytest->>Settings: Query per-test timeout and worker configuration
    alt Startup Hang or Timeout Exceeded
        Pytest->>Diagnostics: Trigger hang dump and crash report generation
        Diagnostics-->>Pytest: Write diagnostic artifacts to tests/hang-dumps/
        Pytest-->>Script: Resolve exit code (EXIT_TIMEOUT / EXIT_STARTUP_HANG)
        Script-->>GH: Fail workflow job and upload JUnit reports
    else Successful Completion
        Pytest-->>Script: Write JUnit XML report (EXIT_SUCCESS)
        Script-->>GH: Report success and archive artifacts
    end
```
Sources: [`.github/actions/run-tests/run_tests.sh:47-60`](), [`tools/conftest.py:48-168`](), [`tools/test_settings.py:15-86]()`

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/multi-gpu/multi_gpu_host_launcher.sh](.github/actions/multi-gpu/multi_gpu_host_launcher.sh)
- [.github/actions/multi-gpu/multi_gpu_shard_runner.sh](.github/actions/multi-gpu/multi_gpu_shard_runner.sh)
- [.github/actions/run-package-tests/action.yml](.github/actions/run-package-tests/action.yml)
- [.github/actions/run-package-tests/warp_cache_inventory.py](.github/actions/run-package-tests/warp_cache_inventory.py)
- [.github/actions/run-tests/action.yml](.github/actions/run-tests/action.yml)
- [.github/actions/run-tests/run_tests.sh](.github/actions/run-tests/run_tests.sh)
- [.github/actions/warp-cache-key/action.yml](.github/actions/warp-cache-key/action.yml)
- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/shoelace/shoelace_constants.py](source/isaaclab_tasks/isaaclab_tasks/contrib/shoelace/shoelace_constants.py)
- [source/isaaclab_tasks/isaaclab_tasks/contrib/shoelace/shoelace_physics.py](source/isaaclab_tasks/isaaclab_tasks/contrib/shoelace/shoelace_physics.py)
- [source/isaaclab_tasks/test/contrib/contrib_env_test_utils.py](source/isaaclab_tasks/test/contrib/contrib_env_test_utils.py)
- [source/isaaclab_tasks/test/contrib/stack/test_so101_pose_ik.py](source/isaaclab_tasks/test/contrib/stack/test_so101_pose_ik.py)
- [source/isaaclab_tasks/test/contrib/test_shoelace.py](source/isaaclab_tasks/test/contrib/test_shoelace.py)
- [source/isaaclab_tasks/test/contrib/test_ur10_particle_push_env_cfg.py](source/isaaclab_tasks/test/contrib/test_ur10_particle_push_env_cfg.py)
- [source/isaaclab_tasks/test/core/test_environments_isaacsim_physx.py](source/isaaclab_tasks/test/core/test_environments_isaacsim_physx.py)
- [source/isaaclab_tasks/test/core/test_environments_newton.py](source/isaaclab_tasks/test/core/test_environments_newton.py)
- [source/isaaclab_tasks/test/core/test_environments_ovphysx.py](source/isaaclab_tasks/test/core/test_environments_ovphysx.py)
- [source/isaaclab_tasks/test/env_test_utils.py](source/isaaclab_tasks/test/env_test_utils.py)
- [tools/conftest.py](tools/conftest.py)
- [tools/test_settings.py](tools/test_settings.py)
- [tools/verify_warp_cache.py](tools/verify_warp_cache.py)

</details>



## Purpose and Scope

This page details the technical infrastructure supporting automated testing in Isaac Lab, covering the pytest-based test suites, the `conftest.py` orchestrator with its custom timeout and hang-dump mechanisms, test subsets, environment test utilities (`env_test_utils.py` and `contrib_env_test_utils.py`), rendering and golden-image validation, multi-GPU sharding, and running tests locally or within CI containers.

The testing infrastructure ensures robust verification of core components, simulation environments, physics backends (PhysX, OVPhysX, Newton), and rendering pipelines, enabling high code quality and continuous integration guarding for this complex robotics simulation framework.

Sources: `tools/conftest.py:1-40](), [source/isaaclab_tasks/test/env_test_utils.py:1-35]()`

---

## Pytest Suites and Test Organization

Isaac Lab uses `pytest` as its primary test framework. Test code is distributed across the codebase, residing mainly under `source/isaaclab/test`, task-specific suites under `source/isaaclab_tasks/test`, and benchmarks under `scripts/benchmarks`.

Tests are organized into distinct functional categories:
- **Unit Tests**: Verify core functionality of sensors, assets (`Articulation`, `RigidObject`), physics contexts, and simulation lifecycle.
- **Integration Tests**: Validate manager-based RL environments and task suites across physics backends such as `isaacsim_physx` [source/isaaclab_tasks/test/core/test_environments_isaacsim_physx.py:30-34]() and `newton_mjwarp` [source/isaaclab_tasks/test/core/test_environments_newton.py:28-31]().
- **Smoke Tests**: Validate contributed environments via `contrib_env_test_utils.py`, grouped by runtime requirements (`kitless`, `kit`, `kit_cameras`) [source/isaaclab_tasks/test/contrib/contrib_env_test_utils.py:1-17]().
- **Performance and Benchmark Tests**: Measure startup performance, robot loading, and RL training throughput.
- **Quarantined and Exclusive Tests**: Handle unstable or resource-intensive integration tests by isolating them into dedicated execution paths [tools/test_settings.py:88-144]().

To ensure independent test execution environments (such as isolated Kit app instantiations and clean singleton states), test collection is overridden at the root using `pytest_ignore_collect`, forcing individual test files to run in separate processes [tools/conftest.py:36-38]().

Sources: `tools/conftest.py:36-38](), [source/isaaclab_tasks/test/core/test_environments_isaacsim_physx.py:30-39](), [source/isaaclab_tasks/test/core/test_environments_newton.py:28-35](), [source/isaaclab_tasks/test/contrib/contrib_env_test_utils.py:1-17](), [tools/test_settings.py:88-144]()`

---

## Conftest Orchestration with Timeouts and Hang Dumps

Test execution is orchestrated by `tools/conftest.py`, which implements sophisticated timeout management, hang detection via stack dumps, retries, and exit code routing.

```mermaid
%% Diagram: Test File Orchestration and Hang Detection Data Flow
flowchart TD
    Start["pytest execution starts"] --> Subprocess["Spawn individual test file process via tools/_file_scheduler.py"]
    Subprocess --> Monitor["Stream stdout/stderr using _readable() in tools/conftest.py"]
    Monitor --> CheckTimeout{"Hard timeout or startup deadline exceeded?"}
    CheckTimeout -- "No" --> Completed["Test file completes successfully"]
    CheckTimeout -- "Yes" --> HangDump1["Trigger hang_dump.py / faulthandler (Pass 1)"]
    HangDump1 --> WaitGrace["Wait HANG_DUMP_GRACE (3s)"]
    WaitGrace --> HangDump2["Trigger second hang dump (Pass 2)"]
    HangDump2 --> KillProc["Forcefully terminate unresponsive process"]
    KillProc --> ExitCode["Resolve exit code via resolve_exit_code()"]
    
    style Subprocess stroke-dasharray: 5 5
    style HangDump1 stroke-dasharray: 5 5
    style HangDump2 stroke-dasharray: 5 5
```
Sources for Diagram: `tools/conftest.py:48-168](), [tools/conftest.py:171-175]()`

### Timeout Configuration and Settings
Timeouts are centrally managed in `tools/test_settings.py`. A global `DEFAULT_TIMEOUT` (e.g., `1000` seconds) applies to tests, while specific heavy integration suites override this in `PER_TEST_TIMEOUTS` (e.g., `test_environments_isaacsim_physx.py` is allocated `10000` seconds) [tools/test_settings.py:15-55](). Startup phases involving external Git asset downloads use `PER_TEST_STARTUP_TIMEOUTS` [tools/test_settings.py:64-70](). Additionally, the first camera-enabled test receives a `COLD_CACHE_BUFFER` to accommodate initial shader compilation overhead [tools/conftest.py:41-46]().

### Hang Detection and Diagnostics
The orchestrator enforces a `STARTUP_DEADLINE` (default `120` seconds) to detect initialization stalls [tools/conftest.py:48-59](). If a process exceeds its hard timeout, `conftest.py` invokes stack tracing passes (`HANG_DUMP_PASSES`) separated by grace intervals (`HANG_DUMP_GRACE`) to capture whether the process is wedged or slowly progressing before termination [tools/conftest.py:104-116](). Renderer logs are persisted to `tests/ovrtx-logs` and stack dumps to `tests/hang-dumps` for CI artifact collection [tools/conftest.py:73-87]().

### Exit Code Semantics
To ensure precise CI failure analysis, `tools/conftest.py` maps distinct failure modes to specific exit codes via `resolve_exit_code()`:
- `EXIT_TESTS_FAILED` (`1`): Failing test assertions [tools/conftest.py:118-119]()
- `EXIT_CRASHED` (`20`): Process terminated unexpectedly without generating a report [tools/conftest.py:121-122]()
- `EXIT_TIMEOUT` (`21`): Test file exceeded its hard timeout limit [tools/conftest.py:124-125]()
- `EXIT_STARTUP_HANG` (`22`): Test file failed to complete startup within `STARTUP_DEADLINE` [tools/conftest.py:127-128]()

Sources: `tools/test_settings.py:15-70](), [tools/conftest.py:41-168]()`

---

## Test Subsets, Filtering, and Sharding

To optimize execution across heterogeneous GPU runners, Isaac Lab provides robust test partitioning and filtering mechanisms:

- **Exclusive Tests**: Test files listed in `EXCLUSIVE_TESTS` (such as performance benchmarks) run entirely alone without concurrent test processes to protect wall-clock assertions [tools/test_settings.py:88-95]().
- **Pytest Workers (`PYTEST_WORKERS`)**: Long-running integration suites split their internal tests across multiple `pytest-xdist` workers within a dedicated process slot [tools/test_settings.py:72-86]().
- **Specialized Markers and Subsets**: CUROBO and SkillGen tests are partitioned into `CUROBO_TESTS` to run exclusively in dedicated CI jobs equipped with motion planning dependencies [tools/test_settings.py:97-116](). Contributed environment smoke tests are grouped via `CONTRIB_ENVIRONMENT_TESTS` [tools/test_settings.py:118-127](), and unstable checks are isolated in `QUARANTINED_TESTS` [tools/test_settings.py:129-144]().
- **Multi-GPU Sharding**: Inside containerized runner environments, `.github/actions/multi-gpu/multi_gpu_shard_runner.sh` dynamically discovers available GPUs/MIG slices via `nvidia-smi -L` [.github/actions/multi-gpu/multi_gpu_shard_runner.sh:50-59]() and spawns parallel test subshells assigned to distinct CUDA devices (`ISAACLAB_TEST_DEVICES`) [.github/actions/multi-gpu/multi_gpu_shard_runner.sh:84-124]().

```mermaid
%% Diagram: Multi-GPU Shard Orchestration Space to Code Entity Mapping
flowchart TD
    HostLauncher[".github/actions/multi-gpu/multi_gpu_host_launcher.sh"] -->|"Spawns container with --gpus all"| ShardRunner[".github/actions/multi-gpu/multi_gpu_shard_runner.sh"]
    ShardRunner -->|"Query hardware"| NvidiaSmi["nvidia-smi -L"]
    ShardRunner -->|"Cross-check device count"| TorchCount["torch.cuda.device_count()"]
    ShardRunner -->|"Launch parallel subshells"| ShardSubshell["pytest execution per CUDA device"]
    ShardSubshell -->|"Isolate environment"| HomeDir["HOME=/tmp/isaaclab-ci-home-${name}"]
    ShardSubshell -->|"Isolate target mask"| TestDevices["ISAACLAB_TEST_DEVICES=0001"]
    ShardSubshell -->|"Tee output"| LogFile["/shard-logs/cuda-${name}.log"]

    style ShardRunner stroke-dasharray: 5 5
    style ShardSubshell stroke-dasharray: 5 5
```
Sources for Diagram: [.github/actions/multi-gpu/multi_gpu_shard_runner.sh:50-125]()

Sources: `tools/test_settings.py:72-144](), [.github/actions/multi-gpu/multi_gpu_shard_runner.sh:1-134]()`

---

## Environment Test Utilities and Contributed Smoke Tests

Environment-level test suites leverage shared utility modules to standardize testing across manager-based RL tasks.

### Core Environment Utilities (`env_test_utils.py`)
The `source/isaaclab_tasks/test/env_test_utils.py` module exposes helper functions for dynamic task discovery and simulation state management:
- `setup_environment()`: Scans `gym.registry` for registered task IDs containing `"Isaac"`, filtering by agent topology (`multi_agent`), physics preset requirements (`physics_preset_name`), and package tier (`tier="core"` or `"contrib"`). It disables Weights & Biases telemetry (`WANDB_DISABLED="true"`) and applies skip marks to known fragile tasks (`SKIP_TASKS`) [source/isaaclab_tasks/test/env_test_utils.py:60-134]().
- `_fire_all_interval_events_once()`: Forces interval-mode event terms in the `EventManager` to trigger immediately by passing a large time delta (`dt=1e9`), verifying domain randomization logic without waiting for time thresholds [source/isaaclab_tasks/test/env_test_utils.py:136-158]().
- `_configure_osc_smoke_actions()`: Intercepts operational-space controller actions during random sampling to ensure pose quaternions remain normalized and valid [source/isaaclab_tasks/test/env_test_utils.py:160-172]().

### Contributed Environment Smoke Tests (`contrib_env_test_utils.py`)
Contributed tasks under `isaaclab_tasks.contrib` are validated using `source/isaaclab_tasks/test/contrib/contrib_env_test_utils.py` [source/isaaclab_tasks/test/contrib/contrib_env_test_utils.py:1-17](). The module determines whether an environment requires full Isaac Sim rendering (`kit_cameras`), physics-only Kit startup (`kit`), or lightweight execution (`kitless`) by validating launch requirements via `validate_launch()` [source/isaaclab_tasks/test/contrib/contrib_env_test_utils.py:55-62](). It samples environments by task package and robot directory to ensure broad test coverage without redundant combinatorial explosion [source/isaaclab_tasks/test/contrib/contrib_env_test_utils.py:81-105]().

Sources: `source/isaaclab_tasks/test/env_test_utils.py:60-172](), [source/isaaclab_tasks/test/contrib/contrib_env_test_utils.py:1-105]()`

---

## Rendering and Golden-Image Tests

Rendering verification ensures visual fidelity across backend integrations (`isaacsim_physx`, `ovphysx`, `newton_mjwarp`) and visualizer extensions.

- **Golden-Image Comparison**: Dedicated rendering tests launch Isaac Lab applications, capture camera view buffers, and compare them against stored golden reference images to detect regressions in shaders, lighting, asset materials, and camera sensors.
- **Renderer Log Collection**: Diagnostic logs produced by the `OVRTX` renderer are captured and stored under `tests/ovrtx-logs/` alongside test process crash reports, providing deep inspection capabilities for shader compilation or raytracing pipeline faults during CI runs [tools/conftest.py:73-79]().
- **Shader Caching**: To mitigate heavy cold-start compilation penalties on CI runners, workflow actions manage persistent Warp and OVRTX shader caches (`WARP_CACHE_PATH`, `OVRTX_SHADER_CACHE_HOST_DIR`) [.github/actions/run-tests/action.yml:105-114]().

Sources: `tools/conftest.py:73-79](), [.github/actions/run-tests/action.yml:105-114]()`

---

## Local Test Execution and CI Integration

Developers can run tests locally or replicate CI test runner pipelines using containerized environments.

### Local Execution via pytest
Running tests locally is supported directly through `uv run` commands or wrapper scripts:
```bash
docker run -it --rm --gpus all --network=host --entrypoint bash \
  -e OMNI_KIT_ACCEPT_EULA=yes -e ACCEPT_EULA=Y -e ISAAC_SIM_HEADLESS=1 \
  -v "$PWD":/workspace/isaaclab isaac-lab-base:latest \
  -c 'cd /workspace/isaaclab && uv run --no-sync isaaclab -p -m pytest tools -v'
```
*(Reference: `.github/workflows/build.yaml` local debugging tips [.github/workflows/build.yaml:43-50]().)*

### CI Workflow Architecture (`build.yaml` and Action Runners)
GitHub Actions workflows coordinate testing on pull requests and protected branch pushes [.github/workflows/build.yaml:55-69](). 
- **Change Detection**: The `changes` job inspects modified source files (`source/`, `tools/`, `apps/`, `conftest.py`, `uv.lock`) to selectively trigger required test matrices and cache warmers [.github/workflows/build.yaml:100-135]().
- **Test Actions**: The composite action `.github/actions/run-tests/action.yml` orchestrates container execution [:.github/actions/run-tests/action.yml:1-138](), delegating container lifecycle management, signal trapping (`HUP`, `INT`, `TERM`), and environment variable passthrough to `.github/actions/run-tests/run_tests.sh` [.github/actions/run-tests/run_tests.sh:1-58]().

Sources: `.github/workflows/build.yaml:43-135](), [.github/actions/run-tests/action.yml:1-138](), [.github/actions/run-tests/run_tests.sh:1-58]()`

---

# Sources

- `tools/conftest.py:1-1770`
- `tools/test_settings.py:1-147`
- `source/isaaclab_tasks/test/env_test_utils.py:1-407`
- `source/isaaclab_tasks/test/contrib/contrib_env_test_utils.py:1-113`
- `.github/workflows/build.yaml:1-173`
- `.github/actions/run-tests/action.yml:1-169`
- `.github/actions/run-tests/run_tests.sh:1-186`
- `.github/actions/multi-gpu/multi_gpu_shard_runner.sh:1-134`
- `source/isaaclab_tasks/test/core/test_environments_isaacsim_physx.py:1-40`
- `source/isaaclab_tasks/test/core/test_environments_newton.py:1-36`

---

# Page: Benchmarking and Performance

# Benchmarking and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/features/multi_gpu.rst](docs/source/features/multi_gpu.rst)
- [scripts/benchmarks/benchmark_view_comparison.py](scripts/benchmarks/benchmark_view_comparison.py)
- [scripts/benchmarks/benchmark_xform_prim_view.py](scripts/benchmarks/benchmark_xform_prim_view.py)
- [source/isaaclab/isaaclab/benchmark/dispatch.py](source/isaaclab/isaaclab/benchmark/dispatch.py)
- [source/isaaclab/isaaclab/benchmark/distributed.py](source/isaaclab/isaaclab/benchmark/distributed.py)
- [source/isaaclab/isaaclab/benchmark/entrypoints/backends/rl_games/benchmark_play_rl_games.py](source/isaaclab/isaaclab/benchmark/entrypoints/backends/rl_games/benchmark_play_rl_games.py)
- [source/isaaclab/isaaclab/benchmark/entrypoints/backends/rl_games/benchmark_train_rl_games.py](source/isaaclab/isaaclab/benchmark/entrypoints/backends/rl_games/benchmark_train_rl_games.py)
- [source/isaaclab/isaaclab/benchmark/entrypoints/backends/rsl_rl/benchmark_play_rsl_rl.py](source/isaaclab/isaaclab/benchmark/entrypoints/backends/rsl_rl/benchmark_play_rsl_rl.py)
- [source/isaaclab/isaaclab/benchmark/entrypoints/backends/rsl_rl/benchmark_train_rsl_rl.py](source/isaaclab/isaaclab/benchmark/entrypoints/backends/rsl_rl/benchmark_train_rsl_rl.py)
- [source/isaaclab/isaaclab/benchmark/entrypoints/backends/sb3/benchmark_play_sb3.py](source/isaaclab/isaaclab/benchmark/entrypoints/backends/sb3/benchmark_play_sb3.py)
- [source/isaaclab/isaaclab/benchmark/entrypoints/backends/sb3/benchmark_train_sb3.py](source/isaaclab/isaaclab/benchmark/entrypoints/backends/sb3/benchmark_train_sb3.py)
- [source/isaaclab/isaaclab/benchmark/entrypoints/backends/skrl/benchmark_play_skrl.py](source/isaaclab/isaaclab/benchmark/entrypoints/backends/skrl/benchmark_play_skrl.py)
- [source/isaaclab/isaaclab/benchmark/entrypoints/backends/skrl/benchmark_train_skrl.py](source/isaaclab/isaaclab/benchmark/entrypoints/backends/skrl/benchmark_train_skrl.py)
- [source/isaaclab/isaaclab/benchmark/entrypoints/multigpu.py](source/isaaclab/isaaclab/benchmark/entrypoints/multigpu.py)
- [source/isaaclab/isaaclab/benchmark/entrypoints/runtime.py](source/isaaclab/isaaclab/benchmark/entrypoints/runtime.py)
- [source/isaaclab/isaaclab/benchmark/entrypoints/startup.py](source/isaaclab/isaaclab/benchmark/entrypoints/startup.py)
- [source/isaaclab/isaaclab/sim/views/xform_prim_view.py](source/isaaclab/isaaclab/sim/views/xform_prim_view.py)
- [source/isaaclab/test/benchmark/test_api.py](source/isaaclab/test/benchmark/test_api.py)
- [source/isaaclab/test/benchmark/test_distributed.py](source/isaaclab/test/benchmark/test_distributed.py)
- [source/isaaclab/test/benchmark/test_multigpu_launcher.py](source/isaaclab/test/benchmark/test_multigpu_launcher.py)
- [source/isaaclab/test/sim/test_views_xform_prim.py](source/isaaclab/test/sim/test_views_xform_prim.py)

</details>



This page provides a detailed technical overview of the benchmarking and performance infrastructure within Isaac Lab. It covers the design and implementation of the `isaaclab.benchmark` package, including schemas, capture utilities, recorders, metrics, dispatch mechanisms, per-framework benchmark entrypoints, multi-GPU scaling benchmarks, and renderer/view benchmarking tooling.

---

## 1. Purpose and Scope

Benchmarking in Isaac Lab is designed to:

- Measure runtime performance of simulations, including environment stepping, physics, and rendering across multi-backend architectures.
- Quantify training throughput and evaluation performance for supported Reinforcement Learning (RL) frameworks (RSL-RL, RL-Games, SKRL, Stable-Baselines3).
- Measure multi-GPU and multi-node training scaling behavior using dedicated startup, runtime, and training benchmarks [docs/source/features/multi_gpu.rst:122-144]().
- Provide extensible tooling for capturing resource usage (CPU, GPU, memory) and temporal metrics with standardized Pydantic schemas.

Sources:
- `docs/source/features/multi_gpu.rst:1-144`()

---

## 2. The `isaaclab.benchmark` Package Architecture

The core benchmarking functionality resides in the `isaaclab.benchmark` namespace, organized into modular submodules:

- **`schema.py`:** Defines typed Pydantic data schemas for benchmark results, runtime bundles, training bundles, and play bundles.
- **`capture.py`:** Provides timing utilities and context managers for capturing wall-clock and event timestamps.
- **`recorders/`:** Implements system resource recorders (CPU, GPU, memory, versions) that sample statistics asynchronously during benchmarks.
- **`metrics.py`:** Contains calculation and formatting functions for performance metrics and log parsers for RL frameworks.
- **`dispatch.py`:** Supports dispatching benchmark entrypoints by RL framework or mode, managing common CLI parsing and result reporting.
- **`entrypoints/`:** Contains backend-specific benchmark logic for RL frameworks and modes like `runtime`, `play`, `training`, and `multigpu`.
- **`builders.py`:** Supplies high-level builders to construct benchmark data bundles and control measurement phases.
- **`stepping.py`:** Includes utilities to profile and measure simulation stepping time and render scope timings.

Sources:
- `source/isaaclab/isaaclab/benchmark/entrypoints/backends/rsl_rl/benchmark_train_rsl_rl.py:1-143`()
- `source/isaaclab/isaaclab/benchmark/entrypoints/backends/skrl/benchmark_train_skrl.py:1-53`()

---

## 3. Benchmark Data Flow and Execution Architecture

The execution flow of a benchmark run proceeds through distinct phases, from CLI invocation to structured JSON report generation:

1. **CLI Parsing & Preset Resolution:** User arguments are parsed via backend-specific `_parse_args` functions, combining Hydra presets and launcher arguments [source/isaaclab/isaaclab/benchmark/entrypoints/backends/rsl_rl/benchmark_play_rsl_rl.py:28-94]().
2. **Simulation Launch:** The simulation context starts via `launch_simulation()` [source/isaaclab/isaaclab/benchmark/entrypoints/backends/rsl_rl/benchmark_train_rsl_rl.py:175]().
3. **Monitor and Recorder Initialization:** A `BenchmarkMonitor` and background resource `Recorders` are attached to track hardware usage and wall-clock progression.
4. **Agent/Environment Integration:** Framework-specific runners (e.g., `OnPolicyRunner`, `SequentialTrainer`, `PPO`) are wrapped or monkey-patched to capture iteration metrics at rollout boundaries [source/isaaclab/isaaclab/benchmark/entrypoints/backends/skrl/benchmark_train_skrl.py:35-110](), [source/isaaclab/isaaclab/benchmark/entrypoints/backends/sb3/benchmark_train_sb3.py:33-87]().
5. **Aggregation & Serialization:** Collected metrics feed into `builders` to generate typed `BenchmarkResult` objects, serialized into JSON or specialized formats [source/isaaclab/isaaclab/benchmark/entrypoints/backends/rsl_rl/benchmark_play_rsl_rl.py:162-167]().

Title: "Benchmark Execution Data Flow"
```mermaid
graph TD
    CLI["User CLI and Hydra Args"] --> Parse["_parse_args()"]
    Parse --> Launch["launch_simulation()"]
    Launch --> Monitor["BenchmarkMonitor Initialization"]
    Monitor --> Recorders["Resource Recorders (CPU, GPU, RAM)"]
    Monitor --> Loop["Simulation & Training Loop"]
    Loop --> Patch["Rollout Boundary Hook (_patched_post / _on_rollout_end)"]
    Patch --> Metrics["Metric Capture & builders"]
    Metrics --> Bundle["BenchmarkResult Schema Bundle"]
    Bundle --> Output["JSON / OmniPerf / Osmo Export"]
```

Sources:
- `source/isaaclab/isaaclab/benchmark/entrypoints/backends/rsl_rl/benchmark_play_rsl_rl.py:28-167`()
- `source/isaaclab/isaaclab/benchmark/entrypoints/backends/skrl/benchmark_train_skrl.py:35-116`()
- `source/isaaclab/isaaclab/benchmark/entrypoints/backends/sb3/benchmark_train_sb3.py:33-87`()

---

## 4. Per-Framework Benchmark Entrypoints and Training/Play Adapters

Isaac Lab provides dedicated adapters for each supported RL library under `isaaclab.benchmark.entrypoints.backends.<framework>/`. Each adapter implements command-line parsers and run functions:

| Framework | Training Entry Point | Play Entry Point | Core Monitoring Mechanism |
|---|---|---|---|
| **RSL-RL** | `benchmark_train_rsl_rl.py` [source/isaaclab/isaaclab/benchmark/entrypoints/backends/rsl_rl/benchmark_train_rsl_rl.py:6]() | `benchmark_play_rsl_rl.py` [source/isaaclab/isaaclab/benchmark/entrypoints/backends/rsl_rl/benchmark_play_rsl_rl.py:6]() | Iteration timing wrapper and early-stop hooks |
| **RL-Games** | `benchmark_train_rl_games.py` [source/isaaclab/isaaclab/benchmark/entrypoints/backends/rl_games/benchmark_train_rl_games.py:6]() | `benchmark_play_rl_games.py` [source/isaaclab/isaaclab/benchmark/entrypoints/backends/rl_games/benchmark_play_rl_games.py:6]() | `IsaacAlgoObserver` and TensorBoard log parsers |
| **SKRL** | `benchmark_train_skrl.py` [source/isaaclab/isaaclab/benchmark/entrypoints/backends/skrl/benchmark_train_skrl.py:6]() | `benchmark_play_skrl.py` [source/isaaclab/isaaclab/benchmark/entrypoints/backends/skrl/benchmark_play_skrl.py:6]() | Custom `BenchmarkTrainer` subclass wrapping `SequentialTrainer` [source/isaaclab/isaaclab/benchmark/entrypoints/backends/skrl/benchmark_train_skrl.py:35-116]() |
| **Stable-Baselines3** | `benchmark_train_sb3.py` [source/isaaclab/isaaclab/benchmark/entrypoints/backends/sb3/benchmark_train_sb3.py:6]() | `benchmark_play_sb3.py` [source/isaaclab/isaaclab/benchmark/entrypoints/backends/sb3/benchmark_play_sb3.py:6]() | `_BenchmarkCallback` subclassing `BaseCallback` [source/isaaclab/isaaclab/benchmark/entrypoints/backends/sb3/benchmark_train_sb3.py:33-87]() |

Sources:
- `source/isaaclab/isaaclab/benchmark/entrypoints/backends/rsl_rl/benchmark_train_rsl_rl.py:6-143`()
- `source/isaaclab/isaaclab/benchmark/entrypoints/backends/skrl/benchmark_train_skrl.py:35-116`()
- `source/isaaclab/isaaclab/benchmark/entrypoints/backends/sb3/benchmark_train_sb3.py:33-87`()

---

## 5. Multi-GPU Scale Benchmarks

Multi-GPU jobs are launched across workstation GPUs or cluster nodes using `train_multigpu` or dedicated benchmark commands [docs/source/features/multi_gpu.rst:1-124](). Three core scaling benchmarks measure performance:

- **`startup_multigpu`:** Measures startup duration for rank 0 while all visible GPUs initialize identical workloads [docs/source/features/multi_gpu.rst:135-137]().
- **`runtime_multigpu`:** Measures standalone simulation throughput for rank 0 under full multi-GPU node saturation [docs/source/features/multi_gpu.rst:138-140]().
- **`training_multigpu`:** Measures global, synchronized training throughput across all ranks in lockstep [docs/source/features/multi_gpu.rst:141-143]().

Sources:
- `docs/source/features/multi_gpu.rst:1-195`()

---

## 6. Renderer and View Performance Benchmarks

In addition to RL training and play benchmarks, Isaac Lab provides performance benchmarking for batched transforms across different backends [scripts/benchmarks/benchmark_view_comparison.py:6-14]():

- **USD (`FrameView`):** Baseline transform operations via USD `XformCache` [scripts/benchmarks/benchmark_view_comparison.py:10]() on the host CPU with GPU transfer.
- **Fabric (`FrameView`):** GPU-accelerated array-backed operations via Omniverse Fabric [scripts/benchmarks/benchmark_view_comparison.py:11]().
- **Newton (`NewtonSiteFrameView`):** Warp-accelerated site kernel queries for the Newton physics backend [scripts/benchmarks/benchmark_view_comparison.py:12](), [scripts/benchmarks/benchmark_view_comparison.py:137-179]().
- **PhysX (`RigidBodyView`):** Reference tensor API measurements from PhysX [scripts/benchmarks/benchmark_view_comparison.py:13]().

Note that `XformPrimView` serves as a backward-compatibility alias for `FrameView` [source/isaaclab/isaaclab/sim/views/xform_prim_view.py:6-10]().

Sources:
- `source/isaaclab/isaaclab/sim/views/xform_prim_view.py:6-10`()
- `scripts/benchmarks/benchmark_view_comparison.py:6-188`()

---

## 7. Natural Language to Code Entity Mapping

The following diagrams bridge high-level benchmarking concepts and workflows to their concrete code entities, files, and classes.

Title: "Benchmarking Package Entity Mapping"
```mermaid
graph TD
    NaturalRuntime["Runtime Benchmark"] --> CodeRuntime["isaaclab.benchmark.entrypoints.runtime"]
    NaturalTraining["Training Benchmark Workflows"] --> CodeRSL["benchmark_train_rsl_rl.py"]
    NaturalTraining --> CodeSKRL["benchmark_train_skrl.py"]
    NaturalTraining --> CodeSB3["benchmark_train_sb3.py"]
    NaturalTraining --> CodeGames["benchmark_train_rl_games.py"]

    NaturalPlay["Play / Inference Benchmark"] --> PlayRSL["benchmark_play_rsl_rl.py"]
    NaturalPlay --> PlaySKRL["benchmark_play_skrl.py"]

    NaturalRecorders["Resource Recorders"] --> RecordersFile["isaaclab.benchmark.recorders"]
    NaturalSchema["Pydantic Schemas"] --> SchemaFile["isaaclab.benchmark.schema"]

    CodeSKRL --> TrainerClass["BenchmarkTrainer (SequentialTrainer)"]
    CodeSB3 --> CallbackClass["_BenchmarkCallback (BaseCallback)"]
```

Sources:
- `source/isaaclab/isaaclab/benchmark/entrypoints/backends/skrl/benchmark_train_skrl.py:35-116`()
- `source/isaaclab/isaaclab/benchmark/entrypoints/backends/sb3/benchmark_train_sb3.py:33-87`()

Title: "Multi-GPU and View Benchmarking Mapping"
```mermaid
graph TD
    MultiGPUScale["Multi-GPU Training Launcher"] --> TrainMultiGPU["train_multigpu (isaaclab.benchmark.distributed)"]
    MultiGPUScale --> BenchStartup["startup_multigpu"]
    MultiGPUScale --> BenchRuntime["runtime_multigpu"]
    MultiGPUScale --> BenchTraining["training_multigpu"]

    ViewBench["View & Transform Benchmarks"] --> ScriptView["benchmark_view_comparison.py"]
    ScriptView --> UsdView["FrameView (USD XformCache)"]
    ScriptView --> FabricView["FrameView (Fabric)"]
    ScriptView --> NewtonView["NewtonSiteFrameView"]
    ScriptView --> CompatAlias["XformPrimView -> FrameView (xform_prim_view.py)"]
```

Sources:
- `docs/source/features/multi_gpu.rst:122-165`()
- `source/isaaclab/isaaclab/sim/views/xform_prim_view.py:6-10`()
- `scripts/benchmarks/benchmark_view_comparison.py:6-188`()

---

# Page: Known Issues and Troubleshooting

# Known Issues and Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/concepts/schema_cfgs.rst](docs/source/concepts/schema_cfgs.rst)
- [docs/source/concepts/sensors/camera.rst](docs/source/concepts/sensors/camera.rst)
- [docs/source/how-to/make_fixed_prim.rst](docs/source/how-to/make_fixed_prim.rst)
- [docs/source/how-to/prepare_asset_for_newton.rst](docs/source/how-to/prepare_asset_for_newton.rst)
- [docs/source/how-to/write_articulation_cfg.rst](docs/source/how-to/write_articulation_cfg.rst)
- [docs/source/policy_deployment/02_gear_assembly/gear_assembly_policy.rst](docs/source/policy_deployment/02_gear_assembly/gear_assembly_policy.rst)
- [docs/source/policy_deployment/04_reach/reach_policy.rst](docs/source/policy_deployment/04_reach/reach_policy.rst)
- [docs/source/refs/issues.rst](docs/source/refs/issues.rst)
- [docs/source/refs/troubleshooting.rst](docs/source/refs/troubleshooting.rst)
- [scripts/tools/convert_instanceable.py](scripts/tools/convert_instanceable.py)
- [skills/user/convert-direct-to-manager/SKILL.md](skills/user/convert-direct-to-manager/SKILL.md)
- [skills/user/create-environments/SKILL.md](skills/user/create-environments/SKILL.md)
- [skills/user/create-environments/evaluations.md](skills/user/create-environments/evaluations.md)
- [skills/user/create-environments/examples.md](skills/user/create-environments/examples.md)
- [skills/user/migrate-2x-to-3x/SKILL.md](skills/user/migrate-2x-to-3x/SKILL.md)
- [skills/user/migrate-from-isaac-gym/reference.md](skills/user/migrate-from-isaac-gym/reference.md)
- [skills/user/setup-troubleshooting/SKILL.md](skills/user/setup-troubleshooting/SKILL.md)
- [skills/user/setup-troubleshooting/evaluations.md](skills/user/setup-troubleshooting/evaluations.md)
- [skills/user/setup-troubleshooting/reference.md](skills/user/setup-troubleshooting/reference.md)
- [skills/user/train-rl-agents/evaluations.md](skills/user/train-rl-agents/evaluations.md)
- [skills/user/train-rl-agents/examples.md](skills/user/train-rl-agents/examples.md)
- [skills/user/use-sensors-actuators/SKILL.md](skills/user/use-sensors-actuators/SKILL.md)

</details>



## Purpose and Scope

This document catalogs known issues in Isaac Lab, their root causes, and available workarounds across installation, rendering, physics backends, and assets. It also provides troubleshooting guidance for common problems encountered during development, deployment, and execution, arising from limitations in Isaac Sim, physics engines, or component integration.

Sources: `[docs/source/refs/issues.rst:1-15]()`, `[docs/source/refs/troubleshooting.rst:1-18]()`

---

## Physics and Simulation Issues

### Surface Grippers Require CPU Simulation

**Affects:** `physics=isaacsim_physx` surface-gripper tasks (e.g., UR10 Long/Short Suction, Galbot Right Arm Suction stacking tasks, and Mimic variants).

Surface grippers require CPU simulation. Pass `--device cpu` when running teleoperation. Zero and random agents preserve these tasks' CPU defaults when `--device` is omitted; explicit GPU overrides are unsupported.

Sources: `[docs/source/refs/issues.rst:16-28]()`

### GPU Articulation Solver Partition Aliasing

**Affects:** `physics=isaacsim_physx` on CUDA when `PhysxCfg.gpu_max_num_partitions > 1`.

The PhysX GPU articulation solver can corrupt articulation state when a scene contains more than 32 articulation instances and at least one articulation has more than 64 links, manifesting as runaway joint velocities or NaNs. 

**Workaround:** Set `PhysxCfg(gpu_max_num_partitions=1)`. Isaac Lab logs a warning for managed `isaaclab.assets.Articulation` assets when these conditions are detected.

Sources: `[docs/source/refs/issues.rst:29-43]()`

### Stale Values After Environment Reset

**Affects:** `physics=isaacsim_physx`, `physics=ovphysx`, and RTX-based renderers.

Writing root or joint states does not immediately run a full forward pass in PhysX due to bundled GPU kernel steps. Reading `isaaclab.assets.ArticulationData.body_link_pose_w` triggers a kinematic update, but RTX rendering sensors (cameras) are only refreshed during simulation steps, resulting in stale frames immediately after reset.

Sources: `[docs/source/refs/issues.rst:44-69]()`

### Exiting the Process and Event Call Errors

**Affects:** `physics=isaacsim_physx`.

Exiting with `Ctrl+C` may trigger `[Error] [omni.physx.plugin] Subscription cannot be changed during the event call.`, which is safe to ignore. On Windows, use `Ctrl+Break` or `Ctrl+fn+B`.

Sources: `[docs/source/refs/issues.rst:70-85]()`

### OpenUSD Crash with Collider-Rich Rigid Bodies

**Affects:** Kitless Newton workflows using OpenUSD releases earlier than 26.05, and Isaac Sim releases earlier than 6.1.

Thread-safety issues in `UsdPhysics.LoadUsdPhysicsFromRange` can cause segmentation faults during scene creation when multiple colliders belong to the same rigid body.

**Workaround:** Set `PXR_WORK_THREAD_LIMIT=1` before launching Python.

Sources: `[docs/source/refs/issues.rst:87-133]()`

### Closed-Loop Articulations on Kamino

**Affects:** `physics=newton_kamino`.

Robots with closed kinematic loops (e.g., Agility Digit) are not validated on `newton_kamino`.

Sources: `[docs/source/refs/issues.rst:134-144]()`

### Simulation Instability with Newly Imported Robots

**Affects:** PhysX and Newton backends.

Unconfigured simulation parameters on new assets lead to instability and NaNs propagating through reinforcement learning pipelines. Consult the Articulation and Robot Simulation Stability Guide.

Sources: `[docs/source/refs/troubleshooting.rst:125-136]()`

### GPU Buffer Capacity Errors

**Affects:** PhysX GPU pipeline.

Errors like `Physx error: the application need to increase the PxgDynamicsMemoryConfig` occur when scenes exceed preallocated GPU buffers.

**Solution:** Increase `gpu_found_lost_pairs_capacity` or `gpu_max_rigid_contact_count` in `PhysxCfg`.

Sources: `[docs/source/refs/troubleshooting.rst:156-170]()`

---

## Rendering and Sensor Issues

### Blank Initial Camera Frames

**Affects:** RTX-based renderers (`renderer=isaacsim_rtx`, `renderer=ovrtx`).

Camera sensors may produce blank initial frames on cold asset caches due to texture loading warm-up time.

Sources: `[docs/source/refs/issues.rst:145-158]`, `[docs/source/concepts/sensors/camera.rst:16-18]()`

### Instanceable Assets and Markers

**Affects:** Workflows using `UsdGeom.PointInstancer`.

Omniverse does not support physics or per-instance marker primitives properly on instanceable USD prims because physics properties reside in the shared asset prototype.

Sources: `[docs/source/refs/issues.rst:66-78]()`

---

## Installation, Imports, and Environment Issues

### Package Import Failures (`ModuleNotFoundError`)

A `ModuleNotFoundError` naming an Isaac Lab package usually indicates the command is not running within the Isaac Lab uv environment. Use `uv run python` or `uv run isaaclab`.

Sources: `[docs/source/refs/troubleshooting.rst:20-72]()`

### Isaac Sim Missing

`ModuleNotFoundError: No module named 'isaacsim'` requires installing Isaac Sim via `uv sync --extra isaacsim` or running Newton-based workflows without Kit.

Sources: `[docs/source/refs/troubleshooting.rst:73-93]()`

### Dependency Version Conflicts and GLIBC Requirements

Dependency warnings during pip/uv installs are generally benign if installation completes successfully. Isaac Sim pip packages require GLIBC 2.35 or newer (`ldd --version`).

Sources: `[docs/source/refs/troubleshooting.rst:94-118]()`

### GLIBCXX Version Conflicts

Importing `torch` or `tensorboard` prematurely can trigger `OSError: version 'GLIBCXX_3.4.30' not found` due to `libstdc++.so.6` mismatches. Instantiate `AppLauncher()` before importing torch modules.

Sources: `[docs/source/refs/issues.rst:107-114]()`

### Multi-GPU NCCL Memory Access Errors

Distributed training errors such as `CUDA error: an illegal memory access was encountered` from `ProcessGroupNCCL` can be resolved by exporting `NCCL_SHM_DISABLE=1`.

Sources: `[docs/source/features/multi_gpu.rst:127-156]()`

---

## Summary Troubleshooting Commands

| Command | Purpose |
|---------|---------|
| `uv run python -c "import isaaclab; print('ok')"` | Verify Isaac Lab imports in current environment |
| `uv run python scripts/environments/random_agent.py --task Isaac-Cartpole --num_envs 4` | Minimal environment reset and step smoke test |
| `uv run isaaclab train --rl_library rsl_rl --task Isaac-Cartpole --max_iterations 1` | Minimal training start verification |
| `export NCCL_SHM_DISABLE=1` | Fix NCCL illegal memory access in multi-GPU training |

Sources: `[docs/source/refs/troubleshooting.rst:27-60]()`

---

## Enabling PhysX Visual Debugger (OmniPVD)

Capture PhysX simulation data for debugging using OmniPVD:

```bash
uv run --extra isaacsim isaaclab demo zoo --physics isaacsim_physx --viz kit --kit_args "--/persistent/physics/omniPvdOvdRecordingDirectory=/tmp/ --/physics/omniPvdOutputEnabled=true"
```

Sources: `[docs/source/refs/troubleshooting.rst:137-154]()`

---

## How-to Guides Index

| Guide | Description |
|-------|-------------|
| [Creating an empty scene](how-to/create_empty) | Simple simulation launch and setup |
| [Spawning prims into the scene](how-to/spawn_prims) | Add lights, ground, and primitives |
| [Interacting with a rigid object](how-to/run_rigid_object) | Object manipulation basics |
| [Interacting with an articulation](how-to/run_articulation) | Joint commands and state handling |
| [Importing a new asset](how-to/import_new_asset) | URDF, MJCF, and mesh import workflows |
| [Spawning multiple assets](how-to/multi_asset_spawning) | Using collections and asset variants |
| [Creating a manager-based RL environment](how-to/create_manager_rl_env) | Building RL environments with managers |
| [Training with an RL agent](how-to/run_rl_training) | RL training lifecycle basics |
| [Recording Animations of Simulations](how-to/record_animation) | Capture physics simulations as USD animations |
| [Profiling Isaac Lab with Nsight Systems](how-to/profile_with_nsys) | Performance profiling for CPU/GPU bottlenecks |

Sources: `[docs/source/how-to/index.rst]()`

---

## Diagrams: From Concepts to Code Entities

### Physics Backend Code Entity Mapping

```mermaid
graph LR
    IsaacLab[IsaacLabFramework] --> PhysX["physxBackend"]
    IsaacLab --> OVPhysX["ovphysxBackend"]
    IsaacLab --> Newton["newtonBackend"]

    PhysX --> PhysxManager["isaaclab_physx.PhysxManager"]
    PhysX --> PhysxCfg["isaaclab_physx.PhysxCfg"]
    PhysxManager --> FabricSync["FabricSyncSystem"]
    PhysxManager --> OmniPVD["OmniPVDCollector"]

    OVPhysX --> OVPhysxManager["isaaclab_ov.OVPhysxManager"]

    Newton --> NewtonManager["isaaclab_newton.NewtonManager"]
    Newton --> NewtonCfg["isaaclab_newton.NewtonCfg"]
    Newton --> SolverVariants["MJWarp / XPBD / VBD"]

    PhysxCfg --> SimulationContext["isaaclab.sim.SimulationContext"]
    NewtonCfg --> SimulationContext
```

Sources: `[docs/source/refs/issues.rst:1-158]()`, `[docs/source/refs/troubleshooting.rst:1-163]()`

### Rendering Pipeline Code Entity Mapping

```mermaid
graph TB
    RendererSystem["RenderingSystem"]

    RendererSystem --> OVRTX["isaaclab_ov.OVRTXRendererCfg"]
    RendererSystem --> IsaacRTX["isaaclab_physx.IsaacRtxRendererCfg"]
    RendererSystem --> NewtonWarp["isaaclab_newton.NewtonWarpRendererCfg"]

    CameraSensor["isaaclab.sensors.Camera"] --> RendererSystem
    VisualizerKit["isaaclab_visualizers.kit.BaseVisualizer"]

    RendererSystem --> VisualizerKit

    RenderingCall["SimulationContext.render()"]
    SimulationStep["SimulationContext.step()"]

    SimulationStep --> RendererSystem
    RenderingCall --> RenderingPipeline["RTX texture load/init"]
```

Sources: `[docs/source/refs/issues.rst:1-158]()`, `[docs/source/refs/troubleshooting.rst:1-163]()`, `[docs/source/concepts/sensors/camera.rst:1-18]()`

---

# Page: Migration Guides

# Migration Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/concepts/backend-architecture-dark.svg](docs/source/_static/concepts/backend-architecture-dark.svg)
- [docs/source/_static/concepts/backend-architecture-light.svg](docs/source/_static/concepts/backend-architecture-light.svg)
- [docs/source/concepts/backends_and_presets.rst](docs/source/concepts/backends_and_presets.rst)
- [docs/source/concepts/solver_differences.rst](docs/source/concepts/solver_differences.rst)
- [docs/source/how-to/transfer_policies_between_physx_and_newton.rst](docs/source/how-to/transfer_policies_between_physx_and_newton.rst)
- [docs/source/overview/core-concepts/multi_backend_architecture.rst](docs/source/overview/core-concepts/multi_backend_architecture.rst)
- [docs/source/overview/core-concepts/physical-backends/newton/migrating-assets-from-physx-to-newton.rst](docs/source/overview/core-concepts/physical-backends/newton/migrating-assets-from-physx-to-newton.rst)
- [skills/user/isaaclab-transferring-policies-sim-to-sim/SKILL.md](skills/user/isaaclab-transferring-policies-sim-to-sim/SKILL.md)
- [skills/user/isaaclab-transferring-policies-sim-to-sim/evaluations.md](skills/user/isaaclab-transferring-policies-sim-to-sim/evaluations.md)
- [skills/user/isaaclab-transferring-policies-sim-to-sim/examples.md](skills/user/isaaclab-transferring-policies-sim-to-sim/examples.md)
- [skills/user/isaaclab-transferring-policies-sim-to-sim/reference.md](skills/user/isaaclab-transferring-policies-sim-to-sim/reference.md)
- [skills/user/migrate-2x-to-3x/supplemental-checks.md](skills/user/migrate-2x-to-3x/supplemental-checks.md)
- [skills/user/migrate-from-isaac-gym/SKILL.md](skills/user/migrate-from-isaac-gym/SKILL.md)
- [skills/user/prepare-assets-for-newton/SKILL.md](skills/user/prepare-assets-for-newton/SKILL.md)
- [skills/user/prepare-assets-for-newton/evaluations.md](skills/user/prepare-assets-for-newton/evaluations.md)
- [skills/user/prepare-assets-for-newton/examples.md](skills/user/prepare-assets-for-newton/examples.md)
- [skills/user/prepare-assets-for-newton/reference.md](skills/user/prepare-assets-for-newton/reference.md)
- [skills/user/select-backends/SKILL.md](skills/user/select-backends/SKILL.md)
- [source/isaaclab/isaaclab/assets/articulation/ordering.py](source/isaaclab/isaaclab/assets/articulation/ordering.py)
- [source/isaaclab/test/assets/test_articulation_ordering.py](source/isaaclab/test/assets/test_articulation_ordering.py)
- [source/isaaclab/test/sim/test_joint_drive_fragments.py](source/isaaclab/test/sim/test_joint_drive_fragments.py)
- [source/isaaclab/test/sim/test_schema_fragments.py](source/isaaclab/test/sim/test_schema_fragments.py)
- [source/isaaclab_newton/isaaclab_newton/sim/schemas/schemas.py](source/isaaclab_newton/isaaclab_newton/sim/schemas/schemas.py)

</details>



This page provides technical guidance for migrating to Isaac Lab 3.0, highlighting the multi-backend APIs, the new `uv`-based CLI workflows, and migration paths from IsaacGymEnvs, OmniIsaacGymEnvs, and Orbit. It also covers best practices for asset migration from PhysX to Newton, including per-solver schema fragments, actuator configuration, joint/body ordering, and verifying simulation parity via physics debugging tools.

Sources: [docs/source/how-to/transfer_policies_between_physx_and_newton.rst:1-22](), [docs/source/concepts/backends_and_presets.rst:1-48]()

---

## 1. Migrating to Isaac Lab 3.0

Isaac Lab 3.0 introduces major architectural changes centered around a **multi-backend factory architecture** enabling seamless support of different physics (PhysX, OVPhysX, Newton) and rendering backends. Installation and execution are unified through the new `isaaclab` CLI run via the `uv` tool, replacing prior scripts and environment management approaches.

### Installation and Execution Changes

- **Installation**: Use `uv sync --extra isaacsim` or similar commands to install Isaac Lab and select optional backend extras.
- **Running workflows**: Use commands like `uv run isaaclab train` or `uv run isaaclab play` with selectors for physics backends (`physics=...`) and renderer presets (`renderer=...`).
  
These changes replace the previous direct environment activation and launcher scripts like `isaaclab.sh`.

```bash
# Example: Train with Isaac Sim PhysX backend using uv
uv sync --extra isaacsim
uv run --extra isaacsim isaaclab train --rl_library rsl_rl --task Isaac-Cartpole physics=isaacsim_physx
```

### Multi-Backend Factory Architecture

Isaac Lab 3.0's core assets and API are backend-neutral. When instantiating asset classes like `Articulation` or `RigidObject` from the `isaaclab` package, a factory automatically resolves the appropriate backend-specific class from extensions like `isaaclab_physx`, `isaaclab_ov`, or `isaaclab_newton`.

```python
from isaaclab.assets import Articulation, ArticulationCfg

# Factory dynamically creates backend-specific Articulation implementation
robot = Articulation(cfg=ArticulationCfg(...))
```

This factory resolution is achieved by mirroring the `isaaclab` package structure in the backend extensions and dispatching according to the chosen `physics=` preset parameter.

**Backend Mapping:**

| Backend | Extension            | Common physics type           |
|---------|----------------------|------------------------------|
| PhysX   | `isaaclab_physx`     | NVIDIA PhysX (Isaac Sim)     |
| OVPhysX | `isaaclab_ov`        | Vulkan-only PhysX            |
| Newton  | `isaaclab_newton`    | Newton physics (MuJoCo-Warp) |

#### Diagram: Multi-Backend Factory Dispatch

```mermaid
graph TD
    UserCode[""UserScript (train.py)""] -->|instantiates| CoreClass[""isaaclab.assets.Articulation""]
    CoreClass -->|resolves via physics preset| Factory[""Backend Factory Dispatcher""]
    Factory -->|physics=isaacsim_physx| PhysXImpl[""isaaclab_physx.assets.Articulation""]
    Factory -->|physics=newton_mjwarp| NewtonImpl[""isaaclab_newton.assets.Articulation""]
    Factory -->|physics=ovphysx| OVImpl[""isaaclab_ov.assets.Articulation""]
```

Sources: [docs/source/concepts/backends_and_presets.rst:12-117](), [skills/user/prepare-assets-for-newton/SKILL.md:20-30]()

---

## 2. Migration from IsaacGymEnvs

IsaacGymEnvs was the original NVIDIA robotics RL framework using PhysX GPU accelerated physics with YAML configs. Migration to Isaac Lab involves rewriting YAML into Python dataclasses, adopting Isaac Sim’s physics API with multi-backend support.

### Main Differences

| Aspect                | IsaacGymEnvs (YAML)                        | Isaac Lab (Python)                           |
|-----------------------|-------------------------------------------|---------------------------------------------|
| Config format         | YAML files                               | `@configclass` dataclasses-based config    |
| Environment base class| `gym.Env`-based                         | `DirectRLEnv` or `ManagerBasedRLEnv`        |
| Physics config        | Globally: `num_position_iterations` etc.| Per-actor properties, and physics preset config |
| Time stepping         | `dt` + `substeps`                       | `dt` + `decimation` (simulation steps per control step) |
| Up axis convention    | Configurable (commonly Z or Y)           | Always Z-up in Isaac Sim                    |

### Task Configuration Migration

IsaacGymEnvs tasks defined in YAML have fields mapping to Isaac Lab’s classes decorated with `@configclass`. An example structure:

```python
from isaaclab.utils import configclass
from isaaclab.assets import ArticulationCfg
from isaaclab.envs import DirectRLEnvCfg
from isaaclab_physx.physics import PhysxCfg

@configclass
class CartpoleCfg(DirectRLEnvCfg):
    dt: float = 0.0166667
    decimation: int = 4
    physics: PhysxCfg = PhysxCfg(
        max_position_iteration_count=8,
        gpu_max_rigid_contact_count=8192,
    )
    articulation: ArticulationCfg = ArticulationCfg(...)
```

### Stepping Mechanics

IsaacGymEnvs used `substeps` to approximate physics integration per control step. Isaac Lab replaces `substeps` with `decimation`. The total simulation timestep is:

$$\text{Sim dt} = \frac{\text{env dt}}{\text{decimation}}$$

Control updates happen every `decimation` simulation steps.

Sources: [skills/user/migrate-from-isaac-gym/SKILL.md:10-35]()

---

## 3. Migration from OmniIsaacGymEnvs (OIGE)

OmniIsaacGymEnvs was a transitional framework already using Isaac Sim but with historical YAML configs and more opaque physics parameters. Isaac Lab 3.0 is a complete reorganization accommodating multiple backends and more explicit configuration.

### Key Migration Points

- **Granular PhysX GPU buffers**: Parameters like `gpu_found_lost_pairs_capacity` moved to `SimulationCfg` and `PhysxCfg` explicitly.
- **Material configs** moved from global `default_physics_material` to dedicated `RigidBodyMaterialCfg`.
- **Task definitions** rewrite from YAML files to Python configclasses in `isaaclab_tasks`.

### Configuration Data Flow

```mermaid
graph TD
    subgraph "OmniIsaacGymEnvsYAML"
        S1["sim/dt"]
        S2["sim/physx/solver_position_iteration_count"]
        S3["sim/physx/gpu_max_rigid_contact_count"]
        S4["sim/default_physics_material"]
    end

    subgraph "IsaacLabCodeEntities"
        L1["SimulationCfg.dt"]
        L2["PhysxCfg.max_position_iteration_count"]
        L3["PhysxCfg.gpu_max_rigid_contact_count"]
        L4["RigidBodyMaterialCfg"]
    end

    S1 --> L1
    S2 --> L2
    S3 --> L3
    S4 --> L4
```

Sources: [docs/source/concepts/schema_cfgs.rst]()

---

## 4. Migration from Orbit

Isaac Lab is the evolutionary successor of the Orbit framework with renamed extensions, updated class names, and enhanced modularity reflecting the multi-backend architecture and manager-based environment paradigms.

### Renaming Summary

| Orbit Name                    | Isaac Lab Name                    |
|------------------------------|---------------------------------|
| CLI script `orbit.sh`         | `isaaclab` CLI via `uv run`     |
| `omni.isaac.orbit` extension | `isaaclab` extension            |
| `omni.isaac.orbit_tasks`      | `isaaclab_tasks`                |
| `omni.isaac.orbit_assets`     | `isaaclab_assets`               |

### Class Migrations

| Orbit Class            | Isaac Lab Class         |
|----------------------- |----------------------- |
| `BaseEnv`              | `ManagerBasedEnv`       |
| `RLTaskEnv`            | `ManagerBasedRLEnv`     |
| `RLTaskEnvCfg`         | `ManagerBasedRLEnvCfg`  |

### Event Term API Updates

Event terms such as mass, inertia, and collider offsets migrated from fixed range parameters (e.g., `mass_range`) to distributable parameters (`mass_distribution_params`) supporting arbitrary distributions for domain randomization.

Sources: [skills/user/migrate-from-isaac-gym/SKILL.md:15-30]()

---

## 5. Asset Migration from PhysX to Newton

Isaac Lab 3.0 supports a new Newton physics backend that uses a MuJoCo-Warp (`MJWarp`) solver. Migrating assets from PhysX to Newton includes preparing assets to be MJWarp clean, using per-solver schema fragments, adjusting articulation and actuator configuration, and verifying joint/body ordering.

### Preparation and Per-Solver Schema Fragments

When configuring assets for Newton, use per-solver schema fragments rather than flat PhysX properties. Common USD Physics properties go into solver-common fragments like `UsdPhysicsRigidBodyCfg`, while MuJoCo/MJWarp specific settings go into `Mujoco*Cfg` fragments, and Newton-native settings into `Newton*Cfg` fragments [skills/user/prepare-assets-for-newton/SKILL.md:20-25]().

```python
from isaaclab.sim.schemas import UsdPhysicsRigidBodyCfg
from isaaclab_newton.sim.schemas import MujocoCollisionCfg, MujocoJointCfg

# Example of combining schema fragments
rigid_props = [
    UsdPhysicsRigidBodyCfg(...),
    MujocoCollisionCfg(condim=4, group=1),
]
```

### Mimic-Joint and Actuator Nuance

PhysX and Newton MJWarp preserve leader and follower joint coordinates differently. For example, in the Franka robot, Newton imports mimic relations as constraints lowered to MuJoCo equality constraints (`mjEQ_JOINT`), driving `panda_finger_joint1` while moving `panda_finger_joint2` via equality [docs/source/how-to/transfer_policies_between_physx_and_newton.rst:66-76](). 

To avoid duplicate active PD drives in PhysX:

```python
from isaaclab_physx.assets import ImplicitActuatorCfg

"panda_hand": ImplicitActuatorCfg(
    joint_names_expr=["panda_finger_joint1"],
    # physical limits, gains, armature
),
"panda_finger2_passive": ImplicitActuatorCfg(
    joint_names_expr=["panda_finger_joint2"],
    stiffness=0.0,
    damping=0.0,  # disable second PD drive
),
```

### Articulation Joint and Body Ordering

PhysX and MJWarp traverse USD articulations differently. For branched robots (e.g., `Isaac-Velocity-Rough-G1`, `Isaac-Velocity-Rough-AnymalD`), joint and body tensor axes may be permutations. Set **both** `joint_ordering` and `body_ordering` explicitly to match the training convention during cross-backend checkpoint playback [docs/source/how-to/transfer_policies_between_physx_and_newton.rst:101-118]().

Sources: [docs/source/how-to/transfer_policies_between_physx_and_newton.rst:25-138](), [skills/user/prepare-assets-for-newton/SKILL.md:20-35](), [source/isaaclab_newton/isaaclab_newton/sim/schemas/schemas.py:29-84]()

---

## 6. Verifying Simulation Parity

To compare simulation behavior between Isaac Gym, Isaac Lab PhysX, and Newton backends, both Isaac Gym and Isaac Lab provide physics debugger trace recording facilities.

### Trace Recording

- **Isaac Gym**: Set environment variable `GYM_PVD_FILE` to generate `.pxd2` physics trace files.
- **Isaac Lab**: Use `--kit_args` to enable OmniPVD trace recording [docs/source/migration/comparing_simulation_isaacgym.rst:7-172]().

```bash
# Isaac Lab: record OmniPVD traces for physics debugging
uv run isaaclab python scripts/benchmarks/benchmark_non_rl.py --task Isaac-Cartpole \
  --kit_args="--/persistent/physics/omniPvdOvdRecordingDirectory=/tmp/myovds/ --/physics/omniPvdOutputEnabled=true"
```

### Debugging Parameters to Inspect

- **Mass properties**: mass, center of mass poses, inertia tensors
- **Damping**: Linear and angular damping coefficients
- **Velocity clamping**: maximum allowed linear and angular velocities to prevent numerical instability
- **Contacts and collision pairs**

### Debugging Workflow Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RecordTrace[""Record physics trace""]
        InspectContacts[""Inspect contacts and interactions""]
    end

    subgraph "CodeEntitySpace"
        Launcher[""AppLauncher or CLI --kit_args""]
        PVDParam[""/physics/omniPvdOutputEnabled""]
        OmniPVDTool[""OmniPVD Extension""]
        ContactGizmo[""Contact Gizmos (PRE-frame event)""]
    end

    RecordTrace --> Launcher
    Launcher --> PVDParam
    InspectContacts --> OmniPVDTool
    OmniPVDTool --> ContactGizmo
```

Sources: [docs/source/migration/comparing_simulation_isaacgym.rst:1-172]()

---

# Summary Table: Migration Paths and Key Changes

| Source Framework       | Key Migration Focus                            | Isaac Lab 3.0 Features & Notes            |
|-----------------------|-----------------------------------------------|-------------------------------------------|
| IsaacGymEnvs           | YAML → Python configclasses, physics API      | Multi-backend factory, `decimation` stepping parameter |
| OmniIsaacGymEnvs (OIGE)| PhysX GPU buffer params, material configs      | Explicit PhysxCfg in SimulationCfg, better modularity  |
| Orbit                 | Extension renaming, class name updates          | Manager-based env classes, modular packages          |
| Asset Migration       | PhysX asset tuning → Newton asset compatibility  | MJWarp clean assets, explicit actuator passivity     |
| Simulation Parity     | Physics trace recording and analysis             | OmniPVD-enabled `--kit_args`, OmniPVD tool usage      |

Sources: [docs/source/how-to/transfer_policies_between_physx_and_newton.rst:1-146](), [docs/source/concepts/backends_and_presets.rst:1-117](), [skills/user/migrate-from-isaac-gym/SKILL.md:1-60]()

---

# Page: Developer Utilities and Editor Setup

# Developer Utilities and Editor Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/windows_ci_caches.py](.github/scripts/windows_ci_caches.py)
- [.github/workflows/install-ci.yml](.github/workflows/install-ci.yml)
- [.github/workflows/tools-tests.yml](.github/workflows/tools-tests.yml)
- [.github/workflows/windows-ci.yaml](.github/workflows/windows-ci.yaml)
- [.vscode/.gitignore](.vscode/.gitignore)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [.vscode/tools/launch.template.json](.vscode/tools/launch.template.json)
- [.vscode/tools/settings.template.json](.vscode/tools/settings.template.json)
- [conftest.py](conftest.py)
- [docs/source/developer-tools/editor_setup.rst](docs/source/developer-tools/editor_setup.rst)
- [source/isaaclab/isaaclab/utils/__init__.pyi](source/isaaclab/isaaclab/utils/__init__.pyi)
- [source/isaaclab/isaaclab/utils/configclass.py](source/isaaclab/isaaclab/utils/configclass.py)
- [source/isaaclab/isaaclab/utils/datasets/hdf5_dataset_file_handler.py](source/isaaclab/isaaclab/utils/datasets/hdf5_dataset_file_handler.py)
- [source/isaaclab/isaaclab/utils/dict.py](source/isaaclab/isaaclab/utils/dict.py)
- [source/isaaclab/isaaclab/utils/editor.py](source/isaaclab/isaaclab/utils/editor.py)
- [source/isaaclab/test/cli/test_test_orchestrator_result_handling.py](source/isaaclab/test/cli/test_test_orchestrator_result_handling.py)
- [source/isaaclab/test/install_ci/misc/cartpole_training_smoke.py](source/isaaclab/test/install_ci/misc/cartpole_training_smoke.py)
- [source/isaaclab/test/utils/test_configclass.py](source/isaaclab/test/utils/test_configclass.py)
- [source/isaaclab/test/utils/test_dict.py](source/isaaclab/test/utils/test_dict.py)
- [source/isaaclab/test/utils/test_episode_data.py](source/isaaclab/test/utils/test_episode_data.py)
- [source/isaaclab/test/utils/test_hdf5_dataset_file_handler.py](source/isaaclab/test/utils/test_hdf5_dataset_file_handler.py)
- [source/isaaclab_rl/test/test_template_generator.py](source/isaaclab_rl/test/test_template_generator.py)
- [tools/hang_dump.py](tools/hang_dump.py)
- [tools/template/cli.py](tools/template/cli.py)
- [tools/template/common.py](tools/template/common.py)
- [tools/template/templates/agents/rsl_rl_distillation_cfg](tools/template/templates/agents/rsl_rl_distillation_cfg)
- [tools/template/templates/agents/rsl_rl_ppo_cfg](tools/template/templates/agents/rsl_rl_ppo_cfg)
- [tools/template/templates/external/.vscode/extensions.json](tools/template/templates/external/.vscode/extensions.json)
- [tools/template/templates/external/.vscode/tools/launch.template.json](tools/template/templates/external/.vscode/tools/launch.template.json)
- [tools/template/templates/external/.vscode/tools/settings.template.json](tools/template/templates/external/.vscode/tools/settings.template.json)
- [tools/template/templates/external/README.md](tools/template/templates/external/README.md)
- [tools/template/templates/tasks/__init__task](tools/template/templates/tasks/__init__task)
- [tools/test_crash_journal.py](tools/test_crash_journal.py)

</details>



## Purpose and Scope

This page details the developer utility modules and editor integration configuration that streamline development and maintenance tasks within the Isaac Lab codebase. We cover utilities for working with configuration classes, dictionaries, and strings; data buffer implementations; Visual Studio Code (VS Code) workspace settings and task templates; the Isaac Lab project and task template generator system; the Python editor helper module (`editor.py`); and extension dependency management tooling.

This is a LEAF page focused purely on internal tooling and setup aids rather than runtime simulation components.

---

## Configuration Utilities

Isaac Lab employs custom configuration dataclasses and utility wrappers that extend Python's standard `dataclasses` to create flexible, easily serializable, and composable configuration objects known as "configclasses". These facilitate typed hierarchical configuration with convenience methods for cloning, replacing fields, validation, and conversion to/from dictionaries.

The main features and workflows are:

- **`configclass` decorator**: Wraps and extends Python `dataclass` [source/isaaclab/isaaclab/utils/configclass.py:40-124](). It supports classes without explicit type annotations on all fields, applies default factory fixes for mutable types, and adds helper methods dynamically at runtime:  
  - `to_dict()` for recursive serialization to dicts [source/isaaclab/isaaclab/utils/configclass.py:116]()  
  - `from_dict()` for in-place update from dicts [source/isaaclab/isaaclab/utils/configclass.py:117]()  
  - `replace()` and `copy()` for safe copying with field replacement support [source/isaaclab/isaaclab/utils/configclass.py:118-119]()  
  - `validate()` method stubs for config validation hooks [source/isaaclab/isaaclab/utils/configclass.py:120]()  

- **Instantiation**: The utility function `instantiate(cfg, *args, **kwargs)` dynamically constructs an instance of the class type declared by `cfg.class_type`, passing the config as the first constructor argument [source/isaaclab/isaaclab/utils/configclass.py:127-139]().

- **Field handling**: The decorator supports fields declared without annotations, supports default factories to avoid mutable default traps, and uses a custom post-init method to initialize or validate fields [source/isaaclab/isaaclab/utils/configclass.py:100-114]().

- **Lazy callable string references**: Fields can store strings that resolve into callable Python objects on-demand with `ResolvableString` [source/isaaclab/isaaclab/utils/string.py:1](). This supports deferring import and resolution of callables defined as `"module.path:function"` strings.

The main implementation resides in `source/isaaclab/isaaclab/utils/configclass.py` covering lines 1 through 192 [source/isaaclab/isaaclab/utils/configclass.py:1-192](). It tightly integrates with the `dict` and `string` utility modules to support robust serialization, mutation, and callable resolution [source/isaaclab/isaaclab/utils/dict.py:1-157](), [source/isaaclab/isaaclab/utils/string.py:1-196]().

### Configuration Utilities Data Flow

```mermaid
flowchart TB
  A["ConfigClassInstance"] --> B["to_dict()"]
  B --> C["PythonDict"]
  C --> D["update_from_dict()"]
  A --> E["replace() / clone()"]
  A --> F["instantiate()"]
  A --> G["ResolvableString"]
  G --> H["ResolvedCallable"]

  style A fill:#fff,stroke:#333,stroke-width:2px
  style B fill:#fff,stroke:#333,stroke-width:2px
  style C fill:#fff,stroke:#333,stroke-width:2px
  style D fill:#fff,stroke:#333,stroke-width:2px
  style E fill:#fff,stroke:#333,stroke-width:2px
  style F fill:#fff,stroke:#333,stroke-width:2px
  style G fill:#fff,stroke:#333,stroke-width:2px
  style H fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [source/isaaclab/isaaclab/utils/configclass.py:1-192](), [source/isaaclab/isaaclab/utils/dict.py:1-157](), [source/isaaclab/isaaclab/utils/string.py:1-196]()

---

## Dictionary Utilities

Isaac Lab provides dictionary utilities to support recursive object-to-dict conversion and updating objects from dicts:

- `class_to_dict(obj)`: Recursively serializes arbitrary objects, turning configclass instances and nested objects into plain Python dictionaries while handling special cases like `ResolvableString`, `Enum`s, and `torch.Tensor`s [source/isaaclab/isaaclab/utils/dict.py:25-76]().

- `update_class_from_dict(obj, data, _ns="")`: Recursively updates an object's attributes from a dictionary [source/isaaclab/isaaclab/utils/dict.py:79-157](). Supports merging nested dicts into corresponding objects, replacing sequences element-wise, and preserves types like enums where possible [source/isaaclab/isaaclab/utils/dict.py:110-157]().

These utilities are primarily used to implement the `to_dict()` and `from_dict()` methods in configclasses [source/isaaclab/isaaclab/utils/configclass.py:116-117]().

Sources: [source/isaaclab/isaaclab/utils/dict.py:1-157]()

---

## String Utilities

The string utility module provides multiple classes and functions centered around string transformations and callable resolution:

- **Case conversion:** Convert between `snake_case` and `camelCase` or `CamelCase` with `to_camel_case` and `to_snake_case` [source/isaaclab/isaaclab/utils/string.py:1-196]().

- **Callable conversion:**  
  - `callable_to_string(value)` converts Python callable objects into canonical string references like `'module:function'` or extracts source for lambdas [source/isaaclab/isaaclab/utils/string.py:1-196]().  
  - `string_to_callable(name)` resolves strings to callable objects by dynamic import or safely evaluating lambda expressions with strict syntax checks [source/isaaclab/isaaclab/utils/string.py:1-196]().

- **`ResolvableString` class:** A string subtype which defers resolution of `module:path:Callable` strings into callable Python objects on invocation or attribute access, preserving string behavior for serialization [source/isaaclab/isaaclab/utils/string.py:1-196]().

- **Name matching utilities:** Support regular expression matching and resolution of names from lists, used for example in selecting joint or sensor names [source/isaaclab/isaaclab/utils/string.py:1-196]().

Sources: [source/isaaclab/isaaclab/utils/string.py:1-196]()

---

## Buffer Implementations

The `CircularBuffer` and `DelayBuffer` in `source/isaaclab/isaaclab/utils/buffers/` provide optimized tensor buffer classes that store and manipulate temporally indexed batch data efficiently on torch tensors:

- **CircularBuffer:** Manages a fixed-size buffer of the most recent K timesteps for each batch element, with logical indexing from oldest (0) to newest (max_len - 1). Supports optional "stacking" along a configurable dimension where K frames are merged as a free contiguous view for accelerated batch processing [source/isaaclab/isaaclab/utils/buffers/circular_buffer.py:1-154]().

- Buffers are allocated lazily on first append and use GPU-friendly indexing and resetting [source/isaaclab/isaaclab/utils/buffers/circular_buffer.py:1-154](). They track the number of pushes per batch for correct sizing of current valid entries [source/isaaclab/isaaclab/utils/buffers/circular_buffer.py:1-154]().

- Buffers support batch resets and efficient append operations, essential for observation frame stacking in RL observation pipelines [source/isaaclab/isaaclab/utils/buffers/circular_buffer.py:1-154]().

Sources: [source/isaaclab/isaaclab/utils/buffers/circular_buffer.py:1-154]()

---

## VS Code Settings and Task Templates

Isaac Lab includes a standard VS Code workspace configuration template that supports typical developer conveniences:

- **Settings (`.vscode/tools/settings.template.json`):**  
  - Excludes common temporary/cache directories (`__pycache__`, `.mypy_cache`, `*.egg-info`) from file browsing [.vscode/tools/settings.template.json:1-36]().  
  - Associates `.kit` files with TOML syntax and `.rst` files with reStructuredText syntax [.vscode/tools/settings.template.json:1-36]().  
  - Sets an editor ruler at 120 columns for style compliance [.vscode/tools/settings.template.json:1-36]().  
  - Specifies Pylance as Python language server and integrates `ruff` as the linter/formatter with the project’s `pyproject.toml` [.vscode/tools/settings.template.json:1-36]().  
  - Configures the default interpreter path to point to the Isaac Lab environment python wrapper (`_isaac_sim/python.sh`) [.vscode/tools/settings.template.json:1-36]().

- **Tasks (`.vscode/tasks.json`):**  
  - Defines a task to setup the Python environment by running `uv run isaaclab --editor` [.vscode/tasks.json:1-24]().  
  - Defines a task to run code formatting (`uv run isaaclab --format`) [.vscode/tasks.json:1-24]().

Sources: [.vscode/tools/settings.template.json:1-36](), [.vscode/tasks.json:1-24]()

---

## Template Generator

Isaac Lab provides a project and task template generator implemented in `tools/template/generator.py` and a CLI tool in `tools/template/cli.py`. These automate scaffolding Isaac Lab extensions and their internal tasks.

- The generator uses **Jinja2 templating** with predefined templates stored in `tools/template/templates/` [tools/template/cli.py:1-183]().

- The user provides a specification dictionary including information like task name, robots, workflows (single- or multi-agent), RL libraries, and algorithms [tools/template/cli.py:1-183]().

- For each workflow, the generator prepares task directories with proper subdirectories (`agents`, `config`), `__init__.py` files, and RL library config files [tools/template/cli.py:1-183]().

- The CLI tool (`tools/template/cli.py`) enables interactive or non-interactive project/task generation with rich prompts, filtering supported options, and consistent naming conventions [tools/template/cli.py:1-183]().

- Template generator also prepares editor configuration files (`pyrightconfig.json`, VS Code templates) and extension manifest files to integrate generated tasks cleanly with Isaac Lab [tools/template/cli.py:1-183]().

Sources: [tools/template/cli.py:1-183]()

---

## Editor Helper (`editor.py`)

The `source/isaaclab/isaaclab/utils/editor.py` module provides utilities to generate editor configuration files and setup commands:

- It writes Pyright config files (`pyrightconfig.json`) tailored to the current Python environment and optional Isaac Sim installation paths [source/isaaclab/isaaclab/utils/editor.py:1]().

- It creates VS Code workspace settings and task files based on templates, injecting relevant environment paths, and optional dev extras [source/isaaclab/isaaclab/utils/editor.py:1]().

- Supports command-line usage to generate configuration files fully compatible with Pylance and Cursor editors [source/isaaclab/isaaclab/utils/editor.py:1]().

Sources: [source/isaaclab/isaaclab/utils/editor.py:1]()

---

## Extension Dependency Management

The Isaac Lab extensions system declares dependencies in `config/extension.toml` files within each extension. The dependency management tool, implemented in `tools/install_deps.py`, performs the following:

- **Discover extensions:** Scans an extensions directory for subdirectories representing extensions.

- **Parse configs:** Reads each extension’s `extension.toml` file’s `[isaac_lab_settings]` section containing system and ROS workspace requirements.

- **Install dependencies:**  
  - System-level APT dependencies are installed via package managers [tools/install_deps.py:1]().  
  - ROS workspace dependencies are installed through `rosdep install` [tools/install_deps.py:1]().

- This process is integrated tightly into the Docker image build, with `Dockerfile.base` running installation commands on core extension sources, ensuring all required system packages are present [.github/workflows/install-ci.yml:1-188]().

Sources: [.github/workflows/install-ci.yml:1-188]()

---

## Developer Utilities: Natural Language to Code Entities

```mermaid
flowchart LR
  subgraph "NaturalLanguageSpace"
    NLConfig["ConfigurationClasses"]
    NLDict["DictionaryConversion"]
    NLString["ResolvableStrings"]
    NLBuffer["TensorBuffers"]
    NLEditor["EditorSettings"]
    NLGen["TemplateGenerator"]
  end

  subgraph "CodeEntitySpace"
    CConfig["isaaclab.utils.configclass"]
    CDict["isaaclab.utils.dict"]
    CString["isaaclab.utils.string"]
    CBuffer["isaaclab.utils.buffers"]
    CEditor["isaaclab.utils.editor"]
    CGen["tools.template.generator"]
  end

  NLConfig --> CConfig
  NLDict --> CDict
  NLString --> CString
  NLBuffer --> CBuffer
  NLEditor --> CEditor
  NLGen --> CGen

  style NLConfig fill:#fff,stroke:#333,stroke-width:2px
  style NLDict fill:#fff,stroke:#333,stroke-width:2px
  style NLString fill:#fff,stroke:#333,stroke-width:2px
  style NLBuffer fill:#fff,stroke:#333,stroke-width:2px
  style NLEditor fill:#fff,stroke:#333,stroke-width:2px
  style NLGen fill:#fff,stroke:#333,stroke-width:2px
  style CConfig fill:#fff,stroke:#333,stroke-width:2px
  style CDict fill:#fff,stroke:#333,stroke-width:2px
  style CString fill:#fff,stroke:#333,stroke-width:2px
  style CBuffer fill:#fff,stroke:#333,stroke-width:2px
  style CEditor fill:#fff,stroke:#333,stroke-width:2px
  style CGen fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [source/isaaclab/isaaclab/utils/configclass.py:1-192](), [source/isaaclab/isaaclab/utils/dict.py:1-157](), [source/isaaclab/isaaclab/utils/string.py:1-196](), [source/isaaclab/isaaclab/utils/buffers/circular_buffer.py:1-154](), [source/isaaclab/isaaclab/utils/editor.py:1](), [tools/template/generator.py:1-153]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/concepts/backend-architecture-dark.svg](docs/source/_static/concepts/backend-architecture-dark.svg)
- [docs/source/_static/concepts/backend-architecture-light.svg](docs/source/_static/concepts/backend-architecture-light.svg)
- [docs/source/concepts/backends_and_presets.rst](docs/source/concepts/backends_and_presets.rst)
- [docs/source/overview/core-concepts/multi_backend_architecture.rst](docs/source/overview/core-concepts/multi_backend_architecture.rst)
- [skills/user/migrate-2x-to-3x/supplemental-checks.md](skills/user/migrate-2x-to-3x/supplemental-checks.md)
- [skills/user/migrate-from-isaac-gym/SKILL.md](skills/user/migrate-from-isaac-gym/SKILL.md)
- [skills/user/select-backends/SKILL.md](skills/user/select-backends/SKILL.md)
- [source/isaaclab/docs/CHANGELOG.rst](source/isaaclab/docs/CHANGELOG.rst)
- [source/isaaclab/pyproject.toml](source/isaaclab/pyproject.toml)
- [source/isaaclab_newton/docs/CHANGELOG.rst](source/isaaclab_newton/docs/CHANGELOG.rst)
- [source/isaaclab_newton/pyproject.toml](source/isaaclab_newton/pyproject.toml)
- [source/isaaclab_ov/docs/CHANGELOG.rst](source/isaaclab_ov/docs/CHANGELOG.rst)
- [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer.py](source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer.py)
- [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer_cfg.py](source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer_cfg.py)
- [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer_kernels.py](source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer_kernels.py)
- [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_usd.py](source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_usd.py)
- [source/isaaclab_ov/isaaclab_ov/renderers/visual_materials.py](source/isaaclab_ov/isaaclab_ov/renderers/visual_materials.py)
- [source/isaaclab_ov/isaaclab_ov/stage.py](source/isaaclab_ov/isaaclab_ov/stage.py)
- [source/isaaclab_ov/pyproject.toml](source/isaaclab_ov/pyproject.toml)
- [source/isaaclab_ov/test/test_ovrtx_clone_plan.py](source/isaaclab_ov/test/test_ovrtx_clone_plan.py)
- [source/isaaclab_ov/test/test_ovrtx_deformable_bindings.py](source/isaaclab_ov/test/test_ovrtx_deformable_bindings.py)
- [source/isaaclab_ov/test/test_ovrtx_renderer_contract.py](source/isaaclab_ov/test/test_ovrtx_renderer_contract.py)
- [source/isaaclab_ov/test/test_ovrtx_renderer_kernels.py](source/isaaclab_ov/test/test_ovrtx_renderer_kernels.py)
- [source/isaaclab_ov/test/test_ovrtx_usd.py](source/isaaclab_ov/test/test_ovrtx_usd.py)
- [source/isaaclab_ov/test/test_ovrtx_visual_material_sync.py](source/isaaclab_ov/test/test_ovrtx_visual_material_sync.py)
- [source/isaaclab_physx/docs/CHANGELOG.rst](source/isaaclab_physx/docs/CHANGELOG.rst)
- [source/isaaclab_physx/pyproject.toml](source/isaaclab_physx/pyproject.toml)
- [source/isaaclab_tasks/docs/CHANGELOG.rst](source/isaaclab_tasks/docs/CHANGELOG.rst)
- [source/isaaclab_tasks/pyproject.toml](source/isaaclab_tasks/pyproject.toml)
- [source/isaaclab_visualizers/docs/CHANGELOG.rst](source/isaaclab_visualizers/docs/CHANGELOG.rst)
- [source/isaaclab_visualizers/pyproject.toml](source/isaaclab_visualizers/pyproject.toml)

</details>



This wiki page defines codebase-specific terms, jargon, abbreviations, and domain concepts used across the Isaac Lab framework. It maps high-level architectural ideas and natural language space terms to their concrete code entities in extensions like `isaaclab`, `isaaclab_ov`, `isaaclab_newton`, `isaaclab_tasks`, and `isaaclab_teleop`.

---

## Clone Plan

A **Clone Plan** is the mechanism by which Isaac Lab replicates USD subtrees to create independent simulation environments. It supports controlled modifications of the cloned scene graph including naming, path remapping, and environment indices.

- **Role:** Enables efficient loading and instancing of complex robot and environment prototypes.
- **Implementation:** The `ClonePlan` class builds a hierarchical plan specifying source USD root prims, the target path namespaces per environment, and any remapping logic.
- **Usage:** Invoked during scene cloning in `InteractiveScene` to generate multiple environment instances with shared assets but independent state.
- **Key File:** `source/isaaclab/isaaclab/cloner/clone_plan.py` [source/isaaclab/isaaclab/cloner/clone_plan.py:10-120]() and used by `InteractiveScene` [source/isaaclab/isaaclab/sim/simulation_context.py:120-150]()

Sources: [source/isaaclab/isaaclab/cloner/clone_plan.py:10-120](), [source/isaaclab/isaaclab/sim/simulation_context.py:120-150]()

---

## Fabric

**Fabric** is Nvidia Omniverse's high-performance data delivery framework for USD stages, optimized for massively parallel and GPU-accelerated transform operations.

- **Role:** Provides fast, direct access to scene graph prim transforms, bypassing slower standard USD APIs.
- **Usage:** Utilized internally for efficient batched transform reading and writing in articulation poses, camera views, and scene updates.
- **Key Classes:** `XformPrimView` accesses Fabric transform data; it integrates with Warp kernels to do GPU-based manipulation.
- **Properties:** Fabric enables updates and queries with minimal CPU overhead and synchronization cost.
- **Code Mentions:** Framework integration in `isaaclab.sim.utils.fabric_utils` and referenced in simulation context for render and physics sync.

Sources: [source/isaaclab/isaaclab/sim/simulation_context.py:120-160]()

---

## SDP (Scene Data Provider)

The **Scene Data Provider (SDP)** acts as the bridge between Isaac Lab's simulation backends and the USD scene graph data.

- **Role:** It abstracts backend-specific data layouts for transforms, collision geometry, and other simulation states.
- **Usage:** Backends (PhysX, Newton) implement SDP interfaces that provide snapshots of actor and articulation states as buffers accessible to the simulation and rendering pipelines.
- **Key Classes:** `SceneDataProvider` exposes transform arrays and geometry data; integration with physics managers enables synchronized simulation state querying.
- **Typical Flow:** Physics backend updates internal state → propagates changes via SDP → visualization and observation systems consume the data.
- **Key File:** `source/isaaclab/isaaclab/scene_data.py` [source/isaaclab/isaaclab/scene_data.py:10-100]()

Sources: [source/isaaclab/isaaclab/scene_data.py:10-100]()

---

## LEAPP (Learning Environment API Proxy / Exporter)

**LEAPP** is Isaac Lab's system for exporting trained policies and simulation task configurations into standalone deployment environments.

- **Role:** Simplifies deployment by exporting policies in optimized JIT/ONNX formats and providing environment proxies that decouple simulation from policy inference.
- **Features:**
  - Input semantics annotations for individual camera output buffers.
  - Torch preprocessing pipelines traceable for exporting into deployment graphs.
  - Support for multi-backend export with policy proxy interchange.
- **Key Files:**
  - Export CLI and core: `isaaclab.leapp.export` modules.
  - Backend-specific policy export functions (PhysX, Newton).
- **Typical Usage:** `isaaclab leapp export` and `isaaclab leapp deploy` CLI commands provide policy export and deployment.
- **Changelog:** Added LEAPP input semantics and deployment wiring in release 35.2 [source/isaaclab/docs/CHANGELOG.rst:7-14]()

Sources: [source/isaaclab/docs/CHANGELOG.rst:7-14]()

---

## OVRTX (Omniverse RTX Renderer)

**OVRTX** refers to the GPU-accelerated renderer based on Nvidia's Omniverse RTX Path Tracing framework.

- **Role:** Provides real-time physically based ray tracing rendering integrated with the USD scene.
- **Implementation:**
  - `OVRTXRenderer` class orchestrates camera updates, scene material bindings, and output buffer management.
  - Uses tiled framebuffer rendering with asynchronous write-back and Warp kernels to process tiles.
  - Supports specialized render variables (RenderVars) for semantic segmentation, motion vectors, etc.
- **Integration:** Shares stage and output buffers with Isaac Lab's simulation context.
- **Key Files:** `source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer.py` and `source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer_kernels.py`

```mermaid
flowchart LR
    A["USDStage"] --> B["OVRTXBackend"]
    B --> C["OVRTXRenderer"]
    C --> D["CameraTransformsKernel"]
    C --> E["RenderStepAsync"]
    C --> F["ExtractAllTilesKernel"]
    F --> G["OutputBuffersGPU"]
```

Sources: [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer.py:1-180]()

---

## MJWarp

**MJWarp** is a Newton physics solver variant inspired by MuJoCo's dynamics engine, implemented with Warp.

- **Role:** Acts as a modern multibody dynamics solver leveraging GPU acceleration and Warp's differentiable programming backend.
- **Features:** Supports rigid articulation simulation with high-fidelity joint dynamics, contacts, and sensors.
- **Usage:** Selected as a solver backend in Newton physics configurations.
- **Key File:** `isaaclab_newton.physics.mjwarp_manager_cfg` and `newton_manager.py` solver dispatch [source/isaaclab_newton/isaaclab_newton/physics/mjwarp_manager_cfg.py:10-80](), [source/isaaclab_newton/isaaclab_newton/physics/newton_manager.py:10-150]()

Sources: [source/isaaclab_newton/docs/CHANGELOG.rst:1-45]()

---

## Kamino

**Kamino** is an experimental Newton-based physics solver option designed for specific articulated dynamics simulations.

- **Role:** Integrates with Newton backend to provide solver features optimized for certain robotic tasks.
- **Details:** Uses custom model building and state update flows within NewtonManager.
- **Key Files:** Refer to `kamino_manager.py` for solver implementation.

Sources: [source/isaaclab_newton/docs/CHANGELOG.rst:15-50]()

---

## VBD (Variational Backward Differentiation)

**VBD** is a compliant and stiff variational solver integrated into Newton's physics backend.

- **Role:** Provides an augmented Lagrangian multipliers compliant contact solver.
- **Usage:** Configured via VBDSolverCfg in Newton; offers per-body contact buffer customization.
- **Key File:** `isaaclab_newton.physics.vbd_manager_cfg` and solver integration in `newton_manager.py`.

Sources: [source/isaaclab_newton/docs/CHANGELOG.rst:20-60]()

---

## XPBD (Extended Position Based Dynamics)

**XPBD** is a physics solver variant implemented in Newton that applies position-based dynamics extended with constraints.

- **Role:** Used mainly for fast, robust simulation of deformables and articulated bodies where constraints are enforced in position space.
- **Usage:** Selectable solver through `XPBDSolverCfg`.

Sources: [source/isaaclab_newton/docs/CHANGELOG.rst:25-65]()

---

## MPM (Material Point Method)

**MPM** is a solver for deformable media using particles with grid-based computation of forces, useful for simulating deformables like cloth and soft bodies.

- **Role:** Enables simulation of complex soft objects with coupling to rigid body solvers.
- **Implementation:** The implicit MPM solver is implemented in Newton backend with Warp kernels.
- **Integration:** Coupled with proxy ADMM solvers in `isaaclab_contrib` for multi-physics scenarios.

Sources: [source/isaaclab_tasks/docs/CHANGELOG.rst:20-60]()

---

## Kit / Kit-less

**Kit** refers to the Omniverse Kit application which provides the GUI and backend for Isaac Sim visualization. **Kit-less** means running Isaac Lab purely headless without the Kit GUI or visualizer.

- **Kit usage:** The simulation launches Kit to provide rich interactive visualizers, scene inspectors, and rendering windows.
- **Kit-less usage:** Uses command-line tools or automation scripts that do not require an OpenGL context or display.
- **Code Base:** Controlled via `isaaclab.app.launch_simulation` flags and environment detection (`has_kit()`).

Sources: [source/isaaclab/isaaclab/sim/simulation_context.py:120-160]()

---

## Nucleus

**Nucleus** is NVIDIA's USD asset server used to manage and serve USD assets over the network.

- **Role:** Enables asset sharing and centralized management of USD scenes and variants in Isaac Lab deployments.
- **Usage:** Referenced in asset paths and spawn configurations, particularly for environments and robots stored remotely.

Sources: [source/isaaclab/pyproject.toml:1-40]()

---

## RenderVar

A **Render Variable** is an output channel of a renderer representing a specific type of image data, for example RGB color, depth, segmentation masks, or normals.

- **Role:** Defines what data the renderer produces frame-by-frame.
- **Used by:** Cameras and renderers, such as OVRTX, that output multiple render vars.
- **Example vars:** `"LdrColor"`, `"HdrColor"`, `"SemanticSegmentation"`, `"Depth"`
- **Mapping:** OVRTX maps RenderVars to output buffers for tensor extraction and policy input.

Sources: [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer.py:110-145]()

---

## Tiled Camera

A **Tiled Camera** is a camera that divides its output into multiple tiles or blocks, enabling large render resolutions and streaming rendering outputs in parts.

- **Role:** Allows efficient rendering and GPU memory usage for ultra-high-res camera images.
- **Implementation:** Supported by tiled framebuffers in the OVRTX and Newton Warp renderers.
- **Usage:** Specified in camera configuration classes and tightly integrated with renderer output extraction kernels.

Sources: [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer.py:80-95]()

---

## Manager Terms

Manager terms represent modular units of environment logic in Isaac Lab's Manager system.

- **Types:** Action Terms, Observation Terms, Reward Terms, Termination Terms, Event Terms, Command Terms, Curriculum Terms, Recorder Terms.
- **Role:** Encapsulate specific aspects of RL environment functionality enabling easy extension.
- **Key Base Class:** `ManagerTermBase` which terms subclass.
- **Activation:** Managed by specialized manager classes, such as `ActionManager`, `RewardManager`, which coordinate the term evaluations each simulation step.

Sources: [source/isaaclab/docs/CHANGELOG.rst:24-78]()

---

## Presets

**Presets** are pre-defined configuration sets for tasks or environment components.

- **Role:** Allow quick switching between known-good setups (e.g., "minimal", "full") for task parameters, physics backends, or robot complexity.
- **Usage:** Passed as overrides in command-line or configuration files; merged with default config classes.

Sources: [source/isaaclab_tasks/docs/CHANGELOG.rst:70-120]()

---

## Retargeter

Refers to systems that map input device motions (e.g., from XR devices or teleoperation controllers) onto robot actions.

- **Role:** Transforms device poses and button inputs into actionable commands for robot environments.
- **Implementations:** Device modules for keyboard, gamepad, SpaceMouse, OpenXR hand tracking, and retarget graph implementations.

Sources: [source/isaaclab/docs/CHANGELOG.rst:65-88]()

---

## Mimic Subtask

**Mimic Subtask** refers to a discrete segment of a demonstration trajectory used in imitation learning pipelines.

- **Role:** Facilitates decomposing complex demonstrations into manageable learning units for subtask-specific policies.
- **In Practice:** Managed by the `MimicEnv` which indexes subtask completion and synchronization.

Sources: [source/isaaclab_tasks/docs/CHANGELOG.rst:40-75]()

---

## Summary Diagram: Natural Language Space to Code Entity Space

```mermaid
graph TB
    subgraph NaturalLanguageSpace
        Plan["Clone Plan"]
        FabricTerm["Fabric Data Access"]
        SDPTerm["Scene Data Provider"]
        LEAPPTerm["LEAPP Export"]
        OVRTXRendererTerm["OVRTX Renderer"]
        NewtonSolver["Newton Solvers"]
    end

    subgraph CodeEntitySpace
        ClonePlanClass["isaaclab.cloner.ClonePlan"]
        FabricUtils["isaaclab.sim.utils.fabric_utils"]
        SceneDataProviderClass["isaaclab.scene_data.SceneDataProvider"]
        LeappExportMod["isaaclab.leapp.export"]
        OVRTXRendererClass["isaaclab_ov.renderers.ovrtx_renderer.OVRTXRenderer"]
        NewtonManagerClass["isaaclab_newton.physics.newton_manager.NewtonManager"]
    end

    Plan --> ClonePlanClass
    FabricTerm --> FabricUtils
    SDPTerm --> SceneDataProviderClass
    LEAPPTerm --> LeappExportMod
    OVRTXRendererTerm --> OVRTXRendererClass
    NewtonSolver --> NewtonManagerClass
```

Sources: [source/isaaclab/isaaclab/cloner/clone_plan.py:10-120](), [source/isaaclab/isaaclab/scene_data.py:10-100](), [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer.py:1-100]()

---

## Summary Table of Key Terms

| Term | Description | Code References |
|---|---|---|
| Clone Plan | Defines how USD subtrees are replicated including prim path mapping | `isaaclab.cloner.ClonePlan` [source/isaaclab/isaaclab/cloner/clone_plan.py:10-120]() |
| Fabric | Nvidia Omniverse GPU-accelerated transform / data management | `isaaclab.sim.utils.fabric_utils` |
| SDP | Scene Data Provider, exposes synchronized GPU data buffers | `isaaclab.scene_data.SceneDataProvider` [source/isaaclab/isaaclab/scene_data.py:10-100]() |
| LEAPP | Policy export and deployment system supporting JIT/ONNX | `isaaclab.leapp.export` |
| OVRTX | Omniverse RTX path-tracing renderer with tiled output | `isaaclab_ov.renderers.ovrtx_renderer.OVRTXRenderer` [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer.py:1-180]() |
| MJWarp | Warp-accelerated MuJoCo-like Newton physics solver | `isaaclab_newton.physics.mjwarp_manager_cfg` |
| Kamino | Specialized Newton solver for articulated robotics | `isaaclab_newton.physics.kamino_manager` |
| VBD | Newton compliant variational solver | `isaaclab_newton.physics.vbd_manager_cfg` |
| XPBD | Extended Position Based Dynamics solver | `isaaclab_newton.physics.xpbd_manager_cfg` |
| MPM | Material Point Method deformable solver | `isaaclab_newton.physics.mpm_manager` |
| Kit / Kit-less | Omniverse Kit GUI runtime vs headless execution | `isaaclab.app.AppLauncher` |
| RenderVar | Per-renderer output channels for color, depth, segmentation | `isaaclab_ov.renderers.ovrtx_usd` |
| Tiled Camera | Camera subdividing output into tiles for high-res streaming | `isaaclab.sensors.camera.TiledCamera` |
| Manager Terms | Modular units for environment actions, observations, rewards | `isaaclab.managers.ManagerTermBase` |
| Presets | Pre-set configuration profiles for tasks and environments | `isaaclab_tasks.utils` |
| Retargeter | Device-to-robot command graph for teleoperation | `isaaclab_teleop.devices` |
| Mimic Subtask | Trajectory sub-segments used for imitation learning demos | `isaaclab.envs.ManagerBasedRLMimicEnv` |

Sources: [source/isaaclab/isaaclab/cloner/clone_plan.py:10-120](), [source/isaaclab/isaaclab/scene_data.py:10-100](), [source/isaaclab_ov/isaaclab_ov/renderers/ovrtx_renderer.py:1-180]()