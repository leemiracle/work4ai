<!-- source: DeepWiki mcp.deepwiki.com · repo ros-navigation/navigation2 · extra page Regulated Pure Pursuit Controller · fetched 2026-11-19 -->

# Regulated Pure Pursuit Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nav2_regulated_pure_pursuit_controller/CMakeLists.txt](nav2_regulated_pure_pursuit_controller/CMakeLists.txt)
- [nav2_regulated_pure_pursuit_controller/README.md](nav2_regulated_pure_pursuit_controller/README.md)
- [nav2_regulated_pure_pursuit_controller/include/nav2_regulated_pure_pursuit_controller/dynamic_window_pure_pursuit_functions.hpp](nav2_regulated_pure_pursuit_controller/include/nav2_regulated_pure_pursuit_controller/dynamic_window_pure_pursuit_functions.hpp)
- [nav2_regulated_pure_pursuit_controller/include/nav2_regulated_pure_pursuit_controller/parameter_handler.hpp](nav2_regulated_pure_pursuit_controller/include/nav2_regulated_pure_pursuit_controller/parameter_handler.hpp)
- [nav2_regulated_pure_pursuit_controller/include/nav2_regulated_pure_pursuit_controller/regulated_pure_pursuit_controller.hpp](nav2_regulated_pure_pursuit_controller/include/nav2_regulated_pure_pursuit_controller/regulated_pure_pursuit_controller.hpp)
- [nav2_regulated_pure_pursuit_controller/package.xml](nav2_regulated_pure_pursuit_controller/package.xml)
- [nav2_regulated_pure_pursuit_controller/src/parameter_handler.cpp](nav2_regulated_pure_pursuit_controller/src/parameter_handler.cpp)
- [nav2_regulated_pure_pursuit_controller/src/regulated_pure_pursuit_controller.cpp](nav2_regulated_pure_pursuit_controller/src/regulated_pure_pursuit_controller.cpp)
- [nav2_regulated_pure_pursuit_controller/test/CMakeLists.txt](nav2_regulated_pure_pursuit_controller/test/CMakeLists.txt)
- [nav2_regulated_pure_pursuit_controller/test/test_dwpp_functions.cpp](nav2_regulated_pure_pursuit_controller/test/test_dwpp_functions.cpp)
- [nav2_regulated_pure_pursuit_controller/test/test_regulated_pp.cpp](nav2_regulated_pure_pursuit_controller/test/test_regulated_pp.cpp)

</details>



## Purpose and Scope

This page documents the Regulated Pure Pursuit Controller, a path-following controller plugin that implements an enhanced variant of the classical Pure Pursuit algorithm. This controller is suitable for differential drive, legged, and Ackermann steering vehicles. It computes velocity commands to follow a provided path while regulating speed based on curvature and proximity to obstacles.

For information about the controller server infrastructure that loads and manages controller plugins, see [Controller Server](#2.5.1). For information about other available controller implementations, see [Other Controllers](#2.5.3).

**Sources**: [nav2_regulated_pure_pursuit_controller/README.md:1-10]()

## Algorithm Overview

### Pure Pursuit Basics

Pure Pursuit is a geometric path tracking algorithm that operates by:
1. Selecting a "lookahead point" on the path at a fixed distance ahead of the robot
2. Computing the arc (circle) that connects the robot's current position to the lookahead point
3. Calculating the curvature of this arc
4. Generating velocity commands where angular velocity is proportional to path curvature

The algorithm continuously prunes the path to the closest point and transforms the relevant segment into the robot's base frame for processing. The lookahead point can be at a fixed distance or velocity-scaled (Adaptive Pure Pursuit).

**Sources**: [nav2_regulated_pure_pursuit_controller/README.md:32-40]()

### Regulated Features

The Regulated Pure Pursuit algorithm adds several regulation mechanisms to improve behavior:

| Regulation Type | Purpose | Key Parameter |
|----------------|---------|---------------|
| **Curvature-based regulation** | Slow down on sharp turns to prevent overshoot | `regulated_linear_scaling_min_radius` |
| **Cost-based regulation** | Reduce speed near obstacles for safety | `cost_scaling_dist`, `cost_scaling_gain` |
| **Approach velocity scaling** | Gradually slow down when nearing the goal | `approach_velocity_scaling_dist` |
| **Collision detection** | Forward-simulate trajectory and check for collisions | `max_allowed_time_to_collision_up_to_carrot` |
| **Rotate to heading** | Enable rotation in place to align with path or goal heading | `use_rotate_to_heading` |

These regulations address common Pure Pursuit issues such as overshoot in high-curvature environments and unsafe behavior near obstacles.

**Sources**: [nav2_regulated_pure_pursuit_controller/README.md:44-62](), [nav2_regulated_pure_pursuit_controller/src/regulated_pure_pursuit_controller.cpp:379-408]()

### Dynamic Window Pure Pursuit (DWPP)

When enabled via the `use_dynamic_window` parameter, the controller uses the Dynamic Window Pure Pursuit algorithm developed by Fumiya Ohnishi. DWPP computes optimal velocity commands while respecting velocity and acceleration constraints, ensuring kinematically feasible commands. It operates by:

1. Computing a dynamic window of feasible velocities based on current speed and acceleration limits
2. Applying the regulated linear velocity constraints to this window
3. Selecting the optimal velocity within the window that best follows the path curvature

**Sources**: [nav2_regulated_pure_pursuit_controller/README.md:64-69](), [nav2_regulated_pure_pursuit_controller/include/nav2_regulated_pure_pursuit_controller/dynamic_window_pure_pursuit_functions.hpp:42-263]()

## Architecture and Components

### Class Structure

```mermaid
classDiagram
    class RegulatedPurePursuitController {
        +configure()
        +activate()
        +deactivate()
        +cleanup()
        +computeVelocityCommands()
        +setSpeedLimit()
        +newPathReceived()
        +cancel()
        +reset()
        -getLookAheadDistance()
        -shouldRotateToPath()
        -shouldRotateToGoalHeading()
        -rotateToHeading()
        -applyConstraints()
        -createCarrotMsg()
    }
    
    class ParameterHandler {
        +getParams()
        +getMutex()
        +activate()
        +deactivate()
        -validateParameterUpdatesCallback()
        -updateParametersCallback()
    }
    
    class CollisionChecker {
        +isCollisionImminent()
        +costAtPose()
    }
    
    class Parameters {
        +max_linear_vel
        +lookahead_dist
        +use_velocity_scaled_lookahead_dist
        +use_regulated_linear_velocity_scaling
        +use_cost_regulated_linear_velocity_scaling
        +use_rotate_to_heading
        +use_dynamic_window
        +max_linear_accel
        +max_angular_accel
    }
    
    class Controller {
        <<interface>>
        +configure()
        +activate()
        +computeVelocityCommands()
        +setSpeedLimit()
    }
    
    RegulatedPurePursuitController ..|> Controller
    RegulatedPurePursuitController --> ParameterHandler
    RegulatedPurePursuitController --> CollisionChecker
    ParameterHandler --> Parameters
```

**Sources**: [nav2_regulated_pure_pursuit_controller/include/nav2_regulated_pure_pursuit_controller/regulated_pure_pursuit_controller.hpp:39-198](), [nav2_regulated_pure_pursuit_controller/include/nav2_regulated_pure_pursuit_controller/parameter_handler.hpp:32-106]()

### Main Components

#### RegulatedPurePursuitController

The primary plugin class implementing the `nav2_core::Controller` interface. Located at [nav2_regulated_pure_pursuit_controller/src/regulated_pure_pursuit_controller.cpp:41-448]().

**Key responsibilities**:
- Lifecycle management (`configure`, `activate`, `deactivate`, `cleanup`)
- Velocity command computation in `computeVelocityCommands()`
- Lookahead point selection and path pruning
- Regulation application
- Collision checking
- Publisher management for visualization topics

**Member variables**:
- `param_handler_`: Manages parameters and dynamic reconfiguration
- `collision_checker_`: Performs collision detection
- `costmap_ros_`: Access to the local costmap
- `tf_`: TF2 buffer for coordinate transformations

**Sources**: [nav2_regulated_pure_pursuit_controller/src/regulated_pure_pursuit_controller.cpp:41-118]()

#### ParameterHandler

Manages parameter declaration, validation, and dynamic reconfiguration. Extends `nav2_util::ParameterHandler<Parameters>`. Located at [nav2_regulated_pure_pursuit_controller/src/parameter_handler.cpp:29-282]().

**Key features**:
- Declares all controller parameters with defaults
- Validates parameter updates (e.g., prevents negative values where inappropriate)
- Enforces constraints (e.g., `allow_reversing` and `use_rotate_to_heading` cannot both be true)
- Thread-safe parameter access via mutex

**Sources**: [nav2_regulated_pure_pursuit_controller/src/parameter_handler.cpp:29-142](), [nav2_regulated_pure_pursuit_controller/include/nav2_regulated_pure_pursuit_controller/parameter_handler.hpp:32-106]()

#### CollisionChecker

Performs forward simulation and collision detection along the trajectory. Located at [nav2_regulated_pure_pursuit_controller/src/collision_checker.cpp]().

**Key methods**:
- `isCollisionImminent()`: Projects robot motion forward and checks for collisions
- `costAtPose()`: Retrieves costmap cost at a specific pose

**Sources**: [nav2_regulated_pure_pursuit_controller/include/nav2_regulated_pure_pursuit_controller/collision_checker.hpp]()

## Execution Flow

### computeVelocityCommands() Flow

```mermaid
flowchart TD
    Start["computeVelocityCommands()"] --> GetTolerance["Get goal checker tolerances<br/>[line 174-180]"]
    GetTolerance --> TransformPath["Transform path to base frame<br/>[line 184-190]"]
    TransformPath --> GetLookahead["getLookAheadDistance()<br/>[line 193]"]
    GetLookahead --> FindCarrot["Find lookahead point on path<br/>nav2_util::getLookAheadPoint()<br/>[line 197]"]
    FindCarrot --> CalcCurvature["calculateCurvature()<br/>[line 203]"]
    CalcCurvature --> CheckFixedCurv{"use_fixed_curvature_lookahead?<br/>[line 206]"}
    
    CheckFixedCurv -->|Yes| FindCurvCarrot["Find curvature lookahead point<br/>[line 207-212]"]
    CheckFixedCurv -->|No| DetermineSign
    FindCurvCarrot --> DetermineSign["Determine velocity sign<br/>forward/backward [line 217-219]"]
    
    DetermineSign --> SetMaxVel["Set linear_vel = max_linear_vel<br/>[line 221]"]
    SetMaxVel --> CheckRotateGoal{"shouldRotateToGoalHeading()?<br/>[line 229]"}
    
    CheckRotateGoal -->|Yes| RotateGoal["rotateToHeading()<br/>to goal orientation [line 232]"]
    CheckRotateGoal -->|No| CheckRotatePath{"shouldRotateToPath()?<br/>[line 233]"}
    
    CheckRotatePath -->|Yes| RotatePath["rotateToHeading()<br/>to path heading [line 235]"]
    CheckRotatePath -->|No| ApplyConstraints["applyConstraints()<br/>[line 238-241]"]
    
    ApplyConstraints --> CheckCancel{"cancelling_?<br/>[line 243]"}
    CheckCancel -->|Yes| DecelCancel["Apply cancel deceleration<br/>[line 245-258]"]
    CheckCancel -->|No| CheckDWPP{"use_dynamic_window?<br/>[line 261]"}
    
    DecelCancel --> CheckDWPP
    
    CheckDWPP -->|No| SimpleAngVel["angular_vel = linear_vel * curvature<br/>[line 262]"]
    CheckDWPP -->|Yes| ComputeDWPP["computeDynamicWindowVelocities()<br/>[line 270-284]"]
    
    SimpleAngVel --> CheckCollision
    ComputeDWPP --> CheckCollision{"use_collision_detection?<br/>[line 290]"}
    
    RotateGoal --> CheckCollision
    RotatePath --> CheckCollision
    
    CheckCollision -->|Yes| DoCollisionCheck["isCollisionImminent()?<br/>[line 291]"]
    DoCollisionCheck -->|Collision| ThrowError["Throw NoValidControl<br/>[line 293]"]
    DoCollisionCheck -->|No collision| PublishMarkers
    CheckCollision -->|No| PublishMarkers["Publish visualization markers<br/>[line 297-299]"]
    
    PublishMarkers --> PopulateCmd["Populate TwistStamped<br/>[line 302-305]"]
    PopulateCmd --> Return["Return cmd_vel"]
```

**Sources**: [nav2_regulated_pure_pursuit_controller/src/regulated_pure_pursuit_controller.cpp:161-311]()

### Regulation Functions

The `applyConstraints()` method applies multiple velocity regulation mechanisms:

```mermaid
flowchart LR
    Input["Input: max_linear_vel"] --> CurvReg{"use_regulated_linear<br/>_velocity_scaling?"}
    CurvReg -->|Yes| CurvConstraint["heuristics::curvatureConstraint()<br/>Scale by path curvature<br/>[line 387-388]"]
    CurvReg -->|No| CostReg
    
    CurvConstraint --> CostReg{"use_cost_regulated<br/>_linear_velocity_scaling?"}
    CostReg -->|Yes| CostConstraint["heuristics::costConstraint()<br/>Scale by obstacle proximity<br/>[line 393]"]
    CostReg -->|No| TakeMin
    
    CostConstraint --> TakeMin["Take minimum of constraints<br/>[line 397]"]
    TakeMin --> EnforceMin["Enforce min speed<br/>[line 398]"]
    EnforceMin --> ApproachScale["heuristics::approachVelocityConstraint()<br/>Slow on goal approach<br/>[line 401-403]"]
    ApproachScale --> ClampVel["Clamp to [0, max_linear_vel]<br/>[line 406]"]
    ClampVel --> ApplySign["Apply forward/backward sign<br/>[line 407]"]
```

**Sources**: [nav2_regulated_pure_pursuit_controller/src/regulated_pure_pursuit_controller.cpp:379-408]()

## Configuration Parameters

### Velocity Limits

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_linear_vel` | double | 0.5 | Maximum forward linear velocity (m/s) |
| `min_linear_vel` | double | -0.5 | Minimum linear velocity (m/s), used for DWPP |
| `max_angular_vel` | double | 2.5 | Maximum angular velocity (rad/s), used for DWPP |
| `min_angular_vel` | double | -2.5 | Minimum angular velocity (rad/s), used for DWPP |

### Acceleration Limits

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_linear_accel` | double | 2.5 | Maximum linear acceleration (m/s²), used for DWPP |
| `max_linear_decel` | double | -2.5 | Maximum linear deceleration (m/s²), used for DWPP |
| `max_angular_accel` | double | 3.2 | Maximum angular acceleration (rad/s²), used for rotation and DWPP |
| `max_angular_decel` | double | -3.2 | Maximum angular deceleration (rad/s²), used for DWPP |

### Lookahead Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `lookahead_dist` | double | 0.6 | Fixed lookahead distance (m) |
| `min_lookahead_dist` | double | 0.3 | Minimum lookahead distance for velocity-scaled mode (m) |
| `max_lookahead_dist` | double | 0.9 | Maximum lookahead distance for velocity-scaled mode (m) |
| `lookahead_time` | double | 1.5 | Time gain for velocity-scaled lookahead (s) |
| `use_velocity_scaled_lookahead_dist` | bool | false | Enable adaptive lookahead based on velocity |
| `use_fixed_curvature_lookahead` | bool | false | Use separate lookahead point for curvature calculation |
| `curvature_lookahead_dist` | double | 1.0 | Distance for curvature lookahead if fixed mode enabled (m) |
| `interpolate_curvature_after_goal` | bool | false | Allow curvature interpolation past goal (requires `use_fixed_curvature_lookahead`) |

### Regulation Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `use_regulated_linear_velocity_scaling` | bool | true | Enable curvature-based velocity regulation |
| `regulated_linear_scaling_min_radius` | double | 0.9 | Minimum turning radius to trigger regulation (m) |
| `regulated_linear_scaling_min_speed` | double | 0.25 | Minimum speed to maintain even in high curvature (m/s) |
| `use_cost_regulated_linear_velocity_scaling` | bool | false | Enable obstacle proximity-based velocity regulation |
| `cost_scaling_dist` | double | 0.6 | Distance from obstacle to start scaling (m) |
| `cost_scaling_gain` | double | 1.0 | Gain for cost-based scaling (≤ 1.0) |
| `inflation_cost_scaling_factor` | double | 3.0 | Inflation layer scaling factor from costmap config |

### Approach Behavior

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `min_approach_linear_velocity` | double | 0.05 | Minimum velocity when approaching goal (m/s) |
| `approach_velocity_scaling_dist` | double | 0.6 | Distance from goal to start velocity scaling (m) |

### Rotation Behavior

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `use_rotate_to_heading` | bool | true | Enable in-place rotation to path/goal heading |
| `rotate_to_heading_angular_vel` | double | 1.8 | Angular velocity for rotation maneuvers (rad/s) |
| `rotate_to_heading_min_angle` | double | 0.785 | Minimum angle deviation to trigger rotation (rad) |
| `allow_reversing` | bool | false | Allow backward motion (mutually exclusive with `use_rotate_to_heading`) |

### Collision Detection

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `use_collision_detection` | bool | true | Enable forward trajectory collision checking |
| `max_allowed_time_to_collision_up_to_carrot` | double | 1.0 | Time horizon for collision checking (s), capped at lookahead |
| `min_distance_to_obstacle` | double | -1.0 | Minimum allowed distance to obstacles along trajectory (m), disabled if ≤ 0 |

### Dynamic Window Mode

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `use_dynamic_window` | bool | false | Enable Dynamic Window Pure Pursuit algorithm with acceleration constraints |

### Advanced Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `stateful` | bool | true | Maintain state for goal heading rotation (once within tolerance, always rotate to heading) |
| `use_cancel_deceleration` | bool | false | Apply gradual deceleration when goal is canceled |
| `cancel_deceleration` | double | 3.2 | Deceleration rate when canceling (m/s²) |

**Sources**: [nav2_regulated_pure_pursuit_controller/README.md:73-107](), [nav2_regulated_pure_pursuit_controller/src/parameter_handler.cpp:36-135]()

## Integration with Controller Server

The Regulated Pure Pursuit Controller integrates with the Controller Server through the `nav2_core::Controller` interface:

```mermaid
sequenceDiagram
    participant CS as ControllerServer
    participant RPP as RegulatedPurePursuitController
    participant PH as ParameterHandler
    participant CC as CollisionChecker
    participant TF as TF2 Buffer
    participant CM as Costmap2DROS
    
    Note over CS: Plugin loading via pluginlib
    CS->>RPP: configure(node, name, tf, costmap_ros)
    RPP->>PH: Create ParameterHandler
    PH-->>RPP: params_
    RPP->>CC: Create CollisionChecker
    RPP->>RPP: Create visualization publishers
    RPP-->>CS: Configured
    
    CS->>RPP: activate()
    RPP->>PH: activate() (register param callbacks)
    RPP->>RPP: Activate publishers
    RPP-->>CS: Active
    
    loop Control Loop (20 Hz default)
        CS->>CS: Transform global plan to local frame
        CS->>RPP: computeVelocityCommands(pose, speed, goal_checker, plan, goal)
        RPP->>TF: Transform plan to base_link frame
        RPP->>RPP: getLookAheadDistance(speed)
        RPP->>RPP: Find lookahead point on path
        RPP->>RPP: Calculate curvature
        RPP->>RPP: applyConstraints(curvature, speed, cost, path)
        alt use_dynamic_window == true
            RPP->>RPP: computeDynamicWindowVelocities()
        else
            RPP->>RPP: angular_vel = linear_vel * curvature
        end
        alt use_collision_detection == true
            RPP->>CC: isCollisionImminent(pose, linear_vel, angular_vel)
            CC->>CM: Check footprint costs along trajectory
            CC-->>RPP: collision result
        end
        RPP-->>CS: TwistStamped cmd_vel
        CS->>CS: Publish to cmd_vel topic
    end
    
    CS->>RPP: deactivate()
    RPP->>PH: deactivate() (unregister param callbacks)
    RPP-->>CS: Deactivated
    
    CS->>RPP: cleanup()
    RPP-->>CS: Cleaned up
```

**Sources**: [nav2_regulated_pure_pursuit_controller/src/regulated_pure_pursuit_controller.cpp:41-118](), [nav2_regulated_pure_pursuit_controller/src/regulated_pure_pursuit_controller.cpp:161-311]()

## Plugin Registration

The controller is registered as a plugin using `pluginlib`:

```cpp
PLUGINLIB_EXPORT_CLASS(
  nav2_regulated_pure_pursuit_controller::RegulatedPurePursuitController,
  nav2_core::Controller)
```

Plugin description file: [nav2_regulated_pure_pursuit_controller/nav2_regulated_pure_pursuit_controller.xml]()

**Configuration example**:
```yaml
controller_server:
  ros__parameters:
    controller_plugins: ["FollowPath"]
    FollowPath:
      plugin: "nav2_regulated_pure_pursuit_controller::RegulatedPurePursuitController"
      max_linear_vel: 0.5
      lookahead_dist: 0.6
      use_velocity_scaled_lookahead_dist: false
      use_regulated_linear_velocity_scaling: true
      use_rotate_to_heading: true
```

**Sources**: [nav2_regulated_pure_pursuit_controller/src/regulated_pure_pursuit_controller.cpp:446-448](), [nav2_regulated_pure_pursuit_controller/package.xml:39]()

## Published Topics

| Topic | Type | Description |
|-------|------|-------------|
| `lookahead_point` | `geometry_msgs/PointStamped` | Current lookahead (carrot) point on path |
| `curvature_lookahead_point` | `geometry_msgs/PointStamped` | Lookahead point used for curvature calculation (if `use_fixed_curvature_lookahead` is true) |
| `is_rotating_to_heading` | `std_msgs/Bool` | Whether controller is currently in rotation-to-heading mode |

**Sources**: [nav2_regulated_pure_pursuit_controller/src/regulated_pure_pursuit_controller.cpp:73-77](), [nav2_regulated_pure_pursuit_controller/README.md:166-172]()

## Key Algorithms

### Curvature Calculation

The curvature calculation is performed in the `calculateCurvature()` function at [nav2_regulated_pure_pursuit_controller/src/regulated_pure_pursuit_controller.cpp:145-159]():

```
Given lookahead point (x, y) in base_link frame:
  carrot_dist² = x² + y²
  curvature = 2 * y / carrot_dist²
```

This represents the curvature of the circular arc connecting the robot to the lookahead point.

**Sources**: [nav2_regulated_pure_pursuit_controller/src/regulated_pure_pursuit_controller.cpp:145-159]()

### Dynamic Window Pure Pursuit

When `use_dynamic_window` is enabled, the algorithm computes feasible velocity bounds:

```mermaid
flowchart TD
    Start["Current velocity (v, ω)"] --> ComputeDW["computeDynamicWindow()<br/>Compute feasible velocities<br/>considering acceleration limits"]
    ComputeDW --> Bounds["Dynamic window bounds:<br/>[v_min, v_max]<br/>[ω_min, ω_max]"]
    Bounds --> ApplyReg["applyRegulationToDynamicWindow()<br/>Intersect with regulated velocity"]
    ApplyReg --> RegBounds["Regulated dynamic window"]
    RegBounds --> FindOpt["computeOptimalVelocityWithinDynamicWindow()<br/>Find closest point to ω = κ·v<br/>that maximizes |v|"]
    FindOpt --> Output["Optimal (v, ω)"]
```

The algorithm finds the velocity within the dynamic window that:
1. Best satisfies the Pure Pursuit relationship `ω = κ·v` (where κ is curvature)
2. Maximizes speed in the direction of motion

**Sources**: [nav2_regulated_pure_pursuit_controller/include/nav2_regulated_pure_pursuit_controller/dynamic_window_pure_pursuit_functions.hpp:56-111](), [nav2_regulated_pure_pursuit_controller/include/nav2_regulated_pure_pursuit_controller/dynamic_window_pure_pursuit_functions.hpp:140-263](), [nav2_regulated_pure_pursuit_controller/include/nav2_regulated_pure_pursuit_controller/dynamic_window_pure_pursuit_functions.hpp:282-311]()

## State Management

The controller maintains several state variables for stateful behavior:

| State Variable | Purpose |
|----------------|---------|
| `has_reached_xy_tolerance_` | Tracks if robot has reached XY goal tolerance (for `stateful` mode) |
| `is_rotating_to_heading_` | Currently executing rotation to heading |
| `cancelling_` | Goal has been canceled, applying deceleration |
| `finished_cancelling_` | Cancel deceleration complete |
| `last_command_velocity_` | Last commanded velocity (for DWPP current speed) |

The `reset()` method clears these states when a new goal is received.

**Sources**: [nav2_regulated_pure_pursuit_controller/include/nav2_regulated_pure_pursuit_controller/regulated_pure_pursuit_controller.hpp:186-191](), [nav2_regulated_pure_pursuit_controller/src/regulated_pure_pursuit_controller.cpp:436-442]()

---

