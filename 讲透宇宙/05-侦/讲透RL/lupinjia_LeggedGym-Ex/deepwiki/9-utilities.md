<!-- source: DeepWiki mcp.deepwiki.com · repo lupinjia/LeggedGym-Ex · page 9 Utilities · fetched 2026-12-07 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/tron1_sf/tron1_sf.py](legged_gym/envs/tron1_sf/tron1_sf.py)
- [legged_gym/utils/helpers.py](legged_gym/utils/helpers.py)

</details>



This page is an index for the utility modules under `legged_gym/utils/` and the Warp-based sensor subsystem under `legged_gym/warp/`. It describes the purpose of each module, what it exports, and how it fits into the overall training and inference pipeline.

- For detailed coverage of terrain generation, see [Terrain Generation](#8.1).
- For detailed coverage of the depth camera system, see [Depth Camera System](#8.2).
- For the Task Registry's role in environment creation, see [Task Registry](#2.3).
- For Policy Exporters, see [Policy Export](#6.3).

---

## Module Overview

All public utility symbols are re-exported through [legged_gym/utils/\_\_init\_\_.py]() so that consumers import from a single location:

```python
from legged_gym.utils import task_registry, get_args, Logger, QuadLogger
```

**Module map:**

```mermaid
graph TD
    subgraph "legged_gym/utils/"
        init["__init__.py\n(re-exports all)"]
        helpers["helpers.py\nget_args, class_to_dict,\nPolicyExporter variants"]
        registry["task_registry.py\nTaskRegistry / task_registry"]
        logger["logger.py\nLogger / QuadLogger"]
        mathutils["math_utils.py\nquaternion & random ops"]
        terrain["terrain.py\nTerrain"]
        terrain_utils["terrain_utils.py\nSubTerrain + terrain fns"]
    end
    subgraph "legged_gym/warp/"
        warpcam["warp_cam.py\nWarpCam"]
        kernels["warp_kernels/warp_camera_kernels.py\nDepthCameraWarpKernels"]
    end

    init --> helpers
    init --> registry
    init --> logger
    init --> mathutils
    terrain --> terrain_utils
    warpcam --> kernels
```

Sources: [legged_gym/utils/\_\_init\_\_.py]()

---

## terrain.py — Terrain Generator

`Terrain` is the top-level class that builds the complete height field or triangle mesh used by simulators. It is instantiated by each simulator backend when the terrain mesh type is `heightfield` or `trimesh`.

**Key attributes set during `__init__`:**

| Attribute | Type | Description |
|---|---|---|
| `height_field_raw` | `np.ndarray[int16]` | 2-D array of raw height samples |
| `env_origins` | `np.ndarray[float, (rows,cols,3)]` | World-space spawn origin for each sub-terrain cell |
| `terrain_meshes` | `list[trimesh.Trimesh]` | Per-cell meshes (trimesh mode only) |
| `terrain_mesh` | `trimesh.Trimesh` | Concatenated final mesh |
| `heightsamples` | alias for `height_field_raw` | Used by simulator backends |

**Generation mode selection:**

```mermaid
flowchart TD
    A["Terrain.__init__()"] --> B{"cfg.curriculum?"}
    B -->|"True"| C["curiculum()"]
    B -->|"False"| D{"cfg.selected?"}
    D -->|"True"| E["selected_terrain()"]
    D -->|"False"| F["randomized_terrain()"]
    C --> G["make_terrain(choice, difficulty)"]
    E --> H["eval(terrain_type)(terrain, **kwargs)"]
    F --> G
    G --> I["add_terrain_to_map(terrain, i, j)"]
```

In `curiculum()` mode, row index encodes difficulty (0 → 1) and column index encodes terrain type. In `randomized_terrain()` mode, both are sampled randomly per cell.

`make_terrain()` selects a primitive terrain function based on a `choice` value compared against cumulative `terrain_proportions`. The supported types are listed in [Terrain Generation](#8.1).

After building all sub-terrain cells, `_add_terrain_border()` appends a solid border mesh around the perimeter to prevent robots from falling out of bounds.

Sources: [legged_gym/utils/terrain.py:37-243]()

---

## terrain_utils.py — Terrain Primitives

Provides `SubTerrain` and the procedural functions called by `Terrain.make_terrain()`.

### SubTerrain

`SubTerrain` is a container for a single grid cell. Every terrain function receives one and writes into it.

| Field | Type | Description |
|---|---|---|
| `height_field_raw` | `np.ndarray[int16, (width, length)]` | Integer height samples |
| `terrain_mesh` | `trimesh.Trimesh` | Mesh for this cell (trimesh mode) |
| `horizontal_scale` | `float` | Meters per pixel |
| `vertical_scale` | `float` | Meters per height unit |

### Heightfield / Trimesh Terrain Functions

Each function accepts a `SubTerrain`, writes `height_field_raw`, and — when `terrain_type == "trimesh"` — also writes `terrain_mesh`.

| Function | Description |
|---|---|
| `random_uniform_terrain` | Random noise, bilinear-interpolated from downsampled grid |
| `pyramid_sloped_terrain` | Inward or outward slope with flat center platform |
| `pyramid_stairs_terrain` | Pyramid stair pattern, calls mesh builders for trimesh mode |
| `discrete_obstacles_terrain` | Random rectangular blocks at discrete heights |
| `stepping_stones_terrain` | Grid of stones with deep pits between |
| `gap_terrain` | Flat ground with a gap ring around center platform |
| `pit_terrain` | Sunken pit at center |
| `wave_terrain` | Sinusoidal wave pattern |

### Trimesh Mesh Builders

Used when `terrain_type == "trimesh"`. They produce watertight meshes without going through the heightfield:

| Function | Produces |
|---|---|
| `mesh_pyramid_stairs_terrain` | Rising stair boxes around a center platform |
| `mesh_inverted_pyramid_stairs_terrain` | Descending (inverted) stair boxes |
| `mesh_gap_terrain` | Flat ground with rectangular gap around platform |
| `mesh_pit_terrain` | Flat ground with sunken pit at center |
| `make_border` | Four box meshes forming a rectangular border ring |
| `convert_heightfield_to_trimesh` | Converts raw `int16` height array to vertex/triangle arrays |

Sources: [legged_gym/utils/terrain_utils.py:1-578]()

---

## math_utils.py — Math Helpers

All functions in `legged_gym/utils/math_utils.py` are decorated with `@torch.jit.script` for use inside compiled RL loops. They are star-imported into `legged_gym/utils/__init__.py`.

| Function | Inputs | Output | Description |
|---|---|---|---|
| `normalize` | `x: Tensor` | `Tensor` | L2-normalize along last dim |
| `quat_mul` | `a, b: Tensor[...,4]` | `Tensor[...,4]` | Hamilton quaternion product |
| `quat_apply` | `a: Tensor[...,4], b: Tensor[...,3]` | `Tensor[...,3]` | Rotate vector by quaternion |
| `quat_apply_yaw` | `quat, vec` | `Tensor` | Rotate by yaw component only |
| `quat_rotate_inverse` | `q: Tensor[...,4], v: Tensor[...,3]` | `Tensor[...,3]` | Inverse quaternion rotation |
| `get_euler_xyz` | `q: Tensor[N,4]` | `Tensor[N,3]` | Roll/pitch/yaw from quaternion |
| `quat_from_euler_xyz` | `roll, pitch, yaw` | `Tensor[...,4]` | Quaternion from Euler angles |
| `wrap_to_pi` | `angles: Tensor` | `Tensor` | Wrap to `[-π, π]` |
| `torch_rand_float` | `lower, upper, shape, device` | `Tensor` | Uniform random float tensor |
| `torch_rand_sqrt_float` | `lower, upper, shape, device` | `Tensor` | Square-root-distributed random tensor |
| `copysign` | `a: float, b: Tensor` | `Tensor` | Apply sign of `b` to `abs(a)` |

These functions are called extensively by both simulator backends and environment classes. For example, `quat_rotate_inverse` is used in `IsaacGymSimulator.post_physics_step()` to express base velocity in the body frame.

Sources: [legged_gym/utils/math_utils.py:1-125]()

---

## logger.py — Logging

Two classes support data collection during inference (`play.py`) and reward analysis.

### Logger

`Logger` tracks time-series state data and per-episode reward sums.

| Method | Description |
|---|---|
| `log_state(key, value)` | Append a scalar to `state_log[key]` |
| `log_states(dict)` | Batch-call `log_state` |
| `log_rewards(dict, num_episodes)` | Accumulate reward entries whose key contains `"rew"` |
| `plot_states()` | Spawn a subprocess that renders a 3×3 matplotlib figure to `./plot.png` |
| `print_rewards()` | Print mean reward per episode to stdout |
| `reset()` | Clear both logs |

The `_plot()` method renders nine subplots: base velocity (x, y, yaw, z), DOF position and velocity, contact forces, torque, and torque–velocity curves.

### QuadLogger

`QuadLogger` extends `Logger` with:

- `save_data_to_xlsx()` — writes all state log columns to an Excel file using `xlsxwriter`. The output path is hard-coded to `EXCEL_FILENAME` [legged_gym/utils/logger.py:19]().
- `_plot()` override — renders a 3×4 grid with quadruped-specific panels: base velocity (x, y, yaw), four per-leg expected contact force traces (`exp_C_frc_fl/fr/rl/rr`), and four per-leg vertical contact force traces.

Sources: [legged_gym/utils/logger.py:1-301]()

---

## task_registry.py — Task Registry

`TaskRegistry` is a singleton that maps string task names to environment class + config pairs. It is described in detail in [Task Registry](#2.3); the summary here focuses on the class structure.

```mermaid
classDiagram
    class TaskRegistry {
        +task_classes: dict
        +env_cfgs: dict
        +train_cfgs: dict
        +register(name, task_class, env_cfg, train_cfg)
        +get_task_class(name) VecEnv
        +get_cfgs(name) Tuple
        +make_env(name, args, env_cfg) Tuple
        +make_alg_runner(env, name, args, train_cfg, log_root) Tuple
    }
```

The module-level `task_registry = TaskRegistry()` singleton is imported by `legged_gym/envs/__init__.py` to register every environment, and by `train.py` and `play.py` as the single entry point for environment construction.

`make_alg_runner` uses `runner_registry.get_runner_class(train_cfg.runner_class_name)` to instantiate the correct PPO runner variant (base, TS, EE, DreamWaQ, CTS).

Sources: [legged_gym/utils/task_registry.py:1-135]()

---

## WarpCam — GPU Depth Camera

`WarpCam` lives in `legged_gym/warp/warp_cam.py` and is instantiated by `IsaacGymSimulator` when `cfg.sensor.use_warp` is `True`. It manages camera intrinsic parameters and launches Warp ray-tracing kernels via CUDA graph capture.

**Relationship between classes:**

```mermaid
classDiagram
    class WarpCam {
        +cfg
        +K_inv: wp.mat44
        +far_plane: float
        +calculate_depth: bool
        +graph: wp.Graph
        +initialize_camera_matrices()
        +init_tensors()
        +create_render_graph_depth_range()
        +create_render_graph_pointcloud()
        +update() Tensor
        +reset(env_ids, value)
    }
    class DepthCameraWarpKernels {
        <<static>>
        +draw_optimized_kernel_depth_range()
        +draw_optimized_kernel_depth_range_segmentation()
        +draw_optimized_kernel_pointcloud()
        +draw_optimized_kernel_pointcloud_segmentation()
        +draw_optimized_kernel_normal_faceID()
    }
    WarpCam --> DepthCameraWarpKernels : "launches kernels"
```

### Camera Intrinsics

`WarpCam.initialize_camera_matrices()` builds a 4×4 matrix `K` from the configured `horizontal_fov_deg` and image `resolution`, then computes `K_inv = wp.inverse(K)`. The matrix accounts for the axis convention difference between Warp (Z-forward) and IsaacGym (X-forward) by swapping rows. `K_inv` is passed directly to every kernel call.

### Render Graph Capture

On the first call to `update()`, the system captures all kernel launches into a Warp CUDA graph (via `wp.capture_begin` / `wp.capture_end`). Subsequent calls replay the graph with `wp.capture_launch`, avoiding CPU-side Python overhead per step.

### Kernel Selection

| Mode | Kernel |
|---|---|
| Depth / range, no segmentation | `draw_optimized_kernel_depth_range` |
| Depth / range + segmentation | `draw_optimized_kernel_depth_range_segmentation` |
| Point cloud, no segmentation | `draw_optimized_kernel_pointcloud` |
| Point cloud + segmentation | `draw_optimized_kernel_pointcloud_segmentation` |
| Surface normals | `draw_optimized_kernel_normal_faceID` |

The `calculate_depth` flag inside `draw_optimized_kernel_depth_range` determines whether the output is the true depth (projection onto principal axis) or the raw ray travel distance (range).

Sources: [legged_gym/warp/warp_cam.py:1-227](), [legged_gym/warp/warp_kernels/warp_camera_kernels.py:1-290]()

---

## helpers.py — CLI and Export Utilities

`legged_gym/utils/helpers.py` provides general-purpose functions used by `train.py` and `play.py`. Its exports (from [legged_gym/utils/\_\_init\_\_.py:1-5]()) are:

| Symbol | Description |
|---|---|
| `get_args()` | Parses CLI arguments (`--task`, `--headless`, `--num_envs`, `--resume`, etc.) |
| `class_to_dict(cls)` | Recursively converts a config class to a plain `dict` |
| `update_class_from_dict(cls, d)` | Applies a `dict` of overrides to a config class |
| `get_load_path(root, load_run, checkpoint)` | Resolves a model checkpoint path from a log directory |
| `get_load_path_ee(...)` | Resolves separate model + estimator paths for EE runner |
| `set_seed(seed)` | Sets PyTorch and NumPy random seeds |
| `PolicyExporter` | Exports base actor-critic to TorchScript |
| `PolicyExporterTS` | Exports teacher-student policy (history encoder + actor) |
| `PolicyExporterEE` | Exports explicit-estimator policy |
| `PolicyExporterWaQ` | Exports DreamWaQ / Walk-these-Ways policy |

For full `PolicyExporter` documentation, see [Policy Export](#6.3).

---

## Dependency Flow

The diagram below shows how the utility modules are consumed by the rest of the framework:

```mermaid
graph LR
    subgraph "entry points"
        train["train.py"]
        play["play.py"]
    end

    subgraph "legged_gym/utils/"
        helpers["helpers.py"]
        registry["task_registry.py"]
        logger["logger.py"]
        mathutils["math_utils.py"]
        terrain["terrain.py"]
    end

    subgraph "legged_gym/warp/"
        warpcam["warp_cam.py"]
    end

    subgraph "simulator backends"
        igym["isaacgym_simulator.py"]
        genesis["genesis_simulator.py"]
        isaaclab["isaaclab_simulator.py"]
    end

    train --> helpers
    train --> registry
    play --> helpers
    play --> registry
    play --> logger

    registry --> helpers

    igym --> terrain
    igym --> mathutils
    igym --> warpcam
    genesis --> terrain
    genesis --> mathutils
    isaaclab --> terrain
    isaaclab --> mathutils
```

Sources: [legged_gym/utils/\_\_init\_\_.py](), [legged_gym/simulator/isaacgym_simulator.py:1-14](), [legged_gym/scripts/train.py:1-7]()

---

