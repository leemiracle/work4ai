<!-- source: DeepWiki mcp.deepwiki.com · repo dimforge/rapier · page 4 Constraints and Dynamics · fetched 2026-11-12 -->

# Constraints and Dynamics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/dynamics/mod.rs
- src/dynamics/solver/mod.rs

</details>



This section covers Rapier's constraint-based dynamics system, which forms the core of the physics simulation. Constraints are mathematical equations that enforce physical relationships between bodies—preventing interpenetration at contacts, maintaining joint connections, and ensuring proper articulated body motion. Rapier solves these constraints iteratively using velocity-based methods organized around islands of interacting bodies.

The subsystems covered in this section are:

- **[Integration Parameters and Configuration](#4.1)**: Timestep settings, solver iterations, and numerical stability parameters.
- **[Impulse Joints](#4.2)**: Generic 6-DOF joints and specialized joint types (revolute, prismatic, fixed, etc.) built on the `GenericJoint` framework.
- **[Multibody Joints and Articulated Bodies](#4.3)**: Reduced-coordinate simulation for articulated chains using the `Multibody` struct and Jacobian-based solvers.
- **[Island Management and Sleeping](#4.4)**: How `IslandManager` groups connected bodies into independent simulation islands for performance and stability.
- **[Parallel Constraint Solving](#4.5)**: Rayon-based parallel execution using `ParallelIslandSolver`, interaction coloring, and SIMD grouping.
- **[Velocity Constraint Solver](#4.6)**: The core iterative solver lifecycle including warmstarting, impulse writeback, and the `VelocitySolver`.

---

## Constraint-Based Physics Overview

Rapier uses a constraint-based approach where physical interactions are formulated as constraint equations. Each constraint generates impulses that modify body velocities to satisfy the constraint conditions.

### Constraint Types

| Constraint Type       | Purpose                                        | Code Entity / Container                |
|-----------------------|------------------------------------------------|--------------------------------------|
| Contact Constraints    | Prevent interpenetration, model friction/restitution | `ContactManifold` from NarrowPhase   |
| Impulse Joints        | Maintain flexible or rigid relationships between bodies | `ImpulseJointSet` and `GenericJoint`  |
| Multibody Joints      | High-precision articulation for robotic or character chains | `MultibodyJointSet`                   |
| Stabilization         | Correct positional drift through spring-like coefficients | `SpringCoefficients` and ERP/CFM parameters |

---

### High-Level Data Flow

```mermaid
graph TB
    subgraph "Input Data"
        ContactManifolds["ContactManifold<br/>(NarrowPhase contacts)"]
        ImpulseJoints["ImpulseJointSet<br/>GenericJoint and subclasses"]
        MultibodyJoints["MultibodyJointSet"]
        IntegrationParameters["IntegrationParameters<br/>numerical config"]
    end
    
    subgraph "Island Grouping"
        IslandManager["IslandManager<br/>groups connected bodies"]
        ActiveSet["Active set of RigidBodyHandles"]
    end
    
    subgraph "Constraint Solver Pipeline"
        Categorization["categorize_contacts & categorize_joints"]
        Grouping["ParallelInteractionGroups<br/>interaction coloring"]
        VelocitySolver["VelocitySolver / ParallelVelocitySolver"]
    end
    
    subgraph "Constraints"
        ContactConstraintTypes["ContactConstraint types"]
        JointConstraintTypes["JointConstraint types"]
    end
    
    subgraph "Output"
        UpdatedBodies["RigidBodySet<br/>updated velocities/positions"]
        StoredImpulses["Impulse caches on joints"]
    end
    
    ContactManifolds --> IslandManager
    ImpulseJoints --> IslandManager
    MultibodyJoints --> IslandManager
    
    IslandManager --> ActiveSet
    ActiveSet --> Categorization
    
    Categorization --> Grouping
    Grouping --> ContactConstraintTypes
    Grouping --> JointConstraintTypes
    
    ContactConstraintTypes --> VelocitySolver
    JointConstraintTypes --> VelocitySolver
    IntegrationParameters --> VelocitySolver
    
    VelocitySolver --> UpdatedBodies
    VelocitySolver --> StoredImpulses
```

This data flow highlights how the simulation steps start from collision/contact data and joint constraints, proceed through island formation, then to interaction categorization and grouping, and finally are solved iteratively to update the bodies.

Sources:  
- [src/dynamics/mod.rs:1-55]()  
- [src/dynamics/solver/mod.rs:1-23]()  

---

## Solver Architecture

Rapier's solver can operate either in single-threaded or parallel modes depending on feature flags. It relies on a multi-stage approach involving island-based decomposition of the simulation graph.

### Core Solver Entities and Relationships

```mermaid
classDiagram
    class IntegrationParameters {
        +dt: Real
        +num_solver_iterations: usize
        +num_additional_friction_iterations: usize
        +length_unit: Real
        +friction_model: FrictionModel
    }
    
    class IslandManager {
        +active_islands: Vec~usize~
        +active_set: Vec~RigidBodyHandle~
        +persistent_islands: PersistentIslands
    }
    
    class StagedIslandSolver {
        +init_and_solve()
        +parallel_execution()
    }
    
    class VelocitySolver {
        +solver_vels: Vec~SolverVel~
        +solve_one_iteration()
    }

    class GenericJoint {
        +local_frame1: Pose
        +local_frame2: Pose
        +locked_axes: JointAxesMask
        +motor_axes: JointAxesMask
    }
    
    IntegrationParameters --> StagedIslandSolver : configures solver behavior
    IslandManager --> StagedIslandSolver : supplies active islands/groups
    StagedIslandSolver --> VelocitySolver : iterative constraint solve
    GenericJoint --> JointConstraint : joint constraints provided
```

The `StagedIslandSolver` manages the high-level solving process, splitting work by islands and applying either single-threaded or multi-threaded solving phases via the `VelocitySolver`. The `IntegrationParameters` influence solver behavior such as timestep and friction model.

Sources:  
- [src/dynamics/mod.rs:24-25,48]()  
- [src/dynamics/solver/mod.rs:20-22]()  
- [src/dynamics/joint/mod.rs:10-20]()  

---

## Constraint Categorization and Parallel Grouping

Before solving, the system classifies each constraint based on body types (rigid or multibody links) and interaction type (contacts or joints). Functions like `categorize_contacts` and `categorize_joints` perform this classification [src/dynamics/solver/categorization.rs:5-22]().

To enable efficient parallel solving, Rapier uses an interaction coloring method through the `ParallelInteractionGroups` structure. This ensures no two constraints within the same color group share a dynamic body, thus avoiding race conditions during parallel execution [src/dynamics/solver/interaction_groups.rs:37-170]().

---

## Joint Systems

Rapier supports two distinct joint systems to model physical constraints between bodies:

1. **Impulse Joints**  
   These build upon `GenericJoint` and apply impulses during velocity solving to maintain constraints. These joints allow locking/freeing specific axes, defining motors, and setting limits. Common joint types include `RevoluteJoint`, `PrismaticJoint`, `FixedJoint`, and others like `SphericalJoint` and `SpringJoint`. These are contained within `ImpulseJointSet` and interact closely with the velocity solver [src/dynamics/joint/generic_joint.rs:9-141]().

2. **Multibody Joints**  
   Designed for reduced-coordinate articulated bodies frequently used in robotics, these joints form a kinematic tree with linked bodies (`MultibodyJointSet`). They enable high-precision articulation using Jacobian-based solvers and constrain degrees of freedom exactly by solving forward and inverse kinematics for the chain [src/dynamics/solver/categorization.rs:22]().

### Joint Configuration

Joint degrees of freedom (DoF) are controlled by `JointAxesMask`, specifying which axes are locked, free, or motor-driven. Motors provide velocity or positional control on specific axes, while limits restrict range of motion [src/dynamics/joint/generic_joint.rs:18-116](). This allows precise control over joint behavior.

---

## Parallel Constraint Solving

Rapier uses Rayon to implement multi-threaded solvers when the `parallel` feature is enabled. The `StagedIslandSolver` distributes work across threads for each island. It uses atomic counters and work-stealing to balance load, leveraging the interaction coloring groups to maximize parallel efficiency without data races.

The core of parallel solving involves:

- **Thread Context Management** for synchronization and atomic state.  
- **Concurrent Batching** where solver tasks pick up batches in a thread-safe manner.  
- **SIMD and Grouping** for vectorized solve steps.

This parallelization provides scalable solver performance across CPUs while maintaining determinism when configured [src/dynamics/solver/parallel_island_solver.rs:10-180](), [src/dynamics/solver/parallel_velocity_solver.rs:20-50]().

---

## Velocity Constraint Solver Lifecycle

The `VelocitySolver` applies impulses to enforce constraints through an iterative solve. Its lifecycle involves:

- Construction of constraint sets from categorized contacts and joints.  
- Warmstarting from previous impulses to improve convergence.  
- Multiple solve iterations updating velocity states.  
- Writing back impulse data for joint motors and limits.  
- Application of friction models including Coulomb and twist friction.

This solver is central to Rapier’s dynamics step, and is used both in single-threaded and parallel contexts (via `ParallelVelocitySolver` wrappers) [src/dynamics/solver/velocity_solver.rs]().

---

## Sub-Pages

For detailed documentation on each dynamics subsystem, see the following pages:

- **[Integration Parameters and Configuration](#4.1)**: Numerical settings and spring models.  
- **[Impulse Joints](#4.2)**: Detailed guide to `GenericJoint` and its derivatives.  
- **[Multibody Joints and Articulated Bodies](#4.3)**: Reduced-coordinate dynamics and Inverse Kinematics.  
- **[Island Management and Sleeping](#4.4)**: Performance optimization via body grouping.  
- **[Parallel Constraint Solving](#4.5)**: Deep dive into coloring and multi-threaded execution.  
- **[Velocity Constraint Solver](#4.6)**: The math and implementation of the PGS/TGS solver.

---

Sources:  
- [src/dynamics/mod.rs:3-55]()  
- [src/dynamics/solver/mod.rs:1-23]()  
- [src/dynamics/joint/generic_joint.rs:9-141]()  
- [src/dynamics/solver/categorization.rs:5-22]() (not provided but referenced)  
- [src/dynamics/solver/interaction_groups.rs:37-170]() (not provided but referenced)  
- [src/dynamics/solver/parallel_island_solver.rs:10-180]() (not provided but referenced)  
- [src/dynamics/solver/parallel_velocity_solver.rs:20-50]() (not provided but referenced)

---

