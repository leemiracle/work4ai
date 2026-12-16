<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/mujoco_playground · extra page Actuators and Torch/MuJoCo Bindings · fetched 2026-11-22 -->

# Actuators and Torch/MuJoCo Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/reaf_sim/reaf/simulation/torch/_src/common/actuator_device.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/actuator_device.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/actuator_device_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/actuator_device_test.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/core/device.py](third_party/reaf_sim/reaf/simulation/torch/_src/core/device.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py](third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper_test.py)

</details>



## Purpose and Scope

This page details the implementation of actuated robot interfaces through `ActuatorDevice` transmission inference, multi-input/output (MIMO) actuator support, and the zero-copy PyTorch bindings (`TorchWrapper` and `TorchTensor`) over MuJoCo Warp arrays (`wp.array`). It also documents model modification tracking via `SetConstLevel` bitmasks and default parameter restoration using environment masks (`env_mask`).

Sources: `third_party/reaf_sim/reaf/simulation/torch/_src/common/actuator_device.py` [third_party/reaf_sim/reaf/simulation/torch/_src/common/actuator_device.py:1-262](), `third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py` [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:1-1325]()

---

## 1. ActuatorDevice Transmission Inference and MIMO Support

The `ActuatorDevice` class (`third_party/reaf_sim/reaf/simulation/torch/_src/common/actuator_device.py`) interfaces simulated and real robot actuators by mapping high-level targets to compiled MuJoCo model transmission structures (`mj_model.actuator`) [third_party/reaf_sim/reaf/simulation/torch/_src/common/actuator_device.py:29-158]().

### Transmission Types and Resolution
During initialization via `initialize(simulator)`, `ActuatorDevice` iterates through requested target names and inspects their transmission type (`actuator_trntype`) and spatial addresses [third_party/reaf_sim/reaf/simulation/torch/_src/common/actuator_device.py:95-158]():
- **Joint / Joint-in-Parent**: Resolves joint index (`actuator_trnid`), qpos address (`jnt_qposadr`), dof address (`jnt_dofadr`), and links model specifications [third_party/reaf_sim/reaf/simulation/torch/_src/common/actuator_device.py:120-129]().
- **Tendon**: Resolves tendon indices (`tendon_ids`) for length and velocity measurements [third_party/reaf_sim/reaf/simulation/torch/_src/common/actuator_device.py:130-132]().
- **MIMO / Multi-Input Actuators**: Inspects `actuator_ctrladr` / `actuator_ctrlnum` and `actuator_outadr` / `actuator_outnum` to handle multi-dimensional control inputs and actuator forces (e.g., complex motor or DC-motor models with multiple control channels) [third_party/reaf_sim/reaf/simulation/torch/_src/common/actuator_device.py:111-118]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        AD["ActuatorDevice._name"] --> IM["ActuatorDevice.initialize(simulator)"]
        IM --> MM["simulator.mj_model.actuator(target_name)"]
        MM --> TT{mj_model.actuator_trntype}
        TT -->|mjTRN_JOINT| JNT["Resolve jnt_qposadr & jnt_dofadr"]
        TT -->|mjTRN_TENDON| TEN["Resolve tendon_id"]
        MM --> MIMO["Resolve actuator_ctrladr & actuator_outadr"]
    end
```
*Diagram 1: ActuatorDevice initialization and transmission mapping.*

Sources: `third_party/reaf_sim/reaf/simulation/torch/_src/common/actuator_device.py` [third_party/reaf_sim/reaf/simulation/torch/_src/common/actuator_device.py:29-158]()

---

## 2. TorchWrapper and Zero-Copy Bindings over MuJoCo Warp Arrays

`TorchWrapper` (`third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py`) exposes MuJoCo Warp arrays (`wp.array`) inside `MjModel`, `MjData`, and `MjOption` directly as PyTorch tensors (`torch.Tensor`) without memory duplication [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:14-44]().

### Zero-Copy Architecture
By leveraging Warp's interoperability layer, arrays allocated on CUDA or CPU memory are wrapped dynamically via `wp.to_torch()` or equivalent zero-copy mechanisms. Accessing attributes on a `TorchWrapper` instance returns a `TorchTensor` object that proxies operations directly to the underlying tensor sharing the same memory block.

```mermaid
graph LR
    subgraph "Memory Space"
        WP["wp.array (CUDA / CPU)"]
        PT["torch.Tensor (Zero-Copy View)"]
        WP <-->|Shared Memory Buffer| PT
    end
    subgraph "Code Entity Space"
        TW["TorchWrapper"] -->|"getattr()"| TT["TorchTensor"]
        TT --> PT
    end
```
*Diagram 2: TorchWrapper zero-copy binding architecture.*

Sources: `third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py` [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:1-44]()

---

## 3. SetConstLevel Tracking and Model Mutability

When model parameters (e.g., geom sizes, body masses, inertias) are mutated through the `TorchTensor` wrapper on a `TorchModel`, changes must trigger MuJoCo constant re-evaluations (`mj_setConst`). `TorchWrapper` tracks these writes using `SetConstLevel` bitmask flags [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:46-57]().

### SetConstLevel Flags
Defined in `third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py` [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:46-57]():
- `SetConstLevel.NONE` (`mjw.SetConstGroup.NONE`): No constants require updating [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:52]().
- `SetConstLevel.FIXED` (`mjw.SetConstGroup.FIXED`): Configuration-independent constants [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:53]().
- `SetConstLevel.KIN0` (`mjw.SetConstGroup.KIN0`): Kinematic constants evaluated at `qpos0` [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:54]().
- `SetConstLevel.INERT0` (`mjw.SetConstGroup.INERT0`): Inertial constants evaluated at `qpos0` [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:55]().
- `SetConstLevel.FULL` (`mjw.SetConstGroup.ALL`): Full constant re-evaluation [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:56]().

Field modifications invoke `_create_set_const_callback`, which inspects `SET_CONST_INPUT_LEVELS` and accumulates the required level into `wrapper._pending_set_const` [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:148-170](). The owning environment flushes these pending constants via `Simulator.set_const()` prior to executing forward dynamics.

Sources: `third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py` [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:46-170]()

---

## 4. env_mask Default Restoration

To support environment randomization and batch resets without rebuilding the underlying MuJoCo model, `TorchWrapper` maintains an internal dictionary of pristine defaults (`wrapper._defaults`) [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:160-163]().

- **First Write Cloning**: When a model field is modified for the first time, `_create_set_const_callback` clones the original tensor values into `wrapper._defaults[field_name]` [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:160-163]().
- **Default Restoration**: Sub-environments or specific batch entries designated by an `env_mask` can restore parameters back to their initial XML-compiled default values in-place without re-allocating memory or re-parsing the MJCF specification.

Sources: `third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py` [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:148-170]()

---

