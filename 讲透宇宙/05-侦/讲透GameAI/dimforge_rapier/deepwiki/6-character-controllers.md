<!-- source: DeepWiki mcp.deepwiki.com · repo dimforge/rapier · page 6 Character Controllers · fetched 2026-11-12 -->

# Character Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/rapier3d/tests/issue_485_kcc_depenetration.rs
- crates/rapier3d/tests/issue_862_kcc_impulse_point.rs
- examples2d/character_controller2.rs
- examples2d/debug_intersection2.rs
- examples2d/rope_joints2.rs
- examples2d/utils/character.rs
- examples3d/character_controller3.rs
- examples3d/rope_joints3.rs
- examples3d/utils/character.rs
- src/control/character_controller.rs
- src/control/pid_controller.rs

</details>



This section covers Rapier's built-in facilities for controlling character and vehicle motion in physics simulations. It organizes three primary built-in controller systems:

- **Kinematic Character Controller**: Provides direct shape movement with collision handling and features like stairs, slopes, and ground snapping. Useful for player-controlled characters or NPCs requiring precise movement and responsiveness.
- **PID Controller for Dynamic Characters**: Controls dynamic rigid bodies using proportional-integral-derivative feedback, allowing physics-driven interaction combined with goal-directed motion.
- **Ray-Cast Vehicle Controller**: Simulates wheeled vehicles with suspension and tire forces, built on ray-cast queries and applying impulses to a dynamic chassis.

Each controller serves different use cases and body types but all rely on Rapier's collision detection and physics pipeline. This page offers a high-level overview and links to detailed child pages for each controller type.

---

## Overview of Controller Types

Rapier's character controllers vary by how they manage motion, the types of physics bodies they manipulate, and how gravity is handled.

| Controller Type                 | Controlled Body Type        | Main API Call                | Gravity Handling        | Typical Use Case                       |
|--------------------------------|-----------------------------|------------------------------|------------------------|-------------------------------------|
| **KinematicCharacterController** | `KinematicPositionBased`    | `move_shape()`               | Caller adds gravity to desired movement | Player characters, precise collision response |
| **PdController**                | `Dynamic`                   | `rigid_body_correction()`   | Physics simulation applies gravity       | Dynamic characters needing physical simulation |
| **PidController**               | `Dynamic`                   | `rigid_body_correction()`   | Physics simulation applies gravity       | More advanced dynamic control with integral term |
| **DynamicRayCastVehicleController** | `Dynamic`                   | `update_vehicle()`          | Physics simulation applies gravity       | Wheeled vehicles with suspension and friction |

The kinematic controller gives direct, explicit control over the character shape with collision detection and custom floor/slopes/stairs logic. In contrast, the PID and PD controllers regulate dynamic rigid bodies with velocity corrections, letting Rapier's physics handle collision response naturally. The vehicle controller specializes in simulating wheeled vehicles via ray-casting suspension and tire friction.

---

## Kinematic Character Controller

### Purpose and Use

The `KinematicCharacterController` supports classic game movement scenarios: walking, climbing stairs, sliding along slopes, and snapping to ground. It is designed for kinematic bodies (`KinematicPositionBased`) where movement is specified directly rather than based on forces or impulses.

This approach allows detailed control of movement and collision handling like step climbing and slope limits, but does not simulate physical responses like inertia or external forces. It suits player characters or NPCs requiring predictable and responsive movement.

### High-Level Architecture and Movement Steps

```mermaid
flowchart TD
    A["Caller provides:\ndt, desired_translation,\ncharacter_shape, character_pose"] --> B["KinematicCharacterController::move_shape()"]
    B --> C["Extract shape dimensions\n(compute_dims)"]
    B --> D["Check grounding status and apply friction\n(detect_grounded_status_and_apply_friction)"]
    B --> E["Iteratively cast shape\n(Loop: cast_shape via QueryPipeline)"]
    E -->|"Hit detected"| F["Analyze hit (HitInfo):\nwall, slope, non-slip slope"]
    F --> G["Auto-step logic for stairs\n(handle_stairs)"]
    F --> H["Slope handling and sliding\n(handle_slopes)"]
    G --> I["Adjust translation\n(advance translation, reduce remaining)"]
    H --> I
    E -->|"No hit"| J["Consume remaining translation\n(end loop)"]
    I --> K["Friction with moving platforms\n(detect_grounded_status_and_apply_friction)"]
    K --> L["Snap to ground if appropriate\n(snap_to_ground)"]
    L --> M["Return final movement\n(EffectiveCharacterMovement)"]
```

### Configuration Highlights

- `up`: World up direction vector, determines classification of floors, walls, and ceilings.
- `offset`: Distance gap to maintain from surfaces to avoid visual clipping.
- `slide`: When true, remaining translation is redirected along collided surfaces for sliding.
- `autostep`: Optional stair climbing parameters specifying max step height and min clear width.
- `max_slope_climb_angle`: Maximum angle for traversable slopes.
- `min_slope_slide_angle`: Minimum angle to prevent sliding down slopes.
- `snap_to_ground`: Optional snapping distance to attach the character firmly to floors.

For full configuration options and detailed mechanics like stair climbing, slope handling, and depenetration, see the child page [Kinematic Character Controller](#6.1).

Sources: [src/control/character_controller.rs:116-178](), [src/control/character_controller.rs:265-414]()

---

## PID and PD Controllers for Dynamic Characters

### Purpose and Use

`PidController` and its simplified variant `PdController` handle dynamic rigid bodies by calculating velocity corrections to drive the rigid body toward a target pose. Unlike the kinematic controller, these are physics-driven and let collisions, gravity, and dynamics naturally affect the character.

- `PdController`: Proportional-Derivative controller, sufficient for many game use-cases.
- `PidController`: Full PID controller with integral correction for accumulated errors.

These controllers adjust linear and angular velocities based on configured gain parameters and apply corrections only on enabled axes.

### Core Types and Relationships

```mermaid
classDiagram
    class PdController {
        +lin_kp: Vector
        +lin_kd: Vector
        +ang_kp: AngVector
        +ang_kd: AngVector
        +axes: AxesMask
        +new(kp, kd, axes)
        +rigid_body_correction(rb, target_pose, target_vels) RigidBodyVelocity
    }

    class PidController {
        +pd: PdController
        +lin_integral: Vector
        +ang_integral: AngVector
        +lin_ki: Vector
        +ang_ki: AngVector
        +new(kp, ki, kd, axes)
        +rigid_body_correction(dt, rb, target_pose, target_vels) RigidBodyVelocity
    }

    class PdErrors {
        +linear: Vector
        +angular: AngVector
    }

    PidController --> PdController : contains
    PdController ..> PdErrors : uses internally
```

### Gain Parameters

- **Proportional Gain (`kp`)**: Corrects based on position error.
- **Derivative Gain (`kd`)**: Damps velocity error.
- **Integral Gain (`ki`)**: Combats steady-state errors by integrating past errors (in `PidController`).

Users configure these gains to tune responsiveness vs. damping.

For full API usage and guidance on when to prefer PID control over kinematic methods, see [PID Controller for Dynamic Characters](#6.2).

Sources: [src/control/pid_controller.rs:1-176]()

---

## Ray-Cast Vehicle Controller

### Purpose and Use

The `DynamicRayCastVehicleController` simulates wheeled vehicles on dynamic rigid bodies by casting rays downward from wheel positions to detect ground contact. It computes suspension compression, engine and brake forces, and tire friction slip based on ray cast results.

This controller requires a dynamic chassis rigid body and an array of wheels, each with tuning parameters for physical realism.

### Key Components

| Entity             | Code Symbol                      | Role |
|--------------------|---------------------------------|------|
| Vehicle controller  | `DynamicRayCastVehicleController` | Manages chassis and wheels, performs ray casts, applies forces |
| Wheel              | `Wheel`                         | Holds wheel state: rotation, suspension, impulses, steering |
| Wheel tuning       | `WheelTuning`                   | Parameters for suspension stiffness/damping, friction slip |

### High-Level Controller Structure

```mermaid
flowchart LR
    CHASSIS["RigidBody (Dynamic) 'chassis'"] --- VEHICLE["DynamicRayCastVehicleController"]
    VEHICLE --- WHEELS["Vec<Wheel>"]
    WHEELS --- TUNING["WheelTuning\n(stiffness, damping, friction)"]
    WHEELS --- RAY["RayCastInfo (ground detection)"]
```

Typical usage updates vehicle state every simulation frame through `update_vehicle()`, performing ray casts via `QueryPipeline` and applying impulses accordingly.

Full details, including wheel suspension dynamics and example usage, are on [Ray-Cast Vehicle Controller](#6.3).

Sources: [src/control/ray_cast_vehicle_controller.rs:17-30](), [src/control/ray_cast_vehicle_controller.rs:114-176](), [examples3d/vehicle_controller3.rs:35-45]()

---

## Relationship Among Controllers

Rapier's character controllers offer different trade-offs between direct control, physical realism, and the specific types of entities being controlled. The following diagram relates these high-level purposes to code entities:

```mermaid
flowchart TD
    subgraph "Kinematic Controller"
        KCC[KinematicCharacterController]
        move_shape["move_shape()"]
        KCC --> move_shape
    end

    subgraph "PID/PD Controllers"
        PID[PidController / PdController]
        correction["rigid_body_correction()"]
        PID --> correction
    end

    subgraph "Vehicle Controller"
        VEH[DynamicRayCastVehicleController]
        update_v["update_vehicle()"]
        VEH --> update_v
    end

    PlayerCharacters --> KinematicCharacterController
    NPCs/DynamicObjs --> PID
    WheeledVehicles --> VEH

    style PlayerCharacters fill:none stroke:#000,stroke-width:1px
    style NPCs/DynamicObjs fill:none stroke:#000,stroke-width:1px
    style WheeledVehicles fill:none stroke:#000,stroke-width:1px
```

Each controller integrates tightly with Rapier's broad/narrow phase collision detection and physics stepping but exposes distinct control patterns for various gameplay and simulation scenarios.

---

## Which Controller Should You Use?

| Scenario                                  | Recommended Controller            | Notes                                                   |
|-------------------------------------------|---------------------------------|---------------------------------------------------------|
| Player or NPC requiring exact movement, stair climbing, slopes | `KinematicCharacterController` | Kinematic; manages movement through shape casting       |
| Dynamic character requiring physics-based interaction | `PidController` or `PdController` | Physics-driven with velocity corrections                |
| Wheeled vehicle with suspension and tire physics | `DynamicRayCastVehicleController` | Specialized vehicle controller managing wheels           |

See the respective child pages for detailed implementation and tuning guidance:

- [Kinematic Character Controller](#6.1)
- [PID Controller for Dynamic Characters](#6.2)
- [Ray-Cast Vehicle Controller](#6.3)

---

## Summary

Rapier’s character controllers provide flexible tools for implementing a variety of character and vehicle motion schemes:

- `KinematicCharacterController` for controlled kinematic movement with collision response and stair/ground handling.
- Robust PID and PD controllers for driving dynamic rigid bodies toward target poses using velocity corrections.
- Ray-cast based vehicle controller simulating realistic suspension and tire friction.

Together they form a versatile set of building blocks for game physics and robotics that leverage Rapier’s high-performance collision and physics pipeline.

---

# References and Sources

- Character controller core implementation & types: [src/control/character_controller.rs:116-178](), [src/control/character_controller.rs:265-414]()
- PID/PD controller details: [src/control/pid_controller.rs:1-176]()
- Vehicle controller overview: [src/control/ray_cast_vehicle_controller.rs:17-30](), [src/control/ray_cast_vehicle_controller.rs:114-176]()
- Usage examples: [examples2d/character_controller2.rs:9-197](), [examples3d/character_controller3.rs:1-194](), [examples2d/utils/character.rs:1-207](), [examples3d/utils/character.rs:1-206]()

---

