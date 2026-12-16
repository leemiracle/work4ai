<!-- source: DeepWiki mcp.deepwiki.com · repo silvery107/rl-mpc-locomotion · page 3 MPC Controller · fetched 2026-12-07 -->

# MPC Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MPC_Controller/FSM_states/FSM_State_Locomotion.py](MPC_Controller/FSM_states/FSM_State_Locomotion.py)
- [MPC_Controller/Parameters.py](MPC_Controller/Parameters.py)
- [MPC_Controller/common/FootSwingTrajectory.py](MPC_Controller/common/FootSwingTrajectory.py)
- [MPC_Controller/common/Quadruped.py](MPC_Controller/common/Quadruped.py)
- [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py](MPC_Controller/convex_MPC/ConvexMPCLocomotion.py)
- [MPC_Controller/math_utils/orientation_tools.py](MPC_Controller/math_utils/orientation_tools.py)
- [MPC_Controller/utils.py](MPC_Controller/utils.py)

</details>



The Model Predictive Control (MPC) controller is a core component of the RL-MPC locomotion framework, responsible for generating optimal contact forces and foot trajectories for quadruped robots. This controller operates at a lower level in the hierarchical control system, receiving commands from either user inputs or a trained reinforcement learning policy, and outputting joint torques to achieve stable locomotion.

For information about how the MPC controller integrates with the Reinforcement Learning system, see [Reinforcement Learning](#5).

## Overview

The MPC controller uses a convex optimization approach to solve for optimal ground reaction forces that will move the robot toward a desired state while maintaining stability. It operates by:

1. Predicting the robot's future states over a finite time horizon
2. Formulating a quadratic program (QP) to minimize the error between predicted and desired states
3. Solving for optimal contact forces that respect physical constraints
4. Generating foot trajectories for swing legs

```mermaid
flowchart TD
    subgraph "MPC Controller"
        ConvexMPC["ConvexMPCLocomotion"]
        Solver["MPC OSQP Solver"]
        Gait["OffsetDurationGait"]
        FootSwing["FootSwingTrajectory"]
    end
    
    subgraph "Inputs"
        StateEstimator["State Estimimator"]
        Commands["Desired State Command"]
        Policy["RL Policy (optional)"]
    end
    
    subgraph "Outputs"
        LegController["Leg Controller"]
    end
    
    StateEstimator -->|"Robot state\n(position, velocity, orientation)"| ConvexMPC
    Commands -->|"Velocity commands\n(x_vel, y_vel, yaw_rate)"| ConvexMPC
    Policy -->|"MPC weights"| ConvexMPC
    
    ConvexMPC -->|"Uses"| Gait
    ConvexMPC -->|"Uses"| FootSwing
    ConvexMPC -->|"Uses"| Solver
    
    Gait -->|"Contact patterns"| ConvexMPC
    Solver -->|"Optimal forces"| ConvexMPC
    
    ConvexMPC -->|"Desired foot positions\nand forces"| LegController
```

Sources:
- [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:24-88]()
- [MPC_Controller/FSM_states/FSM_State_Locomotion.py:11-22]()

## Key Components

### ConvexMPCLocomotion

The `ConvexMPCLocomotion` class is the main implementation of the MPC controller. It handles:

1. Gait management (trotting, bounding, pronking, etc.)
2. Foot trajectory generation
3. MPC optimization for contact forces
4. Integration with the leg controller

```mermaid
classDiagram
    class ConvexMPCLocomotion {
        +initialize(data)
        +run(data)
        -updateMPCIfNeeded(mpcTable, data)
        -solveDenseMPC(mpcTable, data)
        -__SetupCommand(data)
    }
    
    class OffsetDurationGait {
        +getContactState()
        +getSwingState()
        +getMpcTable()
        +getCurrentSwingTime(dt, leg)
        +getCurrentStanceTime(dt, leg)
    }
    
    class FootSwingTrajectory {
        +setInitialPosition(p0)
        +setFinalPosition(pf)
        +setHeight(h)
        +computeSwingTrajectoryBezier(phase, swingTime)
    }
    
    ConvexMPCLocomotion --> OffsetDurationGait : uses
    ConvexMPCLocomotion --> FootSwingTrajectory : uses
```

Sources:
- [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:24-88]()
- [MPC_Controller/common/FootSwingTrajectory.py:7-70]()

### MPC Solver

The MPC controller uses a convex optimization solver (OSQP) to calculate optimal contact forces. The solver:

1. Takes the current robot state (position, velocity, orientation)
2. Uses a simplified dynamics model of the robot
3. Optimizes for contact forces over a prediction horizon
4. Minimizes a weighted cost function of state error and control effort

The optimization problem is formulated as:

```
minimize    Σ w_i * (x_i - x_des_i)² + α * Σ F_i²
subject to  dynamics constraints
            friction cone constraints
            contact schedule constraints
```

Where:
- `x_i` are the predicted states
- `x_des_i` are the desired states
- `w_i` are the weights for different state components
- `F_i` are the contact forces
- `α` is a regularization parameter

Sources:
- [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:128-216]()
- [MPC_Controller/Parameters.py:4-6]()

### Gait Management

The MPC controller supports multiple gait patterns through the `OffsetDurationGait` class. Each gait defines:

1. A contact schedule for each leg
2. Timing for swing and stance phases
3. Transition patterns between legs

The implemented gaits include:

| Gait Type | Description | Use Case |
|-----------|-------------|----------|
| Trotting | Diagonal legs move together | General-purpose locomotion |
| Bounding | Front/rear legs move together | Fast forward motion |
| Pronking | All legs move together | Jumping/special maneuvers |
| Pacing | Legs on same side move together | Lateral movement |
| Galloping | Sequential leg movement | High-speed locomotion |
| Walking | Four-beat gait with stability | Slow, stable movement |

Sources:
- [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:30-56]()
- [MPC_Controller/utils.py:17-24]()

### Foot Trajectory Generation

For legs in the swing phase, the controller generates smooth trajectories using Bezier curves. The `FootSwingTrajectory` class:

1. Sets initial and final foot positions
2. Defines a swing height
3. Computes position, velocity, and acceleration along the trajectory
4. Ensures smooth transitions between stance and swing phases

```mermaid
sequenceDiagram
    participant MPC as "ConvexMPCLocomotion"
    participant Gait as "OffsetDurationGait"
    participant Foot as "FootSwingTrajectory"
    participant Solver as "MPC Solver"
    participant Leg as "LegController"
    
    MPC->>Gait: Get contact states
    Gait-->>MPC: Contact pattern
    
    loop For each leg
        MPC->>MPC: Check if leg is in swing
        alt Leg in swing
            MPC->>Foot: computeSwingTrajectoryBezier()
            Foot-->>MPC: Desired position/velocity
        else Leg in stance
            MPC->>Solver: Compute optimal forces
            Solver-->>MPC: Contact forces
        end
        MPC->>Leg: Send commands
    end
```

Sources:
- [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:271-377]()
- [MPC_Controller/common/FootSwingTrajectory.py:54-70]()

## MPC Execution Flow

The MPC controller operates on a fixed update cycle, with the following execution flow:

1. **Initialization**: Set up the MPC solver, gait parameters, and foot trajectories
2. **Command Setup**: Process desired velocity commands from user input or policy
3. **Gait Selection**: Choose the appropriate gait pattern based on parameters
4. **State Estimation**: Get current robot state from the state estimator
5. **Foot Placement Planning**: Calculate target foot positions based on robot state and desired velocity
6. **MPC Optimization**: Solve for optimal contact forces (runs at a lower frequency than the control loop)
7. **Trajectory Generation**: Generate swing trajectories for legs in swing phase
8. **Command Output**: Send position, velocity, and force commands to the leg controller

Sources:
- [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:222-378]()
- [MPC_Controller/FSM_states/FSM_State_Locomotion.py:138-139]()

## Integration with FSM

The MPC controller is primarily used in the `LOCOMOTION` state of the Finite State Machine (FSM). The `FSM_State_Locomotion` class:

1. Creates and initializes the `ConvexMPCLocomotion` instance
2. Calls the MPC controller's `run` method on each control iteration
3. Performs safety checks to ensure stable locomotion
4. Handles transitions to other states when needed

```mermaid
stateDiagram-v2
    [*] --> PASSIVE
    PASSIVE --> RECOVERY_STAND: Initialize
    RECOVERY_STAND --> LOCOMOTION: Robot stable
    
    state LOCOMOTION {
        [*] --> Initialize
        Initialize --> RunMPC
        RunMPC --> CheckSafety
        CheckSafety --> RunMPC: Safe
        CheckSafety --> [*]: Unsafe
    }
    
    LOCOMOTION --> RECOVERY_STAND: Unsafe condition
    LOCOMOTION --> PASSIVE: User command
```

Sources:
- [MPC_Controller/FSM_states/FSM_State_Locomotion.py:11-139]()
- [MPC_Controller/Parameters.py:35-42]()

## Robot-Specific Configuration

The MPC controller adapts to different robot models through parameters defined in the `Quadruped` class:

1. Physical parameters (mass, inertia, link lengths)
2. MPC weights for different state components
3. Friction coefficients
4. Default body height

These parameters significantly affect the controller's behavior and must be tuned for each robot model.

| Parameter | Description | Impact on Control |
|-----------|-------------|------------------|
| `_bodyMass` | Robot mass | Affects force calculation |
| `_bodyInertia` | Inertia tensor | Affects angular dynamics |
| `_bodyHeight` | Default height | Affects foot placement |
| `_mpc_weights` | State error weights | Prioritizes different control objectives |
| `_friction_coeffs` | Ground friction | Constrains feasible forces |

Sources:
- [MPC_Controller/common/Quadruped.py:12-107]()
- [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:101-108]()

## Customization and Tuning

The MPC controller can be customized through several parameters:

1. **MPC Weights**: Control the trade-off between tracking different state components (position, velocity, orientation)
2. **Gait Parameters**: Adjust timing and patterns for different gaits
3. **Regularization Parameter**: `cmpc_alpha` controls the trade-off between tracking performance and control effort
4. **Foot Trajectory Parameters**: Adjust swing height and timing

These parameters can be set directly or provided by a trained reinforcement learning policy for adaptive behavior.

Sources:
- [MPC_Controller/Parameters.py:4-33]()
- [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:131-135]()

## Conclusion

The MPC controller is a critical component that enables stable and dynamic locomotion for quadruped robots. By solving an optimization problem at each time step, it generates optimal contact forces and foot trajectories that respect the robot's dynamics and environmental constraints. The controller's modular design allows for different gaits, robot models, and integration with higher-level policies.

For information on how this controller integrates with the reinforcement learning system, see [Weight Policy](#5.2).

---

