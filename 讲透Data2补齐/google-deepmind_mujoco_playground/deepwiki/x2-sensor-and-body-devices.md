<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/mujoco_playground · extra page Sensor and Body Devices · fetched 2026-11-22 -->

# Sensor and Body Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/reaf_sim/reaf/simulation/torch/_src/common/articulated_device.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/articulated_device.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/articulated_device_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/articulated_device_test.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/batched_camera_device.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/batched_camera_device.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/batched_camera_device_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/batched_camera_device_test.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/camera_device.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/camera_device.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/camera_device_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/camera_device_test.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/clock_device.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/clock_device.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/contact_sensor_device.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/contact_sensor_device.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/contact_sensor_device_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/contact_sensor_device_test.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/delay_buffer.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/delay_buffer.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/delay_buffer_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/delay_buffer_test.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/free_device.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/free_device.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/inside_site_device.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/inside_site_device.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/mujoco_camera_device.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/mujoco_camera_device.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/mujoco_camera_device_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/mujoco_camera_device_test.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/noise_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/noise_test.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/processors.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/processors.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/processors_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/processors_test.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/site_device.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/site_device.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/tactile_device.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/tactile_device.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/tactile_device_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/tactile_device_test.py)

</details>



## Purpose and Scope
This page details the sensor and body device catalog provided by the vendored `reaf-sim` framework under `third_party/reaf_sim/reaf/simulation/torch/_src/common/`. Devices bridge the MuJoCo simulation environment (`simulator.py`, `DeviceLayer`) with state observations and measurements exposed to the task and environment layers. This encompasses camera rendering backends, kinematic and free-floating body trackers, contact and tactile sensors, clock devices, circular delay buffers, and stochastic measurement processors.

---

## 1. Camera Devices and Rendering Backends

The framework implements three primary camera device classes to support different rendering pipelines, parallelism levels, and backends (MuJoCo CPU renderer, MuJoCo Warp ray-caster, and NVIDIA OptiX):

* `MujocoCameraDevice`: Renders scenes using the host-side `mujoco.Renderer` wrapper `[third_party/reaf_sim/reaf/simulation/torch/_src/common/mujoco_camera_device.py:191]`. Supports `RenderMode` bitflags (`RGB`, `DEPTH`, `SEGMENTATION`) `[third_party/reaf_sim/reaf/simulation/torch/_src/common/mujoco_camera_device.py:36]`.
* `CameraDevice`: Utilizes the GPU-accelerated MuJoCo Warp renderer (`mujoco_warp`) and supports ray-casting backends (`'warp'` or `'optix'`) `[third_party/reaf_sim/reaf/simulation/torch/_src/common/camera_device.py:37]`.
* `BatchedMujocoCameraDevice`: Loops over multiple camera configurations within a single entity to maximize raw throughput using Python `mujoco.Renderer` instances per environment without FFI overhead `[third_party/reaf_sim/reaf/simulation/torch/_src/common/batched_camera_device.py:41]`.

```mermaid
graph TD
    subgraph "Camera_Implementations"
        MCD["MujocoCameraDevice\n(mujoco_camera_device.py)"]
        CD["CameraDevice\n(camera_device.py)"]
        BCD["BatchedMujocoCameraDevice\n(batched_camera_device.py)"]
    end

    subgraph "Rendering_Backends"
        CPU["mujoco.Renderer\n(Host CPU/OpenGL)"]
        Warp["mujoco_warp.Renderer\n(GPU Raycaster)"]
        OptiX["OptiX Backend\n(backend='optix')"]
    end

    MCD -->|"Uses"| CPU
    CD -->|"Uses"| Warp
    CD -->|"Configurable"| OptiX
    BCD -->|"Uses"| CPU
```
*Sources: `third_party/reaf_sim/reaf/simulation/torch/_src/common/mujoco_camera_device.py`, `third_party/reaf_sim/reaf/simulation/torch/_src/common/camera_device.py`, `third_party/reaf_sim/reaf/simulation/torch/_src/common/batched_camera_device.py`*

### Rendering Execution Flow
For `MujocoCameraDevice`, `get_scene_data()` handles state acquisition across backends `[third_party/reaf_sim/reaf/simulation/torch/_src/common/mujoco_camera_device.py:140]`:
1. On `Impl.CPP` where `qpos` is `None`, live `mujoco.MjData` (`data.obj`) is returned directly.
2. On `Impl.WARP` or when historical `qpos` is requested, scratch host data is populated via `mujoco.mj_kinematics` and `mujoco.mj_camlight` `[third_party/reaf_sim/reaf/simulation/torch/_src/common/mujoco_camera_device.py:182]`.
3. `render_camera()` updates the scene and extracts requested passes (`RGB`, `DEPTH`, `SEGMENTATION`) into `torch.Tensor` objects placed on `xpu_device` `[third_party/reaf_sim/reaf/simulation/torch/_src/common/mujoco_camera_device.py:93]`.

*Sources: `third_party/reaf_sim/reaf/simulation/torch/_src/common/mujoco_camera_device.py`*

---

## 2. Kinematic, Free, and Articulated Body Devices

Body and articulation entities extract subtree state, kinematics, and spatial tracking metrics directly from `mujoco.MjModel` and `mujoco.MjData`.

### ArticulatedDevice
`ArticulatedDevice` manages the kinematic tree state of robot subtrees, exposing joint positions, velocities, ranges, and home configurations `[third_party/reaf_sim/reaf/simulation/torch/_src/common/articulated_device.py:31]`.
* **Initialization**: Binds joints from `mujoco.MjSpec` or name lists via `simulator.data.bind()` `[third_party/reaf_sim/reaf/simulation/torch/_src/common/articulated_device.py:92]`.
* **Measurements**: Produces `{name}/joint_pos`, `{name}/joint_vel`, `{name}/home_qpos`, `{name}/home_qvel`, and `{name}/joint_range` `[third_party/reaf_sim/reaf/simulation/torch/_src/common/articulated_device.py:122]`.
* **Setters**: Provides `set_qpos()` and `set_qvel()` supporting batched environment masking via `env_mask` `[third_party/reaf_sim/reaf/simulation/torch/_src/common/articulated_device.py:167]`.

### FreeDevice
`FreeDevice` models physics-driven 6-DOF free-floating bodies (e.g., cubes, floating objects) `[third_party/reaf_sim/reaf/simulation/torch/_src/common/free_device.py:29]`.
* **Spec Configuration**: Optionally appends `mujoco.mjtSensor.mjSENS_FRAMEPOS` and `mjSENS_FRAMEQUAT` relative to a `reference_site_name` `[third_party/reaf_sim/reaf/simulation/torch/_src/common/free_device.py:79]`.
* **Measurements**: Exposes `xpos` (3D position), `xquat` (4D orientation quaternion), and `joint_vel` (6-DOF velocity) `[third_party/reaf_sim/reaf/simulation/torch/_src/common/free_device.py:130]`.
* **Setters**: Exposes `set_pos()`, `set_quat()`, and `set_vel()` backed by masked tensor utilities (`tensors.masked_fill`) `[third_party/reaf_sim/reaf/simulation/torch/_src/common/free_device.py:171]`.

### Site and Inside-Site Devices
* `SiteDevice` (`site_device.py`): Tracks 3D Cartesian positions and orientations of specific MuJoCo `site` elements.
* `InsideSiteDevice` (`inside_site_device.py`): Computes spatial containment metrics (whether points or bodies reside inside designated geometric sites).

*Sources: `third_party/reaf_sim/reaf/simulation/torch/_src/common/articulated_device.py`, `third_party/reaf_sim/reaf/simulation/torch/_src/common/free_device.py`, `third_party/reaf_sim/reaf/simulation/torch/_src/common/site_device.py`, `third_party/reaf_sim/reaf/simulation/torch/_src/common/inside_site_device.py`*

---

## 3. Tactile and Contact Sensor Devices

### ContactSensorDevice
`ContactSensorDevice` extracts contact-sensor telemetry from compiled MuJoCo models using pattern matching on geometry, body, or xbody objects `[third_party/reaf_sim/reaf/simulation/torch/_src/common/contact_sensor_device.py:76]`.
* **Fields**: Supports extraction of `"found"`, `"force"`, `"torque"`, `"dist"`, `"pos"`, `"normal"`, and `"tangent"` `[third_party/reaf_sim/reaf/simulation/torch/_src/common/contact_sensor_device.py:33]`.
* **Reduction Modes**: Configurable via `reduce` (`"none"`, `"mindist"`, `"maxforce"`, `"netforce"`) `[third_party/reaf_sim/reaf/simulation/torch/_src/common/contact_sensor_device.py:55]`.
* **History Buffering**: Supports a rolling `history_length` buffer advancing once per physics substep `[third_party/reaf_sim/reaf/simulation/torch/_src/common/contact_sensor_device.py:145]`.
* **Dark Mode**: Supports `dark=True` to hide telemetry from the Task Layer (simulation-only debugging) `[third_party/reaf_sim/reaf/simulation/torch/_src/common/contact_sensor_device.py:165]`.

### TactileDevice
`TactileDevice` (`tactile_device.py`) structures multi-element array tactile readings (such as Fingertip pressure grids) into batched PyTorch tensors for reward and observation pipelines.

*Sources: `third_party/reaf_sim/reaf/simulation/torch/_src/common/contact_sensor_device.py`, `third_party/reaf_sim/reaf/simulation/torch/_src/common/tactile_device.py`*

---

## 4. System and Clock Devices

`ClockDevice` (`clock_device.py`) injects temporal features (such as phase variables, sinusoidal clocks, or elapsed episode time steps) into the measurement dictionary, enabling time-dependent policy conditioning.

*Sources: `third_party/reaf_sim/reaf/simulation/torch/_src/common/clock_device.py`*

---

## 5. Delay Buffers and Stochastic Measurement Processors

Imperfect communication links, sensor latency, calibration offsets, and readout noise are modeled using circular delay buffers and stochastic processors.

### DelayBuffer
`DelayBuffer` maintains a batched rolling history of `(nworld, *shape)` tensors on the GPU, serving values from `T - lag` steps ago, where `lag` is sampled per environment from `[min_lag, max_lag]` `[third_party/reaf_sim/reaf/simulation/torch/_src/common/delay_buffer.py:20]`.
* **Lazy Allocation**: The internal buffer is allocated on the first `append()` or `fill()` call `[third_party/reaf_sim/reaf/simulation/torch/_src/common/delay_buffer.py:27]`.
* **Reset Handling**: Resamples per-environment lags and re-zeros or masks history slots during environment resets `[third_party/reaf_sim/reaf/simulation/torch/_src/common/delay_buffer.py:91]`.

### Stochastic Measurement Processors
`StochasticSubstepMeasurements` models imperfect sensing following the exact pipeline: **bias -> noise -> delay** `[third_party/reaf_sim/reaf/simulation/torch/_src/common/processors.py:22]`.
1. **Bias**: Sampled once per episode on reset using a calibration noise distribution (e.g. `add` or `scale` operations) `[third_party/reaf_sim/reaf/simulation/torch/_src/common/processors.py:129]`.
2. **Noise**: Sampled per substep and applied via tensor modifiers (`noise_lib.build_modifier`) `[third_party/reaf_sim/reaf/simulation/torch/_src/common/processors.py:110]`.
3. **Delay**: Pushed through a batched `DelayBuffer` instance governed by `simulation_timestep` `[third_party/reaf_sim/reaf/simulation/torch/_src/common/processors.py:104]`.

```mermaid
graph TD
    subgraph "Measurement_Pipeline"
        Raw["Raw Sensor Measurements\n(get_measurements)"]
        Bias["Episode Calibration Bias\n(Sampled on Reset)"]
        Noise["Per-Substep Noise\n(Gaussian/Uniform)"]
        Delay["DelayBuffer\n(Stochastic Lag per Environment)"]
        Output["Processed Measurement Tensor"]
    end

    Raw -->|"Apply Bias"| Bias
    Bias -->|"Add Noise"| Noise
    Noise -->|"Push to Buffer"| Delay
    Delay -->|"Read Delayed Frame"| Output
```
*Sources: `third_party/reaf_sim/reaf/simulation/torch/_src/common/processors.py`, `third_party/reaf_sim/reaf/simulation/torch/_src/common/delay_buffer.py`, `third_party/reaf_sim/reaf/simulation/torch/_src/common/noise.py`*

---

