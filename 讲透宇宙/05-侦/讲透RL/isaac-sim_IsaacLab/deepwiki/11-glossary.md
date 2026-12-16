<!-- source: DeepWiki mcp.deepwiki.com · repo isaac-sim/IsaacLab · page 11 Glossary · fetched 2026-11-13 -->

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