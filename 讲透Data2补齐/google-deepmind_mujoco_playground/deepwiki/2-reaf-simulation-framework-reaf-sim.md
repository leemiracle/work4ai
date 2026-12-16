<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/mujoco_playground · page 2 REAF Simulation Framework (reaf-sim) · fetched 2026-11-22 -->

# REAF Simulation Framework (reaf-sim)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_playground/docs/robots.rst](mujoco_playground/docs/robots.rst)
- [third_party/reaf_sim/README.md](third_party/reaf_sim/README.md)
- [third_party/reaf_sim/docs/changelog.rst](third_party/reaf_sim/docs/changelog.rst)
- [third_party/reaf_sim/docs/index.rst](third_party/reaf_sim/docs/index.rst)
- [third_party/reaf_sim/pyproject.toml](third_party/reaf_sim/pyproject.toml)
- [third_party/reaf_sim/uv.lock](third_party/reaf_sim/uv.lock)

</details>



The Robotics Environment Authoring Framework simulation modules (`reaf-sim`), vendored under `third_party/reaf_sim`, provide the PyTorch and MuJoCo-Warp-based simulation environment framework used across MuJoCo Playground [third_party/reaf_sim/README.md:1-8](). 

`reaf-sim` is designed explicitly for sim-to-real robotics workflows by decoupling hardware and sensor I/O from task logic [third_party/reaf_sim/README.md:10](). The hardware abstraction layer (`DeviceLayer`) wraps simulation in an interface consistent with physical hardware, while the task layer (`TaskLayer`) handles Markov Decision Process (MDP) processing of actions, observations, terminations, and rewards without privileged access to the internal simulation state [third_party/reaf_sim/README.md:10](). Parallelized execution is driven across multiple worlds (`nworld`) on specified hardware devices (`xpu_device`) using MuJoCo Warp and PyTorch bindings [third_party/reaf_sim/README.md:8]().

```mermaid
graph TB
    subgraph "REAF Simulation Architecture"
        ENV["Environment Config<br/>third_party/reaf_sim/reaf/simulation/torch/flat_scene/environment.py"]
        SIM["Simulator Core<br/>third_party/reaf_sim/reaf/simulation/torch/simulator.py"]
        DL["DeviceLayer<br/>third_party/reaf_sim/reaf/simulation/torch/device_layer.py"]
        TL["TaskLayer<br/>third_party/reaf_sim/reaf/simulation/torch/task_layer.py"]
    end
    ENV -->|"builds"| SIM
    SIM -->|"coordinates"| DL
    DL -->|"supplies measurements"| TL
```

**Sources:** [third_party/reaf_sim/README.md:1-11](), [third_party/reaf_sim/docs/index.rst:1-11]()

---

## Environment and Task Layer Core

The environment and task layer manages the core execution loop, producing standard `dm_env` TimeSteps by combining environment resets (`EnvironmentReset`, `AutoResetMode`), task definitions (`TaskLayer`), feature producers (`FeatureProducer`), observation space adapters (`ObservationSpaceAdapter`), and metric providers (`MetricProvider`) [third_party/reaf_sim/docs/changelog.rst:16-19](). 

The execution pipeline handles stepping physics substeps, updating device measurements, evaluating reward and termination functions, and managing partial or full resets across batched environments.

For complete details on the step/reset execution pipeline and core classes, see [Environment and Task Layer Core](#2.1).

**Sources:** [third_party/reaf_sim/docs/changelog.rst:16-35]()

---

## Device Layer

The device layer provides a hardware-abstraction framework that standardizes how sensors and actuators interact with the simulation [third_party/reaf_sim/README.md:10](). It coordinates collections of sensors and actuators through the `Device` base class and `DeviceLayer` coordinator, processing substep measurements and managing sensor history buffers [third_party/reaf_sim/docs/changelog.rst:44-62]().

```mermaid
graph LR
    subgraph "Device Layer Coordination"
        DL_COORD["DeviceLayer<br/>third_party/reaf_sim/reaf/simulation/torch/device_layer.py"]
        DEV["Device Base Class<br/>third_party/reaf_sim/reaf/simulation/torch/device.py"]
        PROC["SubstepMeasurementsProcessor<br/>third_party/reaf_sim/reaf/simulation/torch/substep_measurements.py"]
    end
    DL_COORD -->|"manages"| DEV
    DEV -->|"feeds"| PROC
```

For details on specific sensor and actuator implementations, see [Device Layer](#2.2).

**Sources:** [third_party/reaf_sim/docs/changelog.rst:44-62](), [third_party/reaf_sim/README.md:10]()

### Actuators and Torch/MuJoCo Bindings

Actuator devices (`ActuatorDevice`) automatically infer transmission types from compiled `MjModel` specifications and support MIMO actuators and `<dcmotor>` models [third_party/reaf_sim/docs/changelog.rst:75-84](). The underlying `TorchWrapper` and `TorchTensor` components provide zero-copy bindings over `MjModel`, `MjData`, and Warp arrays, incorporating `SetConstLevel` tracking and default environment mask restoration (`env_mask`) [third_party/reaf_sim/docs/changelog.rst:83-84]().

For details, see [Actuators and Torch/MuJoCo Bindings](#2.2.1).

**Sources:** [third_party/reaf_sim/docs/changelog.rst:75-84]()

### Sensor and Body Devices

The sensor catalog includes camera devices (`mujoco_camera_device`, `batched_camera_device`, and NVIDIA OptiX backend support for GPU ray-traced rendering), tactile sensors (`mjSENS_TACTILE`), contact sensors, site/inside-site sensors, free-body sensors, articulated sensors, and clock devices [third_party/reaf_sim/docs/changelog.rst:7-9, 80-86]() with integrated delay buffers and stochastic measurement processors [third_party/reaf_sim/docs/changelog.rst:89-91]().

For details, see [Sensor and Body Devices](#2.2.2).

**Sources:** [third_party/reaf_sim/docs/changelog.rst:7-9, 80-91]()

---

## Observations, Noise, Rewards and Metrics

Observations are processed via the `FunctionalObservationAdapter` pipeline, which chains transformation steps: functional generation → episodic bias → noise addition → scaling → offset → clipping → history buffering [third_party/reaf_sim/docs/changelog.rst:20-22](). Configurations are organized via `ObsGroup` and `Obs` dataclasses backed by a noise distribution library [third_party/reaf_sim/docs/changelog.rst:20-22](). Similarly, functional rewards, metrics, and action history buffers shape the MDP signals [third_party/reaf_sim/docs/changelog.rst:66-68]().

For details, see [Observations, Noise, Rewards and Metrics](#2.3).

**Sources:** [third_party/reaf_sim/docs/changelog.rst:16-68](), [third_party/reaf_sim/README.md:10]()

---

## Scene Building, Simulator and Randomization

Scenes and environments are configured using the `flat_scene` API (`Environment`, `Sim`, `DeviceLayer`, `Component`, `build_env`) [third_party/reaf_sim/README.md:29-50](). The `Simulator` core executes physics steps using MuJoCo Warp, supported by functional devices, resetters, model randomization utilities, and math helpers [third_party/reaf_sim/README.md:8-31]().

For details, see [Scene Building, Simulator and Randomization](#2.4).

**Sources:** [third_party/reaf_sim/README.md:8-50]()

---

## MuJoCo Studio Viewer Integration

Interactive visualization and debugging are supported via MuJoCo Studio integration modules, including `ReafViewerPlugin`, `sim_plugin/messages`, the Image2D observation inspector, reward distribution plots, instruction prompt overlays, and the playground policy viewer plugin for interactive rollouts [third_party/reaf_sim/docs/changelog.rst:80-81]().

For details, see [MuJoCo Studio Viewer Integration](#2.5).

**Sources:** [third_party/reaf_sim/docs/changelog.rst:80-81]()

---

