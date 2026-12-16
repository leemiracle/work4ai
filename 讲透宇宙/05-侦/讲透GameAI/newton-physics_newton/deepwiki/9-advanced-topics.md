<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · page 9 Advanced Topics · fetched 2026-11-12 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- PUBLICATIONS.md
- changelog/+vbd-tuning-guide-28b167cd.added.md
- docs/_static/custom.css
- docs/concepts/simulation_tuning.rst
- docs/concepts/simulation_tuning_vbd.rst
- docs/images/vbd_tuning_bag_stretch_sweep.gif
- docs/images/vbd_tuning_contact_distances.svg
- docs/images/vbd_tuning_dat_planar_truncation.svg
- docs/images/vbd_tuning_one_ring.svg
- docs/images/vbd_tuning_stack_contact_stiffness.gif
- docs/index.rst

</details>



This page covers advanced Newton Physics features and optimization techniques for experienced users that extend beyond basic simulation setup. These topics include efficient model updates, graph acceleration, high-fidelity contact models, differentiable simulation, tuning workflows, and determinism guarantees.

## Domain Randomization with notify_model_changed

Newton supports efficient domain randomization for Reinforcement Learning (RL) and robust control through a targeted notification system. When model parameters such as mass, friction, or joint gains are modified, the `notify_model_changed` method alerts solvers to recompute internal caches and auxiliary data without requiring a full model reconstruction. This is coordinated via `ModelFlags` to specify precisely which properties have changed.

For details, see [Domain Randomization with notify_model_changed](#9.1).

Sources: [newton/_src/sim/__init__.py:15-15](), [newton/_src/sim/model.py:36-40]()

## CUDA Graph Optimization

To eliminate Python overhead and kernel launch latency in repeated simulations, Newton supports CUDA graph capture. This allows an entire simulation substep or a sequence of steps to be recorded using `wp.ScopedCapture` and replayed as a single GPU operation via `wp.capture_launch`, significantly increasing throughput for massive parallel environments. Solvers such as `SolverMuJoCo` and `SolverXPBD` implement capture-safety rules to support this acceleration.

For details, see [CUDA Graph Optimization](#9.2).

### CUDA Graph Capture Workflow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        START["StartScopedCapture"]
        LOOP["SubstepLoop"]
        END["EndScopedCapture"]
    end

    subgraph "CodeEntitySpace"
        WP_CAPTURE["wp.ScopedCapture()"]
        SOLVER_STEP["SolverBase.step()"]
        GRAPH_OBJ["capture.graph"]
        LAUNCH["wp.capture_launch(graph)"]
    end

    START --> WP_CAPTURE
    LOOP --> SOLVER_STEP
    END --> GRAPH_OBJ
    GRAPH_OBJ --> LAUNCH
```

Sources: [newton/_src/solvers/mujoco/solver_mujoco.py:156-163]()

## Performance Optimization and Profiling

Experienced users can tune solver iterations, line-search parameters, and GPU utilization to find the optimal balance between physical accuracy and wall-clock time. Solvers provide options such as convergence tolerances and iteration counts. Newton also supports batched operations for multi-world simulation to maximize GPU occupancy.

For details, see [Performance Optimization and Profiling](#9.3).

| Optimization Target | Code Entity | Purpose |
|---------------------|-------------|---------|
| Solver Convergence | `tolerance`, `iterations` | Balance accuracy vs. speed [docs/solvers/mujoco.rst:107-109]() |
| Line Search | `ls_iterations`, `ls_tolerance` | Improve stability in complex contacts [docs/solvers/mujoco.rst:107-109]() |
| Collision Batching | `ModelBuilder.replicate()` | Parallel environment simulation [newton/_src/sim/builder.py:25-25]() |
| Contact Capacity | `shape_pairs_max` | Cap candidate-pair buffers in `CollisionPipeline` [newton/_src/sim/collide.py:100-100]() |

Sources: [docs/solvers/mujoco.rst:107-109](), [newton/_src/sim/builder.py:25-25](), [newton/_src/sim/collide.py:100-100]()

## Hydroelastic Contact Model

Newton integrates hydroelastic contact models for high-fidelity interaction, particularly useful for soft-object manipulation and compliant grasping. This model computes contact forces by intersecting Signed Distance Field (SDF) volumes rather than relying on point-based approximations, providing continuous force and moment distributions across contact patches.

For details, see [Hydroelastic Contact Model](#9.4).

Sources: [newton/__init__.py:51-51]()

## Collision Filtering and Groups

In complex scenes or multi-world simulations, fine-grained control over which objects interact is critical. Newton's `CollisionPipeline` uses bitmasks, group IDs, and filtering pairs to enable or disable collisions between specific sets of shapes using `ShapeFlags` and `add_shape_collision_filter_pair`.

For details, see [Collision Filtering and Groups](#9.5).

### Collision Pipeline Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        S1["ShapeA"]
        S2["ShapeB"]
        RULE["FilterRule"]
    end

    subgraph "CodeEntitySpace"
        FLAGS["ShapeFlags.COLLIDE_SHAPES"]
        FILTER["Model.shape_collision_filter_pairs"]
        MASK["geom_conaffinity / geom_contype"]
        PIPE["CollisionPipeline.collide()"]
    end

    S1 --> FLAGS
    S2 --> FLAGS
    RULE --> FILTER
    FLAGS --> PIPE
    FILTER --> PIPE
    MASK --> PIPE
```

Sources: [newton/__init__.py:57-57](), [newton/__init__.py:80-80](), [newton/_src/sim/model.py:36-40](), [newton/_src/sim/builder.py:189-192]()

## Differentiable Simulation and Gradient Computation

Newton exposes the underlying differentiability of the Warp execution framework, allowing for gradient-based optimization of initial conditions, control policies, and physical parameters. By using `wp.Tape()`, users can backpropagate through entire simulation trajectories across rigid body, cloth, and MPM physics modules.

For details, see [Differentiable Simulation and Gradient Computation](#9.6).

Sources: [newton/_src/sim/__init__.py:4-4]()

## Simulation Tuning Guide

Newton provides a symptom-driven diagnostic workflow for tuning physics simulations. This includes adjusting contact parameters, tolerances, and per-solver configuration knobs for backends like MuJoCo, VBD, and Steel to address issues such as persistent penetration, jitter, or explosive motion.

For details, see [Simulation Tuning Guide](#9.7).

Sources: [docs/solvers/mujoco.rst:107-109]()

## Determinism

To ensure reproducible research and reliable debugging, Newton provides determinism guarantees via `wp.DeterministicMode.RUN_TO_RUN`. This controls atomic operations and parallel reduction behaviors within Warp kernels, accompanied by cross-solver determinism test suites.

For details, see [Determinism](#9.8).

Sources: [docs/concepts/determinism.rst:1-10]()

---

