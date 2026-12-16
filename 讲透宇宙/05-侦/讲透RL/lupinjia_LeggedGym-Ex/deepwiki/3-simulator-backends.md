<!-- source: DeepWiki mcp.deepwiki.com · repo lupinjia/LeggedGym-Ex · page 3 Simulator Backends · fetched 2026-12-07 -->

# Simulator Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [legged_gym/__init__.py](legged_gym/__init__.py)
- [legged_gym/simulator/genesis_simulator.py](legged_gym/simulator/genesis_simulator.py)
- [legged_gym/simulator/isaacgym_simulator.py](legged_gym/simulator/isaacgym_simulator.py)
- [legged_gym/simulator/isaaclab_simulator.py](legged_gym/simulator/isaaclab_simulator.py)

</details>



This page is an overview of the three physics backends supported by LeggedGym-Ex: **IsaacGym**, **Genesis**, and **IsaacLab** (Isaac Sim). It covers how the active backend is selected at startup, the common interface all three backends implement, and a high-level comparison of their trade-offs.

For the abstract base class contract that every backend must satisfy, see [Simulator Abstraction Layer](#2.1). For implementation details of each backend, see [Isaac Gym Simulator](#3.1), [Genesis Simulator](#3.2), and [Isaac Lab Simulator](#3.3).

---

## Backend Selection

The active backend is determined at import time in [legged_gym/__init__.py:8-18]() by two factors: the Python interpreter version and the `SIMULATOR` environment variable. The selected backend is stored in the module-level constant `SIMULATOR` which is used throughout the codebase to conditionally import backend-specific code.

| Python Version | Environment Variable | Active Backend | Import Statement |
|---|---|---|---|
| 3.6 ≤ version ≤ 3.8 | *(ignored)* | IsaacGym | `import isaacgym` |
| ≥ 3.10 | `SIMULATOR=genesis` | Genesis | `import genesis as gs` |
| ≥ 3.10 | `SIMULATOR=isaaclab` | IsaacLab | `import isaaclab` |
| ≥ 3.10 | *(other/unset)* | N/A | `ValueError` raised |

**Rationale:** IsaacGym requires Python 3.6–3.8 due to dependencies on older PyTorch/CUDA versions. Genesis and IsaacLab require Python 3.10+ for modern language features and updated dependencies.

**Selection flow diagram:**

```mermaid
flowchart TD
    Start["legged_gym/__init__.py imports"]
    Start --> VersionCheck["sys.version_info check"]
    VersionCheck -->|"version[1] >= 6 and <= 8"| IGym["SIMULATOR = 'isaacgym'"]
    VersionCheck -->|"version[1] >= 10"| EnvCheck["os.getenv('SIMULATOR')"]
    EnvCheck -->|"'genesis'"| Gen["SIMULATOR = 'genesis'"]
    EnvCheck -->|"'isaaclab'"| ILab["SIMULATOR = 'isaaclab'"]
    EnvCheck -->|"other/None"| Error["ValueError: Unsupported SIMULATOR"]
    IGym --> ImportIG["import isaacgym"]
    Gen --> ImportGen["import genesis as gs"]
    ILab --> ImportIL["import isaaclab"]
    ImportIG --> Ready["Backend ready"]
    ImportGen --> Ready
    ImportIL --> Ready
    Error --> Fail["Import fails"]
```

Sources: [legged_gym/__init__.py:8-18](), [legged_gym/__init__.py:19-36]()

---

## Class Hierarchy

All three backends implement the abstract `Simulator` base class defined in [legged_gym/simulator/simulator.py](), and are exported from [legged_gym/simulator/__init__.py]().

`BaseTask` reads the module-level `SIMULATOR` string and instantiates exactly one concrete class [legged_gym/envs/base/base_task.py:41-48]().

**Class relationships diagram:**

```mermaid
classDiagram
    class Simulator {
        <<abstract>>
        +step()
        +post_physics_step()
        +reset_idx(env_ids)
        +reset_dofs(env_ids, dof_pos, dof_vel)
        +reset_root_states(env_ids, base_pos, base_quat, base_lin_vel, base_ang_vel)
        +update_sensors()
        +update_terrain_curriculum(env_ids, move_up, move_down)
        +push_robots()
        +draw_debug_vis()
        +set_viewer_camera(eye, target)
        #_parse_cfg()
        #_create_sim()
        #_create_envs()
        #_init_buffers()
        #_init_height_points()
        #_get_env_origins()
        #_update_surrounding_heights()
        #_compute_torques(actions)
        #_init_domain_params()
        #_randomize_friction(env_ids)
        #_randomize_base_mass(env_ids)
        #_randomize_com_displacement(env_ids)
        #_randomize_joint_armature(env_ids)
        #_randomize_joint_friction(env_ids)
        #_randomize_joint_damping(env_ids)
        #_randomize_pd_gain(env_ids)
    }
    class IsaacGymSimulator {
        +step()
        +post_physics_step()
        +reset_idx()
    }
    class GenesisSimulator {
        +step()
        +post_physics_step()
        +reset_idx()
    }
    class IsaacLabSimulator {
        +step()
        +post_physics_step()
        +reset_idx()
    }
    class BaseTask {
        +simulator : Simulator
    }
    Simulator <|-- IsaacGymSimulator
    Simulator <|-- GenesisSimulator
    Simulator <|-- IsaacLabSimulator
    BaseTask --> Simulator : "instantiates one of"
```

Sources: [legged_gym/simulator/simulator.py:1-36](), [legged_gym/simulator/__init__.py:1-4](), [legged_gym/envs/base/base_task.py:41-48]()

---

## Backend Comparison

The following table summarizes the practical trade-offs between the three backends based on their implementation characteristics and capabilities.

| Feature | IsaacGym | Genesis | IsaacLab (Isaac Sim) |
|---|---|---|---|
| **Primary strength** | Fastest training throughput | Balanced speed + advanced physics | Most realistic rendering |
| **Rendering quality** | Basic | Medium | High (ray tracing) |
| **Training speed** | Fastest | Fast | Slower |
| **Fluid / soft-body support** | No | Yes | Limited |
| **Python version** | 3.6–3.8 | ≥ 3.10 | ≥ 3.10 |
| **Backend selection** | Automatic (by Python version) | `SIMULATOR=genesis` | `SIMULATOR=isaaclab` |
| **Simulator class** | `IsaacGymSimulator` | `GenesisSimulator` | `IsaacLabSimulator` |
| **Implementation file** | `isaacgym_simulator.py` | `genesis_simulator.py` | `isaaclab_simulator.py` |
| **Core API** | `gymapi.Gym` | `gs.Scene` | `SimulationContext` |
| **Robot representation** | Actor handles | `gs.morphs.URDF` entity | `Articulation` object |
| **Environment creation** | Per-env loop | Batch build | Clone-based |
| **Domain randomization timing** | Creation-time | Per-reset | Runtime modifiable |
| **Terrain: plane** | ✓ | ✓ | ✓ |
| **Terrain: heightfield** | ✓ | ✓ | ✗ (not implemented) |
| **Terrain: trimesh** | ✓ | ✗ (not validated) | ✓ |
| **Depth camera** | WarpCam (warp-based) | `gs.sensors.DepthCamera` | `ContactSensor` framework |
| **Contact sensing** | Net force tensor | `get_links_net_contact_force()` | `ContactSensor.data` |
| **State access** | Wrapped GPU tensors | Entity methods | Articulation properties |

Sources: [README.md:15-19](), [legged_gym/simulator/isaacgym_simulator.py:1-50](), [legged_gym/simulator/genesis_simulator.py:242-333](), [legged_gym/simulator/isaaclab_simulator.py:186-248]()

---

## Shared Initialization Sequence

Every backend follows the same construction order, enforced by `Simulator.__init__()`. The abstract base class ensures consistent initialization across all backends.

**Initialization sequence diagram:**

```mermaid
sequenceDiagram
    participant BaseTask
    participant Simulator["Simulator\n(concrete subclass)"]
    participant SimAPI["Backend API\n(gymapi/gs/isaaclab)"]
    
    BaseTask->>Simulator: "__init__(cfg, sim_params, device, headless)"
    Note over Simulator: Store configuration
    Simulator->>Simulator: "_parse_cfg()"
    Note over Simulator: Extract control_dt,<br/>debug flags, etc.
    Simulator->>Simulator: "_create_sim()"
    Simulator->>SimAPI: "Create simulation context"
    Note over SimAPI: gymapi.create_sim() /<br/>gs.Scene() /<br/>SimulationContext()
    SimAPI-->>Simulator: "Simulation handle"
    Simulator->>Simulator: "Add terrain (plane/heightfield/trimesh)"
    Simulator->>Simulator: "_create_envs()"
    Simulator->>SimAPI: "Load robot assets"
    Simulator->>SimAPI: "Create num_envs instances"
    SimAPI-->>Simulator: "Environment handles"
    Simulator->>Simulator: "Find link indices (feet, termination, etc.)"
    Simulator->>Simulator: "_init_buffers()"
    Note over Simulator: Allocate tensors for:<br/>base_pos, dof_pos, forces,<br/>heights, depth_images
    Simulator->>Simulator: "_init_domain_params()"
    Note over Simulator: Initialize DR buffers:<br/>friction, mass, COM, gains
    Simulator-->>BaseTask: "Simulator ready"
```

After construction, `BaseTask` stores the `simulator` object and uses it for all physics interactions. The environment classes (`LeggedRobot` and subclasses) access physics state via properties like `self.simulator.base_lin_vel`, `self.simulator.dof_pos`, and call methods like `step()`, `post_physics_step()`, `reset_idx()`.

Sources: [legged_gym/simulator/simulator.py:7-18](), [legged_gym/envs/base/base_task.py:41-48](), [legged_gym/simulator/isaacgym_simulator.py:221-364](), [legged_gym/simulator/genesis_simulator.py:242-421](), [legged_gym/simulator/isaaclab_simulator.py:186-468]()

---

## Domain Randomisation Support

All three backends implement the same set of domain randomisation methods. These are called from `reset_idx` when the corresponding flag is set in the environment configuration.

| Method | Parameter randomised |
|---|---|
| `_randomize_friction` | Link surface friction coefficients |
| `_randomize_base_mass` | Added mass on the base body |
| `_randomize_com_displacement` | Centre-of-mass offset (x, y, z) |
| `_randomize_joint_armature` | Rotor inertia per joint |
| `_randomize_joint_friction` | Viscous joint friction |
| `_randomize_joint_damping` | Joint damping coefficient |
| `_randomize_pd_gain` | PD controller `kp` and `kd` scale factors |

The randomised values are stored in per-environment tensors and exposed as properties (e.g., `dr_friction_values`, `dr_added_base_mass`, `dr_kp_scale`) so that environments can include them in privileged observations.

Sources: [legged_gym/simulator/simulator.py:172-240](), [legged_gym/simulator/genesis_simulator.py:62-78](), [legged_gym/simulator/isaaclab_simulator.py:66-84]()

---

## Per-Backend Summaries

### IsaacGym — `IsaacGymSimulator`

- Uses the NVIDIA Isaac Gym Preview API, which requires Python 3.6–3.8 and a compatible CUDA-enabled GPU.
- Environments are vectorised natively in GPU memory; all environment instances share a single GPU simulation context.
- Supports `plane`, `heightfield`, and `trimesh` terrain types.
- Optional WarpCam depth-sensor integration for depth-image-based navigation policies.
- Detailed documentation: [Isaac Gym Simulator](#3.1).

### Genesis — `GenesisSimulator`

- Uses the [Genesis](https://github.com/Genesis-Embodied-AI/Genesis) physics engine (`import genesis as gs`).
- Scene is constructed via `gs.Scene` with a Newton constraint solver [legged_gym/simulator/genesis_simulator.py:229-257]().
- All environments are instances inside a single `gs.Scene`; the scene is built once with `self._scene.build(n_envs=self._num_envs)`.
- Supports `plane` and `heightfield` terrain; trimesh is present in code but marked as unvalidated.
- Depth images are obtained through the Genesis camera API (`_update_depth_images`).
- Detailed documentation: [Genesis Simulator](#3.2).

### IsaacLab — `IsaacLabSimulator`

- Uses the Isaac Lab framework on top of Isaac Sim (Omniverse), requiring Python ≥ 3.10 and `SIMULATOR=isaaclab`.
- Simulation context is a `sim_utils.SimulationContext`; the robot is represented as an `Articulation` object cloned across all environments via `Cloner` [legged_gym/simulator/isaaclab_simulator.py:164-184]().
- Contact detection uses `ContactSensor` from `isaaclab.sensors`.
- Stepping includes a decimation loop: the inner physics step runs `cfg.control.decimation` times per control step, with rendering called once outside the loop [legged_gym/simulator/isaaclab_simulator.py:29-41]().
- Supports `plane` and `trimesh` terrain; heightfield is not yet implemented.
- Detailed documentation: [Isaac Lab Simulator](#3.3).

Sources: [legged_gym/simulator/genesis_simulator.py:229-320](), [legged_gym/simulator/isaaclab_simulator.py:164-329](), [README.md:12-19]()

---

