<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · page 8 Example Applications · fetched 2026-11-12 -->

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- changelog/+mujoco-sleeping-gallery-a1b2c3d4.skip
- docs/images/examples/example_mujoco_sleeping.jpg

</details>



This page provides a high-level overview of Newton's collection of example applications, which serve as integration tests, demonstrations of solver capabilities, and learning resources for robot simulation, cloth, soft bodies, granular materials, and multi-physics coupling.

For detailed descriptions of specific examples, refer to the category-specific child pages:
- [Basic Physics Examples](#8.1) — Primitive shapes, joints, pendulums, heightfields, conveyors, URDF loading, plotting, and viewer basics
- [Robot Manipulation Examples](#8.2) — Franka Panda, Allegro hand, UR10, IK-based control, grasping, and hydroelastic contacts
- [Robot Locomotion Examples](#8.3) — ANYmal C/D, G1, H1, and policy-based control with terrain interaction
- [Cloth and Soft Body Examples](#8.4) — Sagging, bending, twist, rollers, Style3D, Franka/H1 interaction, and volumetric soft bodies
- [MPM Granular Material Examples](#8.5) — Sand, snow, mud, grain rendering, and two-way coupling with robots
- [Sensor and Perception Examples](#8.6) — Multi-world camera rendering, contact sensors, and IMU sensors
- [Cable Simulation Examples](#8.7) — Cable and rod simulation, bundles with Dahl friction hysteresis, piles, twists, and Y-junctions using the VBD solver
- [Differentiable Simulation Examples](#8.8) — Gradient-based optimization of initial conditions, spring constants, and control policies using `wp.Tape()`
- [Kamino Solver Examples](#8.9) — Four-bar linkages, heterogeneous assemblies, domain randomization, and RL locomotion with kinematic loops (Beta status)
- [Multiphysics and Coupled Solver Examples](#8.10) — Coupled combinations of MuJoCo, VBD, XPBD, MPM, Kamino, and cable models via coupled/ADMM/proxy solvers
- [Steel Solver Examples](#8.11) — Determinism arms, sleeping demos, and execution configuration options for the Steel solver

## Example Execution System

Newton provides a unified command-line interface for discovering and running examples via the `newton.examples` entry point [README.md:29](). The execution flow resolves short names to target scripts using the internal browser utility.

### Example Discovery and Execution Flow

The mapping between user input strings and module execution is managed by `_ExampleBrowser` and executed via `runpy`.

```mermaid
graph TB
    CLI["UserCommand<br/>python -m newton.examples &lt;name&gt;"] --> Main["newton.examples.main()"]
    Main --> Browser["_ExampleBrowser"]
    Browser -->|"Scans"| ScanDir["newton/examples/"]
    Main -->|"Resolves"| RunModule["runpy.run_module()"]
    RunModule --> TargetScript["example_basic_urdf.py"]
    TargetScript --> ExampleClass["Example.__init__()"]
    ExampleClass --> StepLoop["run() loop"]
    StepLoop --> Step["Example.step()"]
    StepLoop --> Render["Example.render()"]

    style CLI fill:none,stroke:#000,stroke-width:2px
    style Browser fill:none,stroke:#000,stroke-width:2px
    style TargetScript fill:none,stroke:#000,stroke-width:2px
```
Sources: [newton/examples/__init__.py:25-35](), [README.md:27-30]()

### Running Examples

Examples can be executed using the installed package or source environment:

```bash
# Run via python module entry point
python -m newton.examples basic_shapes

# Run with a specific solver backend override
python -m newton.examples basic_shapes --solver vbd

# Describe example specification before running
python -m newton.examples --describe robot_omniwheel
```
Sources: [README.md:34-40]()

## Example Infrastructure

Examples follow a standardized class-based layout. The script initializes a physics model using `ModelBuilder`, finalizes it into a `Model`, and runs stepping loops inside an interactive or headless session.

### Example Class Composition

```mermaid
graph LR
    Init["Example.__init__()"] --> Builder["newton.ModelBuilder()"]
    Builder -->|"add_body() / add_shape()"| BuildPass["Model Construction"]
    BuildPass --> Finalize["builder.finalize()"]
    Finalize --> Model["newton.Model"]
    Model --> Solver["newton.solvers.SolverXPBD()"]
    
    subgraph "Simulation Execution"
        Loop["run() loop"] --> Step["Example.step()"]
        Step --> SolverStep["solver.step()"]
        SolverStep --> State["newton.State"]
    end
    
    Model --> Loop

    style Builder fill:none,stroke:#000,stroke-width:2px
    style Solver fill:none,stroke:#000,stroke-width:2px
    style Model fill:none,stroke:#000,stroke-width:2px
```
Sources: [newton/examples/robot/example_robot_cartpole.py:40](), [newton/examples/__init__.py:19]()

### CUDA Graph Optimization

To eliminate Python dispatch overhead and kernel launch bottlenecks, performance-sensitive examples record execution graphs during an initialization phase using `wp.ScopedCapture()` and replay them during the simulation step via `wp.capture_launch()`.

Sources: [newton/examples/__init__.py:19]()

## Asset Management

Examples automatically locate or fetch required external USD, URDF, or MJCF assets using built-in path resolution and download helpers.

| Utility Function | Purpose | Location |
|------------------|---------|----------|
| `get_asset()` | Locates bundled assets inside `newton/examples/assets/` | [newton/examples/__init__.py:33-34]() |
| `download_external_git_folder()` | Fetches remote models from git repositories | [newton/examples/__init__.py:54-65]() |

Sources: [newton/examples/__init__.py:29-35](), [newton/examples/__init__.py:54-65]()

## Testing and Validation

Newton runs its example suite as automated integration tests. The test infrastructure located in `newton/tests/test_examples.py` executes each example headlessly to verify state convergence.

1. **Device Matrix**: Tests execute across CPU and CUDA backends [newton/tests/test_examples.py:45]().
2. **Headless Execution**: Invokes examples with `--viewer null` to bypass GUI rendering requirements [newton/tests/test_examples.py:49]().
3. **State Assertion**: Validates expected states using `test_body_state()` and `test_particle_state()` helpers [newton/examples/__init__.py:68-193]().

Sources: [newton/tests/test_examples.py:132-175](), [newton/examples/__init__.py:68-193]()

---

