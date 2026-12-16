<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Simulation API · fetched 2026-12-07 -->

# Simulation API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mjlab/sim/randomization.py](src/mjlab/sim/randomization.py)
- [src/mjlab/sim/sim.py](src/mjlab/sim/sim.py)
- [src/mjlab/sim/sim_data.py](src/mjlab/sim/sim_data.py)
- [tests/fixtures/tendon_finger.xml](tests/fixtures/tendon_finger.xml)
- [tests/test_builtin_sensor.py](tests/test_builtin_sensor.py)
- [tests/test_sim.py](tests/test_sim.py)
- [tests/test_sim_data.py](tests/test_sim_data.py)

</details>



This page documents the `Simulation` class and its configuration interfaces, which provide GPU-accelerated physics simulation powered by MuJoCo-Warp. The Simulation API handles the low-level physics engine, batched parallel environments, and CUDA graph optimization.

For conceptual explanation of the simulation stack architecture, see [Simulation Stack](#3.1). For higher-level environment orchestration, see [Entity and Scene API](#6.1).

---

## Overview

The Simulation API consists of three primary classes:

| Class | Purpose | File |
|-------|---------|------|
| `Simulation` | GPU-accelerated physics simulation wrapper | [src/mjlab/sim/sim.py:199-199]() |
| `SimulationCfg` | Configuration for simulation parameters | [src/mjlab/sim/sim.py:156-156]() |
| `MujocoCfg` | MuJoCo-specific physics parameters | [src/mjlab/sim/sim.py:98-98]() |

The `Simulation` class wraps MuJoCo-Warp (`mjwarp`) to enable batched simulation of multiple environments on GPU with CUDA graph optimization.

**Simulation Initialization Flow**

```mermaid
graph TB
    MjModel["mujoco.MjModel<br/>(compiled scene)"]
    SimCfg["SimulationCfg<br/>nconmax, njmax, broadphase"]
    MujoCfg["MujocoCfg<br/>timestep, integrator, solver"]
    
    Simulation["Simulation.__init__()"]
    
    ApplyCfg["Apply MujocoCfg<br/>to mj_model"]
    CreateData["Create mujoco.MjData"]
    Forward["mujoco.mj_forward()"]
    
    PutModel["mjwarp.put_model()<br/>→ wp_model"]
    PutData["mjwarp.put_data()<br/>→ wp_data (batched)"]
    
    ModelBridge["WarpBridge(_wp_model)<br/>→ self.model"]
    DataBridge["WarpBridge(_wp_data)<br/>→ self.data"]
    
    CreateGraph["create_graph()<br/>CUDA graph capture"]
    NanGuard["NanGuard initialization"]
    
    SimCfg --> Simulation
    MjModel --> Simulation
    Simulation --> ApplyCfg
    MujoCfg --> ApplyCfg
    ApplyCfg --> CreateData
    CreateData --> Forward
    Forward --> PutModel
    PutModel --> PutData
    SimCfg --> PutData
    PutData --> ModelBridge
    PutData --> DataBridge
    ModelBridge --> CreateGraph
    CreateGraph --> NanGuard
```

**Sources:** [src/mjlab/sim/sim.py:221-271]()

---

## Configuration Classes

### MujocoCfg

`MujocoCfg` controls MuJoCo physics engine parameters. All settings are applied to the compiled `mujoco.MjModel` via the `apply()` method.

**Key Configuration Parameters**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `timestep` | `float` | `0.002` | Physics timestep in seconds |
| `integrator` | `"euler"` \| `"implicitfast"` | `"implicitfast"` | Integration method |
| `solver` | `"newton"` \| `"cg"` \| `"pgs"` | `"newton"` | Constraint solver algorithm |
| `iterations` | `int` | `100` | Maximum solver iterations |
| `tolerance` | `float` | `1e-8` | Solver convergence tolerance |
| `ls_iterations` | `int` | `50` | Line search iterations |
| `ls_tolerance` | `float` | `0.01` | Line search tolerance |
| `ccd_iterations` | `int` | `50` | Continuous collision detection iterations |
| `cone` | `"pyramidal"` \| `"elliptic"` | `"pyramidal"` | Friction cone type |
| `impratio` | `float` | `1.0` | Ratio of friction-to-normal constraint impedance |
| `gravity` | `tuple[float, float, float]` | `(0, 0, -9.81)` | Gravity vector (m/s²) |
| `jacobian` | `"auto"` \| `"dense"` \| `"sparse"` | `"auto"` | Jacobian computation mode |
| `disableflags` | `tuple[str, ...]` | `()` | MuJoCo option disable flags |
| `enableflags` | `tuple[str, ...]` | `()` | MuJoCo option enable flags |

**Configuration Application**

```mermaid
graph LR
    MujocoCfg["MujocoCfg"]
    Apply["apply(model)"]
    MjModel["mujoco.MjModel"]
    MjOpt["model.opt<br/>(mjOption)"]
    
    Maps["_INTEGRATOR_MAP<br/>_SOLVER_MAP<br/>_CONE_MAP<br/>_JACOBIAN_MAP"]
    
    MujocoCfg --> Apply
    Apply --> MjModel
    MjModel --> MjOpt
    Maps --> Apply
```

The `apply()` method converts string literals to MuJoCo enums using predefined mapping dictionaries [src/mjlab/sim/sim.py:53-70]() and sets all parameters on `model.opt` [src/mjlab/sim/sim.py:127-152]().

**Sources:** [src/mjlab/sim/sim.py:98-152](), [tests/test_sim.py:45-87]()

### SimulationCfg

`SimulationCfg` controls MuJoCo-Warp specific settings and allocates memory for batched simulation.

**Key Configuration Parameters**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `nconmax` | `int \| None` | `None` | Max contacts per world (heuristic if None) |
| `njmax` | `int \| None` | `None` | Max constraints per world (heuristic if None) |
| `broadphase` | `"nxn"` \| `"sap_tile"` \| `"sap_segmented"` | `None` | Broadphase collision algorithm |
| `broadphase_filter` | `tuple[str, ...]` | `None` | Filters (plane, sphere, aabb, obb) |
| `contact_sensor_maxmatch` | `int` | `64` | Max sensor matches per contact |
| `mujoco` | `MujocoCfg` | `MujocoCfg()` | Nested MuJoCo configuration |
| `nan_guard` | `NanGuardCfg` | `NanGuardCfg()` | NaN detection configuration |

**Memory Allocation and Collision Settings**

- **`nconmax`**: Contacts exist in large heterogeneous arrays: one world may have more than `nconmax` contacts, but the average must fit within allocation [src/mjlab/sim/sim.py:157-161]().
- **`njmax`**: Constraint arrays are batched by world: no world may have more than `njmax` constraints [src/mjlab/sim/sim.py:162-166]().
- **`broadphase`**: Allows overriding the default MuJoCo Warp collision algorithm [src/mjlab/sim/sim.py:168-169]().
- **`ls_parallel`**: This parameter is **deprecated** and ignored as of MuJoCo Warp 3.10 [src/mjlab/sim/sim.py:180-186]().

**Sources:** [src/mjlab/sim/sim.py:156-197]()

---

## Simulation Class

### Initialization

```python
Simulation(num_envs: int, cfg: SimulationCfg, model: mujoco.MjModel, device: str)
```

**Parameters:**
- `num_envs`: Number of parallel environments to simulate [src/mjlab/sim/sim.py:223-223]()
- `cfg`: Simulation configuration [src/mjlab/sim/sim.py:224-224]()
- `model`: Compiled MuJoCo model [src/mjlab/sim/sim.py:225-225]()
- `device`: Device string (e.g., `"cuda:0"`) [src/mjlab/sim/sim.py:226-226]()

**Initialization Steps:**

1. Apply `MujocoCfg` to `mj_model` [src/mjlab/sim/sim.py:242-242]().
2. Create single `mujoco.MjData` and run initial forward pass [src/mjlab/sim/sim.py:243-244]().
3. Upload model to Warp via `mjwarp.put_model()` [src/mjlab/sim/sim.py:248-248]().
4. Apply Warp-only settings (broadphase, etc.) to `wp_model.opt` [src/mjlab/sim/sim.py:249-249]().
5. Upload data to Warp via `mjwarp.put_data()` with `nworld=num_envs` [src/mjlab/sim/sim.py:252-258]().
6. Create `WarpBridge` wrappers for tensor access [src/mjlab/sim/sim.py:263-264]().
7. Capture CUDA graphs if GPU is available [src/mjlab/sim/sim.py:269-269]().
8. Initialize `NanGuard` for NaN detection [src/mjlab/sim/sim.py:271-271]().

**Sources:** [src/mjlab/sim/sim.py:221-271]()

### Properties

The `Simulation` class exposes both native MuJoCo objects and bridge objects for data access:

| Property | Type | Description |
|----------|------|-------------|
| `mj_model` | `mujoco.MjModel` | CPU MuJoCo model (single instance) |
| `mj_data` | `mujoco.MjData` | CPU MuJoCo data (single instance) |
| `wp_model` | `mjwarp.Model` | Warp model (GPU) |
| `wp_data` | `mjwarp.Data` | Warp data (batched, GPU) |
| `model` | `ModelBridge` | Tensor interface to `wp_model` |
| `data` | `DataBridge` | Tensor interface to `wp_data` |
| `num_envs` | `int` | Number of parallel environments |
| `device` | `str` | Device string |
| `wp_device` | `wp.Device` | Warp device object |
| `use_cuda_graph` | `bool` | Whether CUDA graphs are enabled |
| `nan_guard` | `NanGuard` | NaN detection utility |

**Bridge Objects**

The `model` and `data` properties return `WarpBridge` instances that provide PyTorch tensor views of MuJoCo-Warp data. Type aliases provide IDE support [src/mjlab/sim/sim.py:24-31]():

```python
if TYPE_CHECKING:
  ModelBridge = mjwarp.Model
  DataBridge = mjwarp.Data
else:
  ModelBridge = WarpBridge
  DataBridge = WarpBridge
```

This allows accessing simulation state as PyTorch tensors with zero-copy memory sharing [src/mjlab/sim/sim_data.py:1-5]():

```python
qpos = sim.data.qpos  # torch.Tensor of shape (num_envs, nq)
qvel = sim.data.qvel  # torch.Tensor of shape (num_envs, nv)
ctrl = sim.data.ctrl  # torch.Tensor of shape (num_envs, nu)
```

**Sources:** [src/mjlab/sim/sim.py:291-313](), [src/mjlab/sim/sim_data.py:183-221]()

---

## Simulation Control Methods

### forward()

```python
def forward() -> None
```

Computes forward dynamics for all environments without integrating in time. This evaluates kinematics, inertia, and forces based on the current `qpos` and `qvel`. Uses CUDA graph if available [src/mjlab/sim/sim.py:328-329]().

**When to use:** After modifying `qpos`/`qvel` directly to recompute derived quantities like `xpos` before reading observations [tests/test_sim.py:163-189]().

**Sources:** [src/mjlab/sim/sim.py:326-331]()

### step()

```python
def step() -> None
```

Advances simulation by one physics timestep for all environments. Performs forward dynamics, constraint solving, and time integration. Wrapped with `NanGuard` context manager for automatic NaN detection [src/mjlab/sim/sim.py:335-335]().

Uses CUDA graph if available [src/mjlab/sim/sim.py:336-337]().

**Sources:** [src/mjlab/sim/sim.py:333-339]()

### reset()

```python
def reset(env_ids: torch.Tensor | None = None) -> None
```

Resets simulation data to initial state for specified environments.

**Parameters:**
- `env_ids`: Tensor of environment indices to reset. If `None`, resets all environments [src/mjlab/sim/sim.py:341-341]().

**Behavior:**
- Sets `qpos`, `qvel` to initial values [tests/test_sim.py:114-136]().
- Zeros `qacc_warmstart` (warm-start accelerations).
- Uses `mjwarp.reset_data()` with boolean mask [src/mjlab/sim/sim.py:351-352]().

Uses CUDA graph if available [src/mjlab/sim/sim.py:349-350]().

**Implementation details:**

```mermaid
graph TB
    Reset["reset(env_ids)"]
    CheckIds{"env_ids<br/>is None?"}
    FillTrue["reset_mask.fill_(True)"]
    FillFalse["reset_mask.fill_(False)<br/>reset_mask[env_ids] = True"]
    Graph{"use_cuda_graph?"}
    LaunchGraph["wp.capture_launch(reset_graph)"]
    DirectCall["mjwarp.reset_data(...)"]
    
    Reset --> CheckIds
    CheckIds -->|Yes| FillTrue
    CheckIds -->|No| FillFalse
    FillTrue --> Graph
    FillFalse --> Graph
    Graph -->|Yes| LaunchGraph
    Graph -->|No| DirectCall
```

**Sources:** [src/mjlab/sim/sim.py:341-352](), [tests/test_sim.py:139-161]()

---

## CUDA Graph Optimization

`Simulation` captures CUDA graphs for `step()`, `forward()`, and `reset()` operations to eliminate CPU overhead from repeated kernel dispatches [src/mjlab/sim/sim.py:202-209]().

**Important:** Captured graphs hold pointers to GPU arrays. If arrays are replaced (e.g., via `expand_model_fields()`), `create_graph()` must be called to re-capture graphs with new memory addresses [src/mjlab/sim/sim.py:210-219]().

**Graph Creation**

```mermaid
graph TB
    Init["Simulation.__init__()"]
    CheckCuda{"wp_device.is_cuda<br/>AND<br/>mempool_enabled?"}
    SetFlag["use_cuda_graph = True"]
    CreateGraph["create_graph()"]
    
    CaptureStep["wp.ScopedCapture()<br/>mjwarp.step()"]
    CaptureForward["wp.ScopedCapture()<br/>mjwarp.forward()"]
    CaptureReset["wp.ScopedCapture()<br/>mjwarp.reset_data()"]
    
    StepGraph["self.step_graph"]
    ForwardGraph["self.forward_graph"]
    ResetGraph["self.reset_graph"]
    
    Init --> CheckCuda
    CheckCuda -->|No| End["use_cuda_graph = False"]
    CheckCuda -->|Yes| SetFlag
    SetFlag --> CreateGraph
    CreateGraph --> CaptureStep
    CaptureStep --> StepGraph
    CreateGraph --> CaptureForward
    CaptureForward --> ForwardGraph
    CreateGraph --> CaptureReset
    CaptureReset --> ResetGraph
```

**Sources:** [src/mjlab/sim/sim.py:266-289]()

---

## Domain Randomization Support

### expand_model_fields()

```python
def expand_model_fields(fields: tuple[str, ...]) -> None
```

Expands model fields to support per-environment parameters for domain randomization. This converts 1D model constants into per-world arrays [src/mjlab/sim/randomization.py:20-24]().

**Parameters:**
- `fields`: Tuple of field names to expand (e.g., `("geom_friction", "body_mass")`) [src/mjlab/sim/sim.py:317-317]().

**Behavior:**
1. Validates that fields exist in `mj_model` [src/mjlab/sim/sim.py:319-321]().
2. Calls the module-level `expand_model_fields()` to replace model arrays [src/mjlab/sim/sim.py:323-323]().
3. Clears bridge cache and re-captures CUDA graphs to point to new memory addresses [src/mjlab/sim/sim.py:324-325]().

**Sources:** [src/mjlab/sim/sim.py:317-325](), [src/mjlab/sim/randomization.py:20-57]()

---

## NaN Guard Integration

The `Simulation` class integrates `NanGuard` for automatic NaN detection during physics simulation.

**NaN Detection Flow**

```mermaid
graph LR
    Step["sim.step()"]
    Watch["nan_guard.watch(data)"]
    MjStep["mjwarp.step()"]
    Check["Check for NaNs"]
    Raise["Raise RuntimeError"]
    
    Step --> Watch
    Watch --> MjStep
    MjStep --> Check
    Check -->|NaN detected| Raise
    Check -->|OK| Return["Return"]
```

The `nan_guard.watch()` context manager [src/mjlab/sim/sim.py:335-335]() monitors specified data fields and raises an exception if NaNs are detected.

**Sources:** [src/mjlab/sim/sim.py:271-271](), [src/mjlab/sim/sim.py:335-335]()

---

## Type Aliases and Bridge System

The bridge system provides a clean PyTorch tensor interface to MuJoCo-Warp data structures:

**Bridge Architecture**

```mermaid
graph TB
    WpModel["mjwarp.Model<br/>(Warp C++ struct)"]
    WpData["mjwarp.Data<br/>(Warp C++ struct)"]
    
    ModelBridge["WarpBridge(wp_model)<br/>Tensor view wrapper"]
    DataBridge["WarpBridge(wp_data)<br/>Tensor view wrapper"]
    
    Tensors["PyTorch Tensors<br/>qpos, qvel, ctrl, xpos, ..."]
    
    WpModel --> ModelBridge
    WpData --> DataBridge
    DataBridge --> Tensors
    
    Properties["sim.model<br/>sim.data"]
    
    ModelBridge --> Properties
    DataBridge --> Properties
```

The `WarpBridge` class (defined in `src/mjlab/sim/sim_data.py`) provides `__getattr__` magic to automatically convert Warp arrays to `TorchArray` objects with proper shapes and device placement [src/mjlab/sim/sim_data.py:202-221]().

**Sources:** [src/mjlab/sim/sim.py:24-31](), [src/mjlab/sim/sim_data.py:183-221]()

---

