<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Simulation Stack · fetched 2026-12-07 -->

# Simulation Stack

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



The Simulation Stack provides GPU-accelerated physics simulation through MuJoCo-Warp integration. The `Simulation` class orchestrates parallel execution of multiple environments, manages CUDA graph optimization, and exposes simulation state through PyTorch tensors.

Related pages:
- [3.2 Entity System]() — High-level abstractions over simulation data
- [3.3 Scene System]() — Builds MuJoCo models from entities
- [4.8 Domain Randomization]() — Uses `expand_model_fields` for per-environment parameters

---

## Overview

The Simulation Stack bridges Python RL code and GPU-accelerated physics:

| Component | Purpose | Key Classes |
|-----------|---------|-------------|
| **Simulation** | Orchestrator managing GPU execution and CUDA graphs | `Simulation` [src/mjlab/sim/sim.py:199-216]() |
| **Configuration** | Physics parameters and optimization settings | `SimulationCfg`, `MujocoCfg` [src/mjlab/sim/sim.py:98-178]() |
| **Data Bridge** | Zero-copy PyTorch tensor interface to MuJoCo data | `WarpBridge`, `TorchArray` [src/mjlab/sim/sim_data.py:15-194]() |

The stack enables thousands of parallel environments executing physics steps simultaneously on GPU, with CUDA graph capture for maximum throughput.

**Sources:** [src/mjlab/sim/sim.py:199-216](), [src/mjlab/sim/sim_data.py:1-194]()

---

## Architecture

### System Components

**Simulation Stack Layers**

```mermaid
graph TB
    subgraph "Python API Layer"
        Sim["Simulation"]
        SimCfg["SimulationCfg"]
        MjCfg["MujocoCfg"]
        NanGuard["NanGuard"]
    end
    
    subgraph "Bridge Layer (sim_data.py)"
        WarpBridge["WarpBridge"]
        TorchArray["TorchArray"]
        ModelBridge["sim.model<br/>(ModelBridge)"]
        DataBridge["sim.data<br/>(DataBridge)"]
    end
    
    subgraph "MuJoCo-Warp Layer"
        WpModel["sim.wp_model<br/>(mjwarp.Model)"]
        WpData["sim.wp_data<br/>(mjwarp.Data)"]
        MjStep["mjwarp.step()"]
        MjForward["mjwarp.forward()"]
        MjReset["mjwarp.reset_data()"]
    end
    
    subgraph "CUDA Optimization Layer"
        StepGraph["sim.step_graph"]
        ForwardGraph["sim.forward_graph"]
        ResetGraph["sim.reset_graph"]
        WpDevice["sim.wp_device<br/>(warp.Device)"]
    end
    
    Sim --> SimCfg
    Sim --> MjCfg
    Sim --> NanGuard
    Sim --> ModelBridge
    Sim --> DataBridge
    
    ModelBridge --> WarpBridge
    DataBridge --> WarpBridge
    WarpBridge --> TorchArray
    
    ModelBridge --> WpModel
    DataBridge --> WpData
    
    Sim --> StepGraph
    Sim --> ForwardGraph
    Sim --> ResetGraph
    
    StepGraph -.captures.-> MjStep
    ForwardGraph -.captures.-> MjForward
    ResetGraph -.captures.-> MjReset
    
    MjStep --> WpModel
    MjStep --> WpData
    MjForward --> WpModel
    MjForward --> WpData
    MjReset --> WpModel
    MjReset --> WpData
    
    StepGraph --> WpDevice
    ForwardGraph --> WpDevice
    ResetGraph --> WpDevice
```

**Sources:** [src/mjlab/sim/sim.py:199-316](), [src/mjlab/sim/sim_data.py:183-228]()

---

## Simulation Class

The `Simulation` class is the main entry point for GPU-accelerated physics. It wraps MuJoCo-Warp objects and provides methods for stepping, resetting, and querying simulation state.

### Core Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `cfg` | `SimulationCfg` | Configuration parameters [src/mjlab/sim/sim.py:231-231]() |
| `num_envs` | `int` | Number of parallel environments [src/mjlab/sim/sim.py:234-234]() |
| `device` | `str` | Device identifier (e.g. "cuda:0") [src/mjlab/sim/sim.py:232-232]() |
| `wp_device` | `wp.Device` | Warp device handle [src/mjlab/sim/sim.py:233-233]() |
| `mj_model` | `mujoco.MjModel` | Compiled MuJoCo model [src/mjlab/sim/sim.py:266-266]() |
| `mj_data` | `mujoco.MjData` | Single-environment MuJoCo data [src/mjlab/sim/sim.py:267-267]() |
| `wp_model` | `mjwarp.Model` | GPU model (batched) [src/mjlab/sim/sim.py:269-269]() |
| `wp_data` | `mjwarp.Data` | GPU data (batched) [src/mjlab/sim/sim.py:274-274]() |
| `model` | `ModelBridge` | PyTorch interface to model [src/mjlab/sim/sim.py:284-284]() |
| `data` | `DataBridge` | PyTorch interface to data [src/mjlab/sim/sim.py:285-285]() |

**Sources:** [src/mjlab/sim/sim.py:231-285]()

### Initialization Flow

**Simulation.__init__() Sequence**

```mermaid
sequenceDiagram
    participant User
    participant Sim as "Simulation"
    participant MjAPI as "mujoco"
    participant MjWarp as "mjwarp"
    participant Warp as "warp"
    
    User->>Sim: "Simulation(num_envs, cfg, model, device)"
    Note over Sim: "self.cfg = cfg<br/>self.device = device<br/>self.num_envs = num_envs"
    
    Sim->>MjAPI: "cfg.mujoco.apply(model)"
    Note over MjAPI: "model.opt.timestep = cfg.mujoco.timestep<br/>model.opt.solver = cfg.mujoco.solver<br/>model.opt.gravity = cfg.mujoco.gravity"
    
    Sim->>MjAPI: "self._mj_data = MjData(model)"
    Sim->>MjAPI: "mj_forward(model, data)"
    Note over MjAPI: "Initialize single-env reference data"
    
    Sim->>Warp: "wp.ScopedDevice(device)"
    Sim->>MjWarp: "self._wp_model = mjwarp.put_model(model)"
    Note over MjWarp: "Transfer model to GPU<br/>Set broadphase and filters"
    
    Sim->>MjWarp: "self._wp_data = mjwarp.put_data(model, data,<br/>nworld=num_envs, nconmax, njmax)"
    Note over MjWarp: "Allocate batched GPU arrays:<br/>qpos[num_envs, nq]<br/>qvel[num_envs, nv]<br/>ctrl[num_envs, nu]"
    
    Sim->>Sim: "self._model_bridge = WarpBridge(wp_model, nworld=num_envs)"
    Sim->>Sim: "self._data_bridge = WarpBridge(wp_data)"
    Note over Sim: "Create PyTorch tensor interface<br/>sim.model, sim.data"
    
    Sim->>Sim: "self.create_graph()"
    Note over Sim: "Capture CUDA graphs for<br/>step(), forward(), reset()"
    
    Sim->>Sim: "self.nan_guard = NanGuard(cfg.nan_guard, num_envs, model)"
```

**Sources:** [src/mjlab/sim/sim.py:221-298]()

---

## Configuration

### SimulationCfg

The `SimulationCfg` dataclass configures simulation-level parameters:

| Field | Type | Default | Purpose |
|-------|------|---------|---------|
| `nconmax` | `int \| None` | `None` | Max contacts per world [src/mjlab/sim/sim.py:157-161]() |
| `njmax` | `int \| None` | `None` | Max constraints per world [src/mjlab/sim/sim.py:162-166]() |
| `broadphase` | `Literal` | `None` | Collision algorithm [src/mjlab/sim/sim.py:168-169]() |
| `broadphase_filter` | `tuple` | `None` | Bounding-volume filters [src/mjlab/sim/sim.py:170-173]() |
| `mujoco` | `MujocoCfg` | `MujocoCfg()` | Physics parameters [src/mjlab/sim/sim.py:176-176]() |
| `nan_guard` | `NanGuardCfg` | `NanGuardCfg()` | NaN detection settings [src/mjlab/sim/sim.py:177-177]() |

**Sources:** [src/mjlab/sim/sim.py:156-177]()

### MujocoCfg

The `MujocoCfg` dataclass specifies MuJoCo physics parameters and applies them to `MjModel` via `apply()` [src/mjlab/sim/sim.py:127-153]().

| Category | Fields | Purpose |
|----------|--------|---------|
| **Integrator** | `timestep`, `integrator` | Time step and method [src/mjlab/sim/sim.py:102-103]() |
| **Friction** | `impratio`, `cone` | Friction model [src/mjlab/sim/sim.py:106-107]() |
| **Solver** | `jacobian`, `solver`, `iterations`, `tolerance` | Solver config [src/mjlab/sim/sim.py:110-113]() |
| **Line Search** | `ls_iterations`, `ls_tolerance` | Line search parameters [src/mjlab/sim/sim.py:114-115]() |
| **Other** | `gravity`, `disableflags`, `enableflags` | Global settings [src/mjlab/sim/sim.py:119-125]() |

**Sources:** [src/mjlab/sim/sim.py:98-153](), [tests/test_sim.py:49-63]()

---

## MuJoCo-Warp Integration

### Model and Data Transfer

The Simulation class uses `mjwarp.put_model()` [src/mjlab/sim/sim.py:269-269]() and `mjwarp.put_data()` [src/mjlab/sim/sim.py:274-274]() to transfer MuJoCo structures to GPU.

**Sources:** [src/mjlab/sim/sim.py:269-278]()

### WarpBridge and TorchArray

The `WarpBridge` class [src/mjlab/sim/sim_data.py:183-194]() wraps `mjwarp.Model` and `mjwarp.Data` to provide a PyTorch tensor interface. It uses `TorchArray` [src/mjlab/sim/sim_data.py:15-40]() to wrap individual `wp.array` objects as `torch.Tensor` proxies with zero-copy memory sharing [src/mjlab/sim/sim_data.py:27-27]().

```mermaid
graph TB
    subgraph "WarpBridge Interface"
        Bridge["WarpBridge"]
        Cache["_wrapped_cache"]
    end
    
    subgraph "Warp Arrays"
        WarpArray["wp.array<br/>(GPU memory)"]
    end
    
    subgraph "PyTorch Tensors"
        Tensor["TorchArray (torch.Tensor proxy)<br/>(zero-copy view)"]
    end
    
    Bridge --> Cache
    Bridge --> WarpArray
    Cache --> Tensor
    WarpArray -.->|"wp.to_torch()"| Tensor
```

**Sources:** [src/mjlab/sim/sim_data.py:15-194]()

---

## CUDA Graphs

CUDA graphs capture kernel sequences and replay them with a single launch.

### Graph Capture and Replay

The `Simulation` class captures graphs for `step()`, `forward()`, and `reset()` [src/mjlab/sim/sim.py:312-330](). Capture is performed within `_suspend_gc()` [src/mjlab/sim/sim.py:37-51]() to prevent the garbage collector from finalizing stale Warp Graph objects during capture, which could corrupt the graph [src/mjlab/sim/sim.py:41-43]().

**Critical Warning: Graph Invalidation**
A captured graph holds pointers to GPU memory addresses. If arrays are replaced (e.g., via `expand_model_fields()`), the graph **must** be re-captured via `create_graph()` [src/mjlab/sim/sim.py:202-216]().

**Sources:** [src/mjlab/sim/sim.py:37-51](), [src/mjlab/sim/sim.py:199-216](), [src/mjlab/sim/sim.py:312-330]()

---

## Core Operations

### Step Execution

The `step()` method [src/mjlab/sim/sim.py:364-374]() advances simulation by one physics timestep. It uses `wp.capture_launch()` if graphs are available [src/mjlab/sim/sim.py:371-371]().

### Forward Kinematics

The `forward()` method [src/mjlab/sim/sim.py:356-362]() recomputes derived quantities (like `xpos` or sensors) from the current `qpos` without advancing time.

### Reset

The `reset()` method [src/mjlab/sim/sim.py:376-394]() restores environments to their initial state, supporting selective resets via an environment ID mask [src/mjlab/sim/sim.py:381-384]().

**Sources:** [src/mjlab/sim/sim.py:356-394](), [tests/test_sim.py:114-162]()

---

## Domain Randomization Support

The `expand_model_fields` utility [src/mjlab/sim/randomization.py:20-57]() enables per-environment model parameters by tiling existing 1D model arrays into 2D (per-world) arrays.

### Field Expansion Process

**expand_model_fields() Flow**

```mermaid
graph TD
    Call["sim.expand_model_fields(fields)"]
    Expand["expand_model_fields(wp_model, num_envs, fields)"]
    Note1["Arrays tiled via repeat_array_kernel"]
    
    ClearCache["self._model_bridge._wrapped_cache.clear()"]
    RecreateGraph["self.create_graph()"]
    
    Call --> Expand
    Expand --> Note1
    Note1 --> ClearCache
    ClearCache --> RecreateGraph
```

**Sources:** [src/mjlab/sim/sim.py:410-424](), [src/mjlab/sim/randomization.py:20-57]()

### Default Value Caching

The `get_default_field()` method [src/mjlab/sim/sim.py:426-444]() retrieves original model values from the C MuJoCo model to prevent accumulation during randomization. It caches these values in `_default_model_fields` [src/mjlab/sim/sim.py:435-435]().

**Sources:** [src/mjlab/sim/sim.py:426-444]()

---

