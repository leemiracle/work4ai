<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · page 4 Inverse Kinematics · fetched 2026-11-12 -->

# Inverse Kinematics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+fk-serial-chains-b5090fad.fixed.md
- newton/_src/sim/articulation.py
- newton/_src/sim/articulation_cuda.py
- newton/tests/test_eval_fk.py

</details>



This page provides a high-level overview of Newton's inverse kinematics (IK) system, which solves for joint configurations that achieve desired end-effector poses. The IK system is primarily used for robot manipulation tasks where you need to compute joint angles to reach target positions and orientations in workspace. 

For detailed documentation on solvers, optimizers, and objective types, see [IK Solver and Objectives](#4.1). For practical implementations and usage patterns, see [IK Usage Examples](#4.2).

**Sources:** [newton/ik.py:1-30](), [newton/_src/sim/ik/ik_solver.py:196-224]()

---

## System Overview

Newton's IK system provides an iterative solver that computes joint configurations to satisfy multiple simultaneous objectives. The system is designed for real-time robotics applications and supports GPU acceleration via Warp kernels [newton/_src/sim/ik/ik_common.py:79-104](), batch solving across multiple independent problems [newton/_src/sim/ik/ik_solver.py:199-202](), and flexible optimization backends.

The subsystem relies on articulated models and kinematic evaluations to iteratively refine joint positions (`joint_q`) until objective residuals are minimized.

**Sources:** [newton/_src/sim/ik/ik_solver.py:196-224](), [newton/_src/sim/ik/ik_common.py:79-104]()

---

## IK Workflow and Architecture

The typical workflow involves initializing an `IKSolver` with a target `Model` and a collection of objectives, then repeatedly stepping the solver in a control loop to update joint targets for simulation [newton/_src/sim/ik/ik_solver.py:196-224]().

Diagram: IK System Architecture and Control Loop Integration
```mermaid
graph TB
    subgraph "Control Loop"
        A["User Code / Target Pose"] --> B["Update Objectives<br/>(IKObjective)"]
        B --> C["IKSolver.step()<br/>(Iterative Refinement)"]
        C --> D["Output Joint Configuration<br/>joint_q"]
        D --> E["Simulation Control<br/>Control.joint_target_pos"]
    end

    subgraph "IK Solver Subsystem"
        F["class IKSolver"] --> G["Optimizer Backend<br/>(IKOptimizerLM / IKOptimizerLBFGS)"]
        G --> H["Residual Evaluation<br/>compute_costs"]
        H --> I["Kinematic Forward Pass<br/>eval_fk_batched"]
    end

    C --> F
```
**Sources:** [newton/_src/sim/ik/ik_solver.py:196-224](), [newton/_src/sim/ik/ik_lm_optimizer.py:22-38](), [newton/_src/sim/ik/ik_lbfgs_optimizer.py:105-128]()

---

## Child Pages

The IK system is documented in detail across the following child pages:

- **[IK Solver and Objectives](#4.1)**: Documents `IKSolver`, Levenberg-Marquardt (`IKOptimizerLM`) and L-BFGS (`IKOptimizerLBFGS`) optimizers, and objective classes (`IKObjectivePosition`, `IKObjectiveRotation`, `IKObjectiveJointLimit`) along with their usage [newton/_src/sim/ik/ik_solver.py:1-224](), [newton/_src/sim/ik/ik_objectives.py:1-158]().
- **[IK Usage Examples](#4.2)**: Walks through practical application examples including Franka robotic arms, H1 humanoids, custom objective definitions, and multi-object stacking scenarios [newton/ik.py:1-30]().

For implementation details and solver configurations, refer to the respective child sections.

**Sources:** [newton/ik.py:1-30](), [newton/_src/sim/ik/ik_solver.py:1-224](), [newton/_src/sim/ik/ik_objectives.py:1-158]()

---

