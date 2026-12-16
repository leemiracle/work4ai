<!-- source: DeepWiki mcp.deepwiki.com · repo ros-navigation/navigation2 · extra page MPPI Controller · fetched 2026-11-19 -->

# MPPI Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nav2_mppi_controller/CMakeLists.txt](nav2_mppi_controller/CMakeLists.txt)
- [nav2_mppi_controller/LICENSE.md](nav2_mppi_controller/LICENSE.md)
- [nav2_mppi_controller/README.md](nav2_mppi_controller/README.md)
- [nav2_mppi_controller/benchmark/optimizer_benchmark.cpp](nav2_mppi_controller/benchmark/optimizer_benchmark.cpp)
- [nav2_mppi_controller/critics.xml](nav2_mppi_controller/critics.xml)
- [nav2_mppi_controller/include/nav2_mppi_controller/controller.hpp](nav2_mppi_controller/include/nav2_mppi_controller/controller.hpp)
- [nav2_mppi_controller/include/nav2_mppi_controller/critics/cost_critic.hpp](nav2_mppi_controller/include/nav2_mppi_controller/critics/cost_critic.hpp)
- [nav2_mppi_controller/include/nav2_mppi_controller/critics/goal_angle_critic.hpp](nav2_mppi_controller/include/nav2_mppi_controller/critics/goal_angle_critic.hpp)
- [nav2_mppi_controller/include/nav2_mppi_controller/critics/goal_critic.hpp](nav2_mppi_controller/include/nav2_mppi_controller/critics/goal_critic.hpp)
- [nav2_mppi_controller/include/nav2_mppi_controller/critics/obstacles_critic.hpp](nav2_mppi_controller/include/nav2_mppi_controller/critics/obstacles_critic.hpp)
- [nav2_mppi_controller/include/nav2_mppi_controller/critics/path_align_critic.hpp](nav2_mppi_controller/include/nav2_mppi_controller/critics/path_align_critic.hpp)
- [nav2_mppi_controller/include/nav2_mppi_controller/critics/path_angle_critic.hpp](nav2_mppi_controller/include/nav2_mppi_controller/critics/path_angle_critic.hpp)
- [nav2_mppi_controller/include/nav2_mppi_controller/critics/path_follow_critic.hpp](nav2_mppi_controller/include/nav2_mppi_controller/critics/path_follow_critic.hpp)
- [nav2_mppi_controller/include/nav2_mppi_controller/models/constraints.hpp](nav2_mppi_controller/include/nav2_mppi_controller/models/constraints.hpp)
- [nav2_mppi_controller/include/nav2_mppi_controller/models/optimizer_settings.hpp](nav2_mppi_controller/include/nav2_mppi_controller/models/optimizer_settings.hpp)
- [nav2_mppi_controller/include/nav2_mppi_controller/motion_models.hpp](nav2_mppi_controller/include/nav2_mppi_controller/motion_models.hpp)
- [nav2_mppi_controller/include/nav2_mppi_controller/optimal_trajectory_validator.hpp](nav2_mppi_controller/include/nav2_mppi_controller/optimal_trajectory_validator.hpp)
- [nav2_mppi_controller/include/nav2_mppi_controller/optimizer.hpp](nav2_mppi_controller/include/nav2_mppi_controller/optimizer.hpp)
- [nav2_mppi_controller/include/nav2_mppi_controller/tools/utils.hpp](nav2_mppi_controller/include/nav2_mppi_controller/tools/utils.hpp)
- [nav2_mppi_controller/package.xml](nav2_mppi_controller/package.xml)
- [nav2_mppi_controller/src/controller.cpp](nav2_mppi_controller/src/controller.cpp)
- [nav2_mppi_controller/src/critics/constraint_critic.cpp](nav2_mppi_controller/src/critics/constraint_critic.cpp)
- [nav2_mppi_controller/src/critics/goal_angle_critic.cpp](nav2_mppi_controller/src/critics/goal_angle_critic.cpp)
- [nav2_mppi_controller/src/critics/goal_critic.cpp](nav2_mppi_controller/src/critics/goal_critic.cpp)
- [nav2_mppi_controller/src/critics/obstacles_critic.cpp](nav2_mppi_controller/src/critics/obstacles_critic.cpp)
- [nav2_mppi_controller/src/critics/path_align_critic.cpp](nav2_mppi_controller/src/critics/path_align_critic.cpp)
- [nav2_mppi_controller/src/critics/path_angle_critic.cpp](nav2_mppi_controller/src/critics/path_angle_critic.cpp)
- [nav2_mppi_controller/src/critics/path_follow_critic.cpp](nav2_mppi_controller/src/critics/path_follow_critic.cpp)
- [nav2_mppi_controller/src/critics/prefer_forward_critic.cpp](nav2_mppi_controller/src/critics/prefer_forward_critic.cpp)
- [nav2_mppi_controller/src/critics/twirling_critic.cpp](nav2_mppi_controller/src/critics/twirling_critic.cpp)
- [nav2_mppi_controller/src/noise_generator.cpp](nav2_mppi_controller/src/noise_generator.cpp)
- [nav2_mppi_controller/src/optimizer.cpp](nav2_mppi_controller/src/optimizer.cpp)
- [nav2_mppi_controller/src/trajectory_validators/optimal_trajectory_validator.cpp](nav2_mppi_controller/src/trajectory_validators/optimal_trajectory_validator.cpp)
- [nav2_mppi_controller/src/trajectory_visualizer.cpp](nav2_mppi_controller/src/trajectory_visualizer.cpp)
- [nav2_mppi_controller/test/CMakeLists.txt](nav2_mppi_controller/test/CMakeLists.txt)
- [nav2_mppi_controller/test/controller_state_transition_test.cpp](nav2_mppi_controller/test/controller_state_transition_test.cpp)
- [nav2_mppi_controller/test/critics_tests.cpp](nav2_mppi_controller/test/critics_tests.cpp)
- [nav2_mppi_controller/test/motion_model_tests.cpp](nav2_mppi_controller/test/motion_model_tests.cpp)
- [nav2_mppi_controller/test/noise_generator_test.cpp](nav2_mppi_controller/test/noise_generator_test.cpp)
- [nav2_mppi_controller/test/optimizer_smoke_test.cpp](nav2_mppi_controller/test/optimizer_smoke_test.cpp)
- [nav2_mppi_controller/test/optimizer_unit_tests.cpp](nav2_mppi_controller/test/optimizer_unit_tests.cpp)
- [nav2_mppi_controller/test/trajectory_visualizer_tests.cpp](nav2_mppi_controller/test/trajectory_visualizer_tests.cpp)
- [nav2_mppi_controller/test/utils/factory.hpp](nav2_mppi_controller/test/utils/factory.hpp)
- [nav2_mppi_controller/test/utils/utils.hpp](nav2_mppi_controller/test/utils/utils.hpp)
- [nav2_mppi_controller/test/utils_test.cpp](nav2_mppi_controller/test/utils_test.cpp)

</details>



This page documents the `nav2_mppi_controller` package, which implements a Model Predictive Path Integral (MPPI) local trajectory planner as a `nav2_core::Controller` plugin. It covers the algorithm, the `Optimizer` class, all motion models, critic function plugins, the `NoiseGenerator`, and the `OptimalTrajectoryValidator`.

For documentation on the `ControllerServer` that loads and invokes this plugin, see [2.5.1](#2.5.1). For documentation on the `RegulatedPurePursuitController` or `DWBController` alternatives, see [2.5.2](#2.5.2) and [2.5.4](#2.5.4).

---

## Algorithm Overview

MPPI is a sampling-based Model Predictive Control (MPC) method. At each control cycle, the optimizer:

1. Takes the previous best control sequence as a mean.
2. Samples `batch_size` noisy perturbations from a Gaussian distribution around that mean.
3. Forward-simulates each noisy control sequence through the robot's motion model to generate `batch_size` candidate trajectories.
4. Scores each trajectory using a set of critic functions.
5. Computes a new optimal control sequence as the cost-weighted softmax combination of all sampled sequences.
6. Repeats steps 2–5 for `iteration_count` iterations.
7. Applies a Savitzky-Golay filter to smooth the result.
8. Returns the first command in the optimal sequence.

The solution from the current cycle seeds the next cycle, allowing warm-starting.

**Control loop data flow diagram:**

```mermaid
flowchart TD
    A["computeVelocityCommands()"] --> B["Optimizer::evalControl()"]
    B --> C["Optimizer::prepare()"]
    C --> D["Optimizer::optimize() loop"]
    D --> E["generateNoisedTrajectories()"]
    E --> E1["NoiseGenerator::setNoisedControls()"]
    E1 --> E2["MotionModel::predict()"]
    E2 --> E3["integrateStateVelocities()"]
    E3 --> F["CriticManager::evalTrajectoriesScores()"]
    F --> G["Optimizer::updateControlSequence()"]
    G --> H["savitskyGolayFilter()"]
    H --> I["applyControlSequenceConstraints()"]
    I --> D
    D --> J["OptimalTrajectoryValidator::validateTrajectory()"]
    J -->|"SUCCESS"| K["getControlFromSequenceAsTwist()"]
    J -->|"SOFT_RESET"| D
    J -->|"FAILURE"| L["throw NoValidControl"]
    K --> M["TwistStamped returned"]
```

Sources: [nav2_mppi_controller/src/optimizer.cpp:220-259](), [nav2_mppi_controller/src/optimizer.cpp:262-268]()

---

## Package Structure

The `nav2_mppi_controller` package builds three shared libraries registered via `pluginlib`:

| Library | Plugin Base | Registered Types |
|---|---|---|
| `mppi_controller` | `nav2_core::Controller` | `nav2_mppi_controller::MPPIController` |
| `mppi_critics` | `mppi::critics::CriticFunction` | All critic plugins (see below) |
| `mppi_trajectory_validators` | `mppi::OptimalTrajectoryValidator` | `mppi::DefaultOptimalTrajectoryValidator` |

Sources: [nav2_mppi_controller/CMakeLists.txt:42-50](), [nav2_mppi_controller/CMakeLists.txt:74-86](), [nav2_mppi_controller/CMakeLists.txt:118-120](), [nav2_mppi_controller/critics.xml:1-30]()

---

## MPPIController — Plugin Entry Point

`MPPIController` (in [nav2_mppi_controller/src/controller.cpp]()) is the top-level class that implements `nav2_core::Controller`. It is the ROS 2 lifecycle plugin that the `ControllerServer` loads.

**Key members:**

| Member | Type | Role |
|---|---|---|
| `optimizer_` | `mppi::Optimizer` | Core MPPI computation |
| `trajectory_visualizer_` | `mppi::TrajectoryVisualizer` | Debug visualization |
| `parameters_handler_` | `mppi::ParametersHandler` | Dynamic parameter management |
| `opt_traj_pub_` | `rclcpp::Publisher<nav2_msgs::msg::Trajectory>` | Optional optimal trajectory output |

**Lifecycle callbacks:**

| Callback | Action |
|---|---|
| `configure()` | Initializes `Optimizer`, `TrajectoryVisualizer`, parameter handler |
| `activate()` | Starts parameter handler, activates publishers |
| `deactivate()` | Deactivates publishers |
| `cleanup()` | Shuts down optimizer and visualizer |
| `reset()` | Calls `optimizer_.reset()` between navigation goals |

The main control method is `computeVelocityCommands()`, which holds the costmap mutex, calls `optimizer_.evalControl()`, optionally publishes the optimal trajectory and visualizations, and returns a `TwistStamped`.

Sources: [nav2_mppi_controller/src/controller.cpp:25-155]()

---

## Optimizer Class

`mppi::Optimizer` (defined in [nav2_mppi_controller/include/nav2_mppi_controller/optimizer.hpp](), implemented in [nav2_mppi_controller/src/optimizer.cpp]()) contains all the MPPI math.

**Class relationship diagram:**

```mermaid
classDiagram
    class MPPIController {
        +computeVelocityCommands()
        +configure()
        +setSpeedLimit()
        -optimizer_ Optimizer
        -trajectory_visualizer_ TrajectoryVisualizer
        -parameters_handler_ ParametersHandler
    }
    class Optimizer {
        +evalControl()
        +reset()
        +setSpeedLimit()
        +getGeneratedTrajectories()
        -optimize()
        -prepare()
        -generateNoisedTrajectories()
        -updateControlSequence()
        -applyControlSequenceConstraints()
        -motion_model_ MotionModel
        -critic_manager_ CriticManager
        -noise_generator_ NoiseGenerator
        -trajectory_validator_ OptimalTrajectoryValidator
        -settings_ OptimizerSettings
        -state_ State
        -control_sequence_ ControlSequence
        -generated_trajectories_ Trajectories
        -costs_ ArrayXf
    }
    class CriticManager {
        +evalTrajectoriesScores()
        -on_configure()
    }
    class NoiseGenerator {
        +initialize()
        +setNoisedControls()
        +generateNextNoises()
        +reset()
        +shutdown()
    }
    class MotionModel {
        +predict()
        +applyConstraints()
        +isHolonomic()
    }
    class OptimalTrajectoryValidator {
        +validateTrajectory()
        +initialize()
    }
    MPPIController --> Optimizer
    Optimizer --> CriticManager
    Optimizer --> NoiseGenerator
    Optimizer --> MotionModel
    Optimizer --> OptimalTrajectoryValidator
```

Sources: [nav2_mppi_controller/include/nav2_mppi_controller/optimizer.hpp:56-299]()

### Key Internal Steps

**`prepare()`** ([nav2_mppi_controller/src/optimizer.cpp:290-309]()):
- Stores the current robot pose, speed, and path into `state_` and `path_`.
- Resets per-cycle data: `costs_`, `critics_data_.fail_flag`, `critics_data_.furthest_reached_path_point`, `critics_data_.path_pts_valid`.

**`generateNoisedTrajectories()`** ([nav2_mppi_controller/src/optimizer.cpp:325-331]()):
- Calls `NoiseGenerator::setNoisedControls()` to fill `state_.cvx/cvy/cwz` with `control_sequence_ + noise`.
- Calls `NoiseGenerator::generateNextNoises()` to pre-generate the next batch asynchronously.
- Calls `updateStateVelocities()` → `MotionModel::predict()` to propagate velocities forward respecting acceleration limits.
- Calls `integrateStateVelocities()` to produce `generated_trajectories_` (x, y, yaw for all batch × time_step combinations).

**`updateControlSequence()`** ([nav2_mppi_controller/src/optimizer.cpp:521-561]()):
- Adds a regularization term proportional to `gamma` penalizing controls far from the nominal (information-theoretic MPPI formulation).
- Normalizes costs and computes softmax weights.
- Updates `control_sequence_` as the softmax-weighted sum of `state_.cvx/cvy/cwz`.
- Applies `savitskyGolayFilter()` using the last 4 control history entries for smoothing.
- Calls `applyControlSequenceConstraints()` to enforce velocity and acceleration limits.

**`fallback()`** ([nav2_mppi_controller/src/optimizer.cpp:271-288]()):
- On critic `fail_flag` or invalid trajectory: soft-resets state up to `retry_attempt_limit` times.
- After exceeding the limit, throws `nav2_core::NoValidControl`.

**Control sequence shift** ([nav2_mppi_controller/src/optimizer.cpp:311-323]()):
- When `controller_frequency == 1/model_dt`, `shift_control_sequence` is enabled. The optimal sequence is shifted by one position at the start of each cycle, so time step 0 of the prior cycle becomes a warm start for time step -1.

---

## Motion Models

Three concrete motion model classes inherit from `mppi::MotionModel` ([nav2_mppi_controller/include/nav2_mppi_controller/motion_models.hpp]()):

```mermaid
classDiagram
    class MotionModel {
        +predict(state)
        +applyConstraints(control_sequence)
        +isHolonomic() bool
        +initialize(control_constraints, model_dt)
        #model_dt_ float
        #control_constraints_ ControlConstraints
    }
    class DiffDriveMotionModel {
        +isHolonomic() false
    }
    class OmniMotionModel {
        +isHolonomic() true
    }
    class AckermannMotionModel {
        +isHolonomic() false
        +applyConstraints()
        +getMinTurningRadius() float
        -min_turning_r_ float
    }
    MotionModel <|-- DiffDriveMotionModel
    MotionModel <|-- OmniMotionModel
    MotionModel <|-- AckermannMotionModel
```

| Model | Holonomic | Special constraint |
|---|---|---|
| `DiffDriveMotionModel` | No | None beyond base acceleration limits |
| `OmniMotionModel` | Yes | Populates `vy` dimension |
| `AckermannMotionModel` | No | `applyConstraints()` clamps `wz` to `vx / min_turning_r` |

The motion model is selected via the `motion_model` parameter (`"DiffDrive"`, `"Omni"`, or `"Ackermann"`) and set in `Optimizer::setMotionModel()`.

The base `MotionModel::predict()` propagates velocity forward through all time steps by clamping each step's control velocity within the acceleration envelope around the previous step's velocity. This enforces the dynamics constraints during trajectory generation.

Sources: [nav2_mppi_controller/include/nav2_mppi_controller/motion_models.hpp:45-228](), [nav2_mppi_controller/src/optimizer.cpp:579-594]()

---

## NoiseGenerator

`mppi::NoiseGenerator` (in `nav2_mppi_controller/src/noise_generator.cpp`, declared in `nav2_mppi_controller/include/nav2_mppi_controller/tools/noise_generator.hpp`) runs on a background thread.

- On `initialize()`, it pre-generates a matrix of Gaussian samples of shape `[batch_size, time_steps]` for each control axis (`vx`, `vy`, `wz`) using the configured standard deviations (`vx_std`, `vy_std`, `wz_std`).
- `setNoisedControls()` adds the pre-generated noise to the current `control_sequence_` and writes into `state_.cvx/cvy/cwz`.
- `generateNextNoises()` triggers the background thread to prepare the next batch immediately, overlapping compute with control output.
- When `regenerate_noises = false` (default), the same noise table is reused until explicitly reset, reducing runtime jitter from thread wake-ups.

Sources: [nav2_mppi_controller/src/optimizer.cpp:325-331](), [nav2_mppi_controller/src/optimizer.cpp:52-53]()

---

## Critic Function Plugins

All critics inherit from `mppi::critics::CriticFunction` and are loaded by `mppi::CriticManager`. Each critic implements `score(CriticData & data)`, which adds costs to `data.costs` in-place.

**Critic plugin class diagram:**

```mermaid
classDiagram
    class CriticFunction {
        +on_configure()
        +score(CriticData) *
        +getName() string
        #enabled_ bool
        #power_ int
        #weight_ float
        #parameters_handler_ ParametersHandler
        #costmap_ros_ Costmap2DROS
    }
    class ConstraintCritic
    class CostCritic
    class ObstaclesCritic
    class GoalCritic
    class GoalAngleCritic
    class PathAlignCritic
    class PathAngleCritic
    class PathFollowCritic
    class PreferForwardCritic
    class TwirlingCritic
    class VelocityDeadbandCritic
    CriticFunction <|-- ConstraintCritic
    CriticFunction <|-- CostCritic
    CriticFunction <|-- ObstaclesCritic
    CriticFunction <|-- GoalCritic
    CriticFunction <|-- GoalAngleCritic
    CriticFunction <|-- PathAlignCritic
    CriticFunction <|-- PathAngleCritic
    CriticFunction <|-- PathFollowCritic
    CriticFunction <|-- PreferForwardCritic
    CriticFunction <|-- TwirlingCritic
    CriticFunction <|-- VelocityDeadbandCritic
```

Sources: [nav2_mppi_controller/CMakeLists.txt:74-86](), [nav2_mppi_controller/critics.xml:1-50]()

### Critic Reference

| Critic | Source File | Purpose |
|---|---|---|
| `ConstraintCritic` | `src/critics/constraint_critic.cpp` | Penalizes trajectories that violate velocity limits or Ackermann turning radius |
| `CostCritic` | `src/critics/cost_critic.cpp` | Scores trajectories directly against inflated costmap values; preferred for simpler setups |
| `ObstaclesCritic` | `src/critics/obstacles_critic.cpp` | Converts costmap costs to estimated obstacle distances; applies critical and repulsion penalties; sets `fail_flag` if all trajectories collide |
| `GoalCritic` | `src/critics/goal_critic.cpp` | Penalizes trajectories by Euclidean distance of their end point from the goal; active only within `threshold_to_consider` |
| `GoalAngleCritic` | `src/critics/goal_angle_critic.cpp` | Penalizes final heading error at the goal; supports `symmetric_yaw_tolerance` for reversible robots |
| `PathAlignCritic` | `src/critics/path_align_critic.cpp` | Penalizes trajectories that deviate spatially from the reference path; disabled when path is blocked by dynamic obstacles |
| `PathAngleCritic` | `src/critics/path_angle_critic.cpp` | Penalizes large angular deviation relative to a path point ahead; configurable for forward preference, no-directional-preference, or feasible-path-orientation modes |
| `PathFollowCritic` | `src/critics/path_follow_critic.cpp` | Penalizes trajectories whose endpoint is far from a target path point; primary driver for forward progress |
| `PreferForwardCritic` | `src/critics/prefer_forward_critic.cpp` | Penalizes negative `vx` to bias trajectories towards forward motion |
| `TwirlingCritic` | `src/critics/twirling_critic.cpp` | Penalizes high angular velocity to discourage spinning in place |
| `VelocityDeadbandCritic` | `src/critics/velocity_deadband_critic.cpp` | Penalizes velocities within a deadband range to prevent stall-like behavior at very low speeds |

### CriticData Struct

All critics receive a `CriticData` reference containing shared state for the current cycle:

| Field | Type | Description |
|---|---|---|
| `state` | `models::State &` | Batch velocities and robot pose |
| `trajectories` | `models::Trajectories &` | Batch × time step rollout (x, y, yaw) |
| `path` | `models::Path &` | Reference path as a tensor |
| `goal` | `geometry_msgs::msg::Pose &` | Final goal pose |
| `costs` | `Eigen::ArrayXf &` | Per-trajectory cost accumulator |
| `model_dt` | `float` | Time step duration |
| `fail_flag` | `bool` | Set `true` if all trajectories are in collision |
| `furthest_reached_path_point` | `std::optional<size_t>` | Lazily computed furthest path index |
| `path_pts_valid` | `std::optional<std::vector<bool>>` | Lazily computed path obstacle validity |

`furthest_reached_path_point` and `path_pts_valid` are lazily initialized via `utils::setPathFurthestPointIfNotSet()` and `utils::setPathCostsIfNotSet()` and shared across critics to avoid redundant computation.

Sources: [nav2_mppi_controller/include/nav2_mppi_controller/tools/utils.hpp:290-378](), [nav2_mppi_controller/src/critics/path_align_critic.cpp:40-65](), [nav2_mppi_controller/src/critics/obstacles_critic.cpp:120-195]()

### ObstaclesCritic Detail

The `ObstaclesCritic` uses two cost terms:

- **Critical term** (`critical_weight_`): Applied when a trajectory point is within `collision_margin_distance_` of an obstacle. Uses the inflation layer's cost-to-distance formula.
- **Repulsion term** (`repulsion_weight_`): Applied within the `inflation_radius_` to generally prefer paths away from obstacles. Disabled when the robot is within `near_goal_distance_` of the goal to allow clean final approach.

When `consider_footprint = true`, full SE2 footprint collision checking is used for trajectory points where the center point cost exceeds the circumscribed cost threshold. Otherwise, point cost is used.

Sources: [nav2_mppi_controller/src/critics/obstacles_critic.cpp:105-195]()

---

## OptimalTrajectoryValidator

`mppi::OptimalTrajectoryValidator` is a pluggable interface loaded by `Optimizer` that validates the final optimal trajectory after the MPPI solve. It is loaded via `pluginlib` from the `nav2_mppi_controller` plugin library.

The default implementation is `mppi::DefaultOptimalTrajectoryValidator` (in `src/trajectory_validators/optimal_trajectory_validator.cpp`).

`validateTrajectory()` returns one of three `ValidationResult` values:

| Result | Action |
|---|---|
| `SUCCESS` | Accept the trajectory and return the command |
| `SOFT_RESET` | Discard result, re-run `optimize()` (counts against `retry_attempt_limit`) |
| `FAILURE` | Throw `nav2_core::NoValidControl` immediately |

Sources: [nav2_mppi_controller/src/optimizer.cpp:231-249](), [nav2_mppi_controller/src/optimizer.cpp:56-66]()

---

## Speed Limit Handling

`Optimizer::setSpeedLimit()` ([nav2_mppi_controller/src/optimizer.cpp:596-622]()) scales `constraints.vx_max`, `vx_min`, `vy`, and `wz` proportionally from their base values. Speed limits can be expressed as absolute values or as a percentage.

When a speed limit is active (`isSpeedLimitActive()` returns `true`), dynamic parameter updates to `vx_max`, `vx_min`, `vy_max`, and `wz_max` are rejected to prevent conflicts.

Speed limits are not reset on soft fallback but are reset when `reset(true)` is called (e.g., on new path or full controller reset).

---

## TrajectoryVisualizer

`mppi::TrajectoryVisualizer` ([nav2_mppi_controller/src/trajectory_visualizer.cpp]()) is a helper that publishes:

- `~/candidate_trajectories` (`visualization_msgs/MarkerArray`): A downsampled subset of the batch trajectories, colored from blue (early time steps) to green (late time steps).
- `~/optimal_path` (`nav_msgs/Path`): The optimal trajectory as a path message.

Visualization is only active when `visualize: true`. It is intentionally disabled by default because generating visualization data for 2000 batches at 30 Hz has significant CPU cost.

The downsampling is controlled by:
- `trajectory_step`: Publish every N-th trajectory from the batch.
- `time_step`: Publish every N-th time point along each trajectory.

---

## Parameters

### Core Optimizer Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `motion_model` | string | `"DiffDrive"` | Robot kinematics type: `DiffDrive`, `Omni`, `Ackermann` |
| `critics` | string[] | — | List of critic plugin names to load |
| `batch_size` | int | `1000` | Number of sampled trajectories per iteration |
| `time_steps` | int | `56` | Rollout horizon (number of steps) |
| `model_dt` | double | `0.05` | Time step duration in seconds; must equal `1/controller_frequency` |
| `iteration_count` | int | `1` | MPPI iterations per control cycle |
| `temperature` | double | `0.3` | Softmax selectivity; lower = greedier, 0 = take best trajectory |
| `gamma` | double | `0.015` | Trade-off between smoothness and energy efficiency |
| `vx_max` | double | `0.5` | Maximum forward velocity (m/s) |
| `vx_min` | double | `-0.35` | Minimum (most negative) velocity (m/s) |
| `vy_max` | double | `0.5` | Maximum lateral velocity for holonomic robots (m/s) |
| `wz_max` | double | `1.9` | Maximum angular velocity (rad/s) |
| `ax_max` | double | `3.0` | Maximum forward acceleration (m/s²) |
| `ax_min` | double | `-3.0` | Maximum deceleration (must be negative) |
| `ay_max` | double | `3.0` | Maximum lateral acceleration (holonomic only) |
| `az_max` | double | `3.5` | Maximum angular acceleration (rad/s²) |
| `vx_std` | double | `0.2` | Noise sampling std dev for vx |
| `vy_std` | double | `0.2` | Noise sampling std dev for vy |
| `wz_std` | double | `0.4` | Noise sampling std dev for wz |
| `retry_attempt_limit` | int | `1` | Soft reset attempts before hard failure |
| `visualize` | bool | `false` | Enable trajectory visualization (expensive) |
| `regenerate_noises` | bool | `false` | Re-sample noise every iteration (vs. reuse) |
| `open_loop` | bool | `false` | Use last commanded velocity as initial state instead of odometry |
| `publish_optimal_trajectory` | bool | `false` | Publish `nav2_msgs/Trajectory` for the full optimal sequence |
| `publish_critics_stats` | bool | `false` | Publish `nav2_msgs/CriticsStats` with per-critic cost contributions |

### Ackermann Constraint Parameters (under `AckermannConstraints` namespace)

| Parameter | Type | Default | Description |
|---|---|---|---|
| `min_turning_r` | double | `0.2` | Minimum turning radius (m) |

### TrajectoryVisualizer Parameters (under `TrajectoryVisualizer` namespace)

| Parameter | Type | Default | Description |
|---|---|---|---|
| `trajectory_step` | int | `5` | Subsample factor for batch trajectories |
| `time_step` | int | `3` | Subsample factor along each trajectory |

Sources: [nav2_mppi_controller/src/optimizer.cpp:76-151](), [nav2_mppi_controller/README.md:41-64]()

---

## Published Topics

| Topic | Type | Description |
|---|---|---|
| `~/candidate_trajectories` | `visualization_msgs/MarkerArray` | All sampled trajectories (when `visualize: true`) |
| `~/optimal_path` | `nav_msgs/Path` | Optimal trajectory as a path (when `visualize: true`) |
| `~/optimal_trajectory` | `nav2_msgs/Trajectory` | Full optimal trajectory with velocities (when `publish_optimal_trajectory: true`) |
| `~/critics_stats` | `nav2_msgs/CriticsStats` | Per-critic cost statistics (when `publish_critics_stats: true`) |

Sources: [nav2_mppi_controller/src/controller.cpp:44-54](), [nav2_mppi_controller/src/trajectory_visualizer.cpp:21-39](), [nav2_mppi_controller/README.md:281-286]()

---

## Configuration Example

```yaml
controller_server:
  ros__parameters:
    controller_frequency: 20.0
    FollowPath:
      plugin: "nav2_mppi_controller::MPPIController"
      time_steps: 56
      model_dt: 0.05
      batch_size: 2000
      vx_std: 0.2
      vy_std: 0.2
      wz_std: 0.4
      vx_max: 0.5
      vx_min: -0.35
      vy_max: 0.5
      wz_max: 1.9
      ax_max: 3.0
      ax_min: -3.0
      az_max: 3.5
      iteration_count: 1
      temperature: 0.3
      gamma: 0.015
      motion_model: "DiffDrive"
      visualize: false
      critics: ["ConstraintCritic", "CostCritic", "GoalCritic",
                "GoalAngleCritic", "PathAlignCritic", "PathFollowCritic",
                "PathAngleCritic", "PreferForwardCritic"]
      ConstraintCritic:
        enabled: true
        cost_power: 1
        cost_weight: 4.0
      GoalCritic:
        enabled: true
        cost_power: 1
        cost_weight: 5.0
        threshold_to_consider: 1.4
      GoalAngleCritic:
        enabled: true
        cost_power: 1
        cost_weight: 3.0
        threshold_to_consider: 0.5
      CostCritic:
        enabled: true
        cost_power: 1
        cost_weight: 3.81
        critical_cost: 300.0
        consider_footprint: true
        collision_cost: 1000000.0
        near_goal_distance: 1.0
        trajectory_point_step: 2
      PathAlignCritic:
        enabled: true
        cost_power: 1
        cost_weight: 14.0
        max_path_occupancy_ratio: 0.05
        trajectory_point_step: 4
        threshold_to_consider: 0.5
        offset_from_furthest: 20
      PathFollowCritic:
        enabled: true
        cost_power: 1
        cost_weight: 5.0
        offset_from_furthest: 5
        threshold_to_consider: 1.4
      PathAngleCritic:
        enabled: true
        cost_power: 1
        cost_weight: 2.0
        offset_from_furthest: 4
        threshold_to_consider: 0.5
        max_angle_to_furthest: 1.0
        mode: 0
      PreferForwardCritic:
        enabled: true
        cost_power: 1
        cost_weight: 5.0
        threshold_to_consider: 0.5
```

Sources: [nav2_mppi_controller/README.md:182-279]()

---

## Tuning Notes

- `model_dt` must equal `1/controller_frequency`. Setting it lower is accepted; setting it higher throws a `ControllerException` at initialization.
- The costmap radius must be at least `time_steps * model_dt * vx_max / 2` to give the planner a usable look-ahead. A 3m-wide costmap at 0.5 m/s over 2.8s requires a minimum 1.4m radius.
- `ObstaclesCritic::repulsion_weight` should be reduced as the inflation radius increases, because the penalty term `(inflation_radius - dist_to_obstacle)` grows with radius.
- `PathAlignCritic::offset_from_furthest` should be approximately `prediction_horizon_s * vx_max / path_resolution / 3`.
- `CostCritic` and `ObstaclesCritic` serve similar purposes; typically only one is used at a time. `CostCritic` uses raw costmap cost directly, while `ObstaclesCritic` converts cost to a distance estimate via the inflation layer formula.
- Enabling `consider_footprint: true` requires the costmap to have a non-circular footprint defined and significantly increases compute cost.

Sources: [nav2_mppi_controller/README.md:289-319]()

---

