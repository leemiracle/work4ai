<!-- source: DeepWiki mcp.deepwiki.com · repo dimforge/rapier · page 7 Testbed and Development Tools · fetched 2026-11-12 -->

# Testbed and Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples2d/all_examples2.rs
- examples2d/joint_motor_position2.rs
- examples3d/all_examples3.rs
- examples3d/joint_motor_position3.rs
- src/lib.rs
- src_testbed/lib.rs

</details>



The Rapier testbed is an interactive visualization and development environment designed to build, test, and demo physics simulations powered by Rapier. It integrates real-time rendering and user interface controls to facilitate experimentation with physics setups, parameter tweaking, and debugging. The testbed leverages the `kiss3d` crate for OpenGL-based rendering and integrates the `egui` immediate mode GUI for runtime UI controls.

The testbed source code resides in the `src_testbed/` directory and is compiled into two primary crates—`rapier_testbed2d` and `rapier_testbed3d`—which share most code via path dependencies to support 2D and 3D simulations respectively.

For details about the internal physics simulation core wrapped by the testbed, refer to the [Core Physics Components](#2) and [Physics Pipeline Orchestration](#2.4) sections.

Sources: [src_testbed/lib.rs:1-52](), [crates/rapier_testbed2d/Cargo.toml:1-67](), [crates/rapier_testbed3d/Cargo.toml:1-67]()

---

## Architecture Overview

The testbed is architected as a modular system comprising multiple components responsible for managing simulation state, visualization, user input, and example execution. It separates concerns to maintain flexibility and extensibility.

### Component Relationships Diagram

```mermaid
graph TB
    subgraph "Application Layer"
        APP["TestbedApp / Testbed"]
        EXAMPLES["Vec<ExampleEntry>"]
    end

    subgraph "Simulation Management"
        HARNESS["Harness"]
        PHYSICS["PhysicsState"]
        RUNSTATE["RunState"]
        CALLBACKS["Callbacks: Vec<Box<dyn FnMut(...)>>"]
        HPLUGINS["Vec<Box<dyn HarnessPlugin>>"]
    end

    subgraph "Visualization"
        GRAPHICS["GraphicsManager"]
        TEMPLATES["templates: HashMap<ShapeTemplateType, ShapeTemplate>"]
        INDIVIDUAL["individual_nodes: Vec<IndividualNode>"]
        KISS3D["kiss3d Window / SceneNode"]
    end

    subgraph "UI and Control"
        STATE["TestbedState"]
        UI["update_ui() via egui"]
    end

    subgraph "Extension Points"
        TPLUGIN["TestbedPlugin trait"]
        HPLUGIN["HarnessPlugin trait"]
    end

    APP -->|owns| HARNESS
    APP -->|owns| GRAPHICS
    APP -->|owns| STATE
    APP -->|registers| EXAMPLES

    HARNESS -->|owns| PHYSICS
    HARNESS -->|owns| RUNSTATE
    HARNESS -->|owns| CALLBACKS
    HARNESS -->|owns| HPLUGINS

    GRAPHICS -->|instanced primitives| TEMPLATES
    GRAPHICS -->|complex shapes| INDIVIDUAL
    GRAPHICS -->|renders via| KISS3D

    UI -->|reads/writes| STATE
    UI -->|reads| HARNESS

    HARNESS -->|accepts| HPLUGIN
    APP -->|accepts| TPLUGIN
```

This design provides a clear division of labor among:

| Component            | Responsibility                                  | Key Code Entity / File                    |
|----------------------|------------------------------------------------|------------------------------------------|
| `TestbedApp` / `Testbed` | Manages application lifecycle and example orchestration | [src_testbed/testbed.rs:154-180]()        |
| `Harness`            | Core simulation stepping, physics state management, callback handling | [src_testbed/harness/mod.rs:100-303]()     |
| `GraphicsManager`    | Visualizes physics objects, manages rendering and debug overlays | [src_testbed/graphics.rs:17-90]()          |
| `TestbedState`       | Stores UI state, example selection, simulation flags | [src_testbed/testbed.rs:101-152]()        |
| `PhysicsState`       | Contains all physics engine data structures (bodies, colliders, joints) | [src_testbed/physics/mod.rs:90-104]()      |
| `update_ui()`        | Egui-based function for UI controls and statistics | [src_testbed/ui.rs:107-208]()              |
| `TestbedPlugin` trait | Extension trait for adding custom UI or rendering behaviors | [src_testbed/plugin.rs:6-26]()             |
| `HarnessPlugin` trait | Extension trait for simulation control and callback hooks | [src_testbed/harness/plugin.rs:5-14]()    |

Sources: [src_testbed/lib.rs:1-52](), [src_testbed/harness/mod.rs:100-112](), [src_testbed/physics/mod.rs:90-103](), [src_testbed/plugin.rs:6-26](), [src_testbed/graphics.rs:17-90](), [src_testbed/ui.rs:107-208]()

---

## TestbedApp and User Interface

The `TestbedApp` (referred to often as `Testbed`) serves as the main entry point and central orchestrator of the testbed application. It owns core subsystems such as the `Harness` for physics simulation, the `GraphicsManager` for visuals, and `TestbedState` for UI and control data.

The UI is implemented using the `egui` library, allowing dynamic control of simulation parameters, rendering settings, and example selection menus. Common UI components include tabs for settings, performance stats, and toggles for debug rendering features.

Users interact with the testbed via the GUI to start/stop simulations, load examples, adjust parameters like gravity or solver accuracy, and inspect physics entities at runtime.

For detailed architecture and implementation of `TestbedApp` and its user interface, see [TestbedApp and User Interface](#7.1).

Sources: [src_testbed/lib.rs:7-12](), [src_testbed/testbed.rs:154-180](), [src_testbed/ui.rs:107-208]()

---

## Harness and Physics State Management

The `Harness` is the core module managing the physics simulation lifecycle within the testbed. It owns the `PhysicsState` structure, which holds Rapier’s collections of rigid bodies, colliders, joints, and other physics data. The harness controls simulation stepping, supports snapshot serialization/restoration for state save/load, and manages simulation callbacks.

It integrates with plugins conforming to the `HarnessPlugin` trait for injecting custom logic such as character controllers or external force applications during the simulation.

The harness thus abstracts stepping through Rapier’s simulation pipeline in a managed and extensible manner.

For detailed workings of the harness, the physics state, stepping logic, and callbacks, see [Harness and Physics State Management](#7.2).

Sources: [src_testbed/harness/mod.rs:100-108](), [src_testbed/physics/mod.rs:12-103]()

---

## Graphics System and Debug Rendering

Visual representation of the physics world is performed by the `GraphicsManager`, which maintains mapping from physics entities to `kiss3d` scene nodes. It supports:

- Instanced rendering for primitive shapes to optimize performance when many similar objects exist.
- Individual nodes for complex or custom meshes.
- Integration with a `DebugRenderPipeline` that draws overlays such as contact points, joint connections, collision shapes in wireframe, and bounding volumes (AABBs).

The graphics system is designed to update dynamically as objects are added, removed, or changed in the physics world.

For detailed coverage of the graphics system, debug rendering modes, and backend implementations including `Kiss3dLinesRenderBackend`, refer to [Graphics System and Debug Rendering](#7.3).

Sources: [src_testbed/graphics.rs:17-90](), [src_testbed/debug_render.rs:1-100]()

---

## Example Scenes and Demonstrations

The testbed ships with a rich set of example scenes illustrating various physics features. The example collections are organized by domain categories such as collisions, joints, dynamics, soft bodies, controls, robotics, and stress tests.

There are two main example registries:

- `examples2d` for 2D testbed examples using `rapier_testbed2d`
- `examples3d` for 3D testbed examples using `rapier_testbed3d`

Each example is registered as an `ExampleEntry` with a name, group category, and an associated async `run` function that populates the physics world and manages the simulation loop within the testbed viewer.

The testbed UI exposes these examples in a picker for quick launch and switching. Developers can add new examples following the `run(viewer)` pattern.

For detailed structure of examples organization, categories, and how to add your own, see [Example Scenes and Demonstrations](#7.4).

**Example categories from 3D examples (partial list):**

- Collisions (e.g., fountain, primitives, keva tower)
- Dynamics (e.g., damping, gyroscopic, CCD)
- Joints (e.g., impulse joints, multibody joints, rope joints)
- Soft bodies (e.g., cloth, jelly, tearing)
- Controls (e.g., character controller, vehicle controller)
- Robotics (e.g., URDF loader)
- Stress tests

Sources: [examples3d/all_examples3.rs:3-191](), [examples2d/all_examples2.rs:3-181]()

---

## Profiling, Counters, and Benchmarks

To aid in performance analysis and regression testing, the testbed includes a profiling subsystem exposing counters and timers. This subsystem tracks statistics across simulation stages like collision detection, solver execution, continuous collision detection (CCD), and overall frame timing.

The profiling data integrates with the `profiler_ui` crate, visible via the testbed’s performance tabs. Benchmarks are also automated in continuous integration workflows to monitor performance over time and detect regressions.

For full coverage of profiling tools, counters, timer APIs, and testing workflows, see [Profiling, Counters and Benchmarks](#7.5).

---

## Summary

The Rapier testbed is a complex yet modular and extensible tool designed to facilitate physics simulation development with Rapier. By integrating physics management, rendering, UI, and examples under one roof, it accelerates experimentation and debugging of physics scenarios in both 2D and 3D.

This parent section provides a high-level overview of key systems:

- Application lifecycle and user interface via `TestbedApp`
- Physics stepping and state management via `Harness`
- Graphics and debug overlays via `GraphicsManager`
- Rich example scenes organized in example registries
- Profiling counters and benchmark integrations

Each area has dedicated child pages that explain implementation details and usage patterns for developers.

---

# Code Entity Associations

### From natural language concept to code entities in the testbed

```mermaid
graph TB
    UI["User Interface (egui UI)"] -->|controls| TESTBEDAPP[TestbedApp / Testbed]
    TESTBEDAPP -->|owns| HARNESS[Harness]
    TESTBEDAPP -->|owns| GRAPHICSMGR[GraphicsManager]
    TESTBEDAPP -->|owns| STATE[TestbedState]

    HARNESS -->|owns| PHYSICS[PhysicsState (Bodies, Colliders, Joints)]
    HARNESS -->|uses| CALLBACKS[Vec<Box<dyn FnMut(...)>>]
    HARNESS -->|accepts| HPLUGIN[HarnessPlugin trait implementors]

    GRAPHICSMGR -->|maintains| INSTANCED[Instanced primitives (ShapeTemplate)]
    GRAPHICSMGR -->|manages| INDIVIDUAL[Individual kiss3d Nodes]
    GRAPHICSMGR -->|renders using| KISS3D["kiss3d window & scene"]

    UI -->|updates UI with| STATE
    UI -->|reads from| HARNESS

    TESTBEDAPP -->|supports| EXAMPLES["Examples registry (ExampleEntry, run fn)"]

    EXAMPLES -->|passes viewer| RUN_FN["async run(&mut TestbedViewer) -> Result<()>"]
```

Sources: [src_testbed/lib.rs:1-52](), [src_testbed/testbed.rs:101-180](), [src_testbed/harness/mod.rs:100-303](), [src_testbed/graphics.rs:17-90](), [examples3d/all_examples3.rs:3-191]()

---

### Example registration and run model

In code, examples are registered as tuples of `(ExampleEntry, ExampleFn)` where `ExampleFn` is an async function pointer:

```rust
type ExampleFn =
    for<'a> fn(&'a mut TestbedViewer) -> Pin<Box<dyn Future<Output = anyhow::Result<()>> + 'a>>;
```

Examples are categorized and registered with macros as seen in `examples3d/all_examples3.rs` and `examples2d/all_examples2.rs` via `examples![]` macro.

An example's `run` function receives a mutable reference to a `TestbedViewer` which provides API to setup physics state, cameras, and simulation controls, then drives the simulation render loop.

Sources: [examples3d/all_examples3.rs:103-191](), [examples2d/all_examples2.rs:80-181]()

---

# See Also

- [TestbedApp and User Interface](#7.1)  
- [Harness and Physics State Management](#7.2)  
- [Graphics System and Debug Rendering](#7.3)  
- [Example Scenes and Demonstrations](#7.4)  
- [Profiling, Counters and Benchmarks](#7.5)

---

