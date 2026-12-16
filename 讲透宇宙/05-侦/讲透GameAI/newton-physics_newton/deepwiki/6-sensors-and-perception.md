<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · page 6 Sensors and Perception · fetched 2026-11-12 -->

# Sensors and Perception

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+deformable-visual-cleanup-4f1c8e2b.skip
- changelog/3223.added.md
- changelog/4457.added.md
- docs/concepts/deformable_objects.rst
- newton/_src/geometry/deformable_visual.py
- newton/_src/geometry/deformable_visual_binding.py
- newton/_src/sensors/sensor_camera.py

</details>



Newton provides a GPU-accelerated sensor system for generating synthetic perception data and physical measurements from simulations. The system includes high-fidelity ray-traced visual sensors and physical sensors for robotics, such as IMUs and contact force sensors.

---

## System Architecture

The sensor system is divided into visual perception (ray-tracing) and physical measurements. Visual sensors leverage Warp-based ray tracing to render data across multiple worlds simultaneously, while physical sensors interface directly with the simulation state and solver outputs.

### Component Diagram

```mermaid
graph TB
    subgraph "User API"
        SCamera["SensorCamera<br/>newton.sensors.SensorCamera"]
        SC["SensorContact<br/>newton.sensors.SensorContact"]
        SIMU["SensorIMU<br/>newton.sensors.SensorIMU"]
        SFT["SensorFrameTransform<br/>newton.sensors.SensorFrameTransform"]
    end

    subgraph "Core Rendering"
        RC["RenderContext<br/>newton._src.sensors.sensor_camera_render.RenderContext"]
        Render["render_megakernel<br/>newton._src.sensors.sensor_camera_render.render"]
        Utils["Utils<br/>newton._src.sensors.sensor_camera_render.Utils"]
    end

    subgraph "Acceleration Structures"
        BVH["BVH Logic<br/>newton.geometry"]
        RayCast["raytrace_closest_hit<br/>newton._src.sensors.sensor_camera_render.raytrace"]
    end

    subgraph "Physical Measurement"
        Contacts["Contacts<br/>newton.sim.Contacts"]
        FK["eval_fk<br/>newton.sim.eval_fk"]
        SolverObservables["SolverObservables<br/>newton.solvers.observables.SolverObservables"]
    end

    subgraph "Newton Data"
        Model["Model<br/>newton.sim.Model"]
        State["State<br/>newton.sim.State"]
        DeformableVisuals["DeformableVisuals<br/>newton.geometry.deformable_visual.DeformableVisuals"]
    end

    Model --> SCamera
    Model --> SC
    Model --> SIMU
    Model --> SFT
    SCamera --> RC
    State --> SCamera
    State --> SC
    State --> SIMU
    State --> SFT
    State --> DeformableVisuals

    RC --> BVH
    RC --> Render
    RC --> Utils

    SC --> Contacts
    SC --> SolverObservables
    SIMU --> SolverObservables
    SFT --> FK

    Render --> RayCast
    RayCast -.queries.-> WarpBVH["wp.Bvh"]
    SCamera --> DeformableVisuals

```

**Sources:** [newton/_src/sensors/sensor_camera.py:70-126](), [newton/_src/sensors/sensor_camera.py:134-136](), [newton/_src/geometry/deformable_visual.py:161-177]()

---

## Visual Perception

The primary visual sensor is `SensorCamera`, which provides a high-performance, batched rendering pipeline. The previously available `SensorTiledCamera` is now deprecated.

### Camera Sensors and Warp Raytracing
`SensorCamera` uses Warp-based ray tracing to render various image channels: `color` (RGBA), `hdr_color` (vec3f), `depth` (float32), `forward_depth` (float32), `normal` (vec3f), `albedo` (uint32), and `shape_index` (uint32). It supports multi-world rendering by leveraging a grouped BVH structure where each simulation world is treated as a separate group. `SensorCamera` renders one view per world-space camera transform passed to its `update()` method [newton/_src/sensors/sensor_camera.py:77-79](). The caller is responsible for providing camera-space rays and per-view transforms, which can be computed from USD camera data using helper methods like `compute_camera_rays_pinhole_usd()` and `compute_camera_transforms_usd()`.

`SensorCamera` also supports rendering deformable visual meshes, which are skinned from the state each frame. These meshes can render with their UV textures if `RenderConfig.enable_textures` is set [newton/_src/sensors/sensor_camera.py:88-91](). The scene can be lit by a default light created via `create_default_light()` and hemispheric ambient light set via `set_ambient_light()` [newton/_src/sensors/sensor_camera.py:95-96]().

For details, see [Camera Sensors and Warp Raytracing](#6.1).

**Key Features:**
*   **Multi-World Batching:** Renders all worlds and cameras in a single "megakernel" launch.
*   **Output Channels:** Supports semantic segmentation via `shape_index` and physical measurements like `depth` and `normal`.
*   **Acceleration:** Uses `wp.Bvh` for shapes and particles, requiring explicit `refit` calls during the simulation loop.
*   **USD Integration:** Provides utilities to compute camera rays and transforms directly from USD stage cameras.
*   **Deformable Visuals:** Renders deformable visual meshes, which are fixed visual geometry attached to simulation elements [newton/_src/geometry/deformable_visual.py:21-22]().

**Sources:** [newton/_src/sensors/sensor_camera.py:70-126](), [newton/_src/sensors/sensor_camera.py:88-91](), [newton/_src/sensors/sensor_camera.py:95-96](), [changelog/4457.added.md:1](), [newton/_src/geometry/deformable_visual.py:21-22]()

---

## Physical Sensors

Newton provides several sensors to measure the physical state of the simulation, essential for robotics control loops and reinforcement learning.

### IMU, Contact, and Frame Transform Sensors
These sensors extract information from the `State` and `SolverObservables` objects produced by the physics solvers.

*   **SensorContact:** Measures total or per-counterpart contact forces. It aggregates spatial forces into a `force_matrix` for fine-grained interaction detection and can compute force-weighted contact positions. It relies on `SolverObservables` for contact force data.
*   **SensorIMU:** Simulates accelerometer and gyroscope data by accessing `State.body_qdd` for rigid-body accelerations at specific `Site` locations.
*   **SensorFrameTransform:** Computes relative transforms between shapes or sites with respect to reference frames.

For details, see [IMU, Contact, and Frame Transform Sensors](#6.2).

**Sources:** [newton/_src/sensors/sensor_camera.py:70-126]()

---

## Data Flow Pipeline

Newton sensors follow a consistent initialization and update pattern to bridge simulation state with perception data.

```mermaid
sequenceDiagram
    participant Sim as Physics Solver
    participant State as State / SolverObservables
    participant Sensor as Sensor Object
    participant User as User Code

    Note over Sim, State: Physics Step
    Sim->>State: solver.step(state_0, state_1, ..., observables)
    
    Note over State, Sensor: Perception Update
    User->>Sensor: sensor.update(state, observables)
    
    alt Visual Sensor (SensorCamera)
        Sensor->>Sensor: sync_transforms(state)
        Sensor->>Sensor: launch render_megakernel
    else Physical Sensor (e.g., SensorContact)
        Sensor->>Sensor: accumulate_contact_forces_kernel(observables.contact_f, ...)
    end
    
    Sensor-->>User: wp.array (Images, Forces, IMU data)
```

**Sources:** [newton/_src/sensors/sensor_camera.py:70-126]()

---

## Child Pages

*   [Camera Sensors and Warp Raytracing](#6.1) — Document `SensorCamera` and the deprecated `SensorTiledCamera`, the Warp raytrace render contexts, output types (color, depth, normal, HDR), textures, and BVH acceleration
*   [IMU, Contact, and Frame Transform Sensors](#6.2) — Document `SensorIMU`, `SensorContact`, `SensorFrameTransform`, and `SensorRaycast` with configuration and usage patterns

---

