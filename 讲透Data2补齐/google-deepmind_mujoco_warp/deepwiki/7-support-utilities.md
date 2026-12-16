<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/mujoco_warp · page 7 Support Utilities · fetched 2026-11-22 -->

# Support Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_warp/_src/block_cholesky.py](mujoco_warp/_src/block_cholesky.py)
- [mujoco_warp/_src/support.py](mujoco_warp/_src/support.py)
- [mujoco_warp/_src/support_test.py](mujoco_warp/_src/support_test.py)

</details>



This page provides an overview of the helper functions and mathematical utilities that support the main physics pipeline in MuJoCo Warp. These utilities provide the computational foundation for matrix operations, spatial mathematics, state management, and derivative computations.

For details on the core simulation steps that use these utilities, see [Forward Dynamics and Integration](#3.1).

## System Overview

The utility systems are organized into categories that provide specialized logic for the GPU-accelerated pipeline, bridging natural language system concepts to their concrete code entities:

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        direction TB
        MatrixMultiplication[""Matrix Multiplication""]
        ForceTransformations[""Force Transformations""]
        SpatialAlgebra[""Spatial Algebra & Quaternions""]
        ImplicitIntegration[""Implicit Integration Derivatives""]
    end

    subgraph "CodeEntitySpace"
        direction TB
        mul_m[""mul_m() / support.py:mul_m_kernel""]
        apply_ft[""apply_ft() / support.py""]
        xfrc_accumulate[""xfrc_accumulate() / support.py""]
        math_py[""motion_cross() / math.py""]
        derivative_py[""deriv_smooth_vel() / derivative.py""]
    end

    MatrixMultiplication --> mul_m
    ForceTransformations --> apply_ft
    ForceTransformations --> xfrc_accumulate
    SpatialAlgebra --> math_py
    ImplicitIntegration --> derivative_py
```

Sources: [mujoco_warp/_src/support.py:1-35](), [mujoco_warp/_src/math.py:1-30]()

## Mathematical Utilities

The mathematical utilities provide fundamental operations for 3D geometry, quaternion algebra, and spatial vector arithmetic. These are implemented as `wp.func` routines to be called directly from Warp kernels.

MuJoCo Warp utilizes spatial algebra (6D vectors) to represent velocities and forces. Functions like `motion_cross` [mujoco_warp/_src/math.py:134-145]() and `motion_cross_force` [mujoco_warp/_src/math.py:148-159]() handle cross products required for spatial dynamics. Inertia operations (`inert_vec`) multiply 6D motion vectors by 6D inertia matrices [mujoco_warp/_src/math.py:121-132](), while quaternion routines (`mul_quat`, `quat_integrate`, `quat_to_mat`) manage rotations [mujoco_warp/_src/math.py:24-84]().

For a full catalog of mathematical routines, block Cholesky factorizations, and state helpers, see [Mathematical Utilities](#7.1).

## Support Operations

The `support.py` module contains high-level orchestration for matrix and force operations that bridge the gap between low-level math and the physics pipeline.

The `mul_m` function is the primary interface for multiplying vectors by the joint-space inertia matrix $M$, supporting both sparse gather-based implementations and dense SIMT layouts [mujoco_warp/_src/support.py:155-215](). Additionally, `xfrc_accumulate` and `apply_ft` map applied body forces to joint-space generalized forces [mujoco_warp/_src/support_test.py:71-144](), while `next_act` predicts subsequent activation states based on actuator dynamic types [mujoco_warp/_src/support.py:38-65]().

Sources: [mujoco_warp/_src/support.py:38-226](), [mujoco_warp/_src/support_test.py:71-144]()

## Derivative Computations

For implicit integration schemes and constraint solvers, the system must compute derivatives of smooth forces with respect to velocities and assemble effective metrics.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        direction TB
        SmoothForceGradients[""Smooth Force Gradients""]
        EffectiveMetric[""Effective-Metric Assembly""]
    end

    subgraph "CodeEntitySpace"
        direction TB
        deriv_smooth_vel[""deriv_smooth_vel() / derivative.py""]
        eff_build[""eff_build() / derivative.py""]
        eff_solve[""eff_solve() / derivative.py""]
    end

    SmoothForceGradients --> deriv_smooth_vel
    EffectiveMetric --> eff_build
    EffectiveMetric --> eff_solve
```

The derivative pipeline calculates smooth force gradients and constructs effective metrics (such as through block Cholesky factorizations in `block_cholesky.py`) to support stable implicit and discrete integration.

For details on the analytical derivation and implementation, see [Derivative Computations](#7.2).

Sources: [mujoco_warp/_src/block_cholesky.py:21-41]()

## Sleeping and Sensor History

To optimize performance on GPU, inactive kinematic trees can utilize sleep policies (`sleep.py`) that bypass unnecessary updates during idle periods. Additionally, sensor delay and history buffers (`history.py`) manage temporal sensor data streams and integrate cleanly with collision and solver fast paths.

For details on sleep states and sensor buffers, see [Sleeping and Sensor History](#7.3).

---

