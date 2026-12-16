<!-- source: DeepWiki mcp.deepwiki.com · repo silvery107/rl-mpc-locomotion · page 2 System Architecture · fetched 2026-12-07 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MPC_Controller/common/LegController.py](MPC_Controller/common/LegController.py)
- [README.md](README.md)
- [RL_MPC_Locomotion.py](RL_MPC_Locomotion.py)
- [docs/1-MIT_cheetah_installation.md](docs/1-MIT_cheetah_installation.md)
- [images/controller_blocks.png](images/controller_blocks.png)
- [images/training_data_flow.png](images/training_data_flow.png)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the RL-MPC Locomotion system architecture, explaining how Reinforcement Learning (RL) and Model Predictive Control (MPC) are integrated in a hierarchical control framework for quadruped locomotion. It covers the major components and their interactions, control flow, and system organization.

For information about installing and running the system, see [Installation](#1.1) and [Quick Start Guide](#1.2). For detailed information about the MPC controller implementation, see [MPC Controller](#3).

## Overview

The RL-MPC Locomotion framework implements a hierarchical control approach that combines the adaptability of reinforcement learning with the reliability of model predictive control for quadruped robot locomotion. The system consists of two primary layers:

1. **High-level policy layer**: A neural network trained via reinforcement learning that provides optimal weights to the MPC controller
2. **Low-level control layer**: A model predictive controller that generates optimal joint torques based on the provided weights

This architecture leverages Isaac Gym for parallel simulation during training and provides interfaces for both simulation and real robot deployment.

Sources: [README.md:1-6](), [README.md:82-97]()

## High-Level Architecture

### System Components Diagram

```mermaid
flowchart TB
    subgraph "RL Environment"
        RL["RL Training"]
        WP["WeightPolicy"]
    end
    
    subgraph "MPC Controller"
        FSM["ControlFSM"]
        MPC["ConvexMPCLocomotion"]
        LEG["LegController"]
        SE["StateEstimator"]
    end
    
    subgraph "System Infrastructure"
        RR["RobotRunner"]
        SIM["Isaac Gym Simulation"]
        GP["Gamepad Input"]
    end
    
    RL --> |"Trains"| WP
    WP --> |"Provides weights"| MPC
    GP --> |"Commands"| RR
    RR --> |"Coordinates"| FSM
    FSM --> |"Selects state"| MPC
    SE --> |"Provides state"| MPC
    MPC --> |"Foot forces"| LEG
    LEG --> |"Joint torques"| SIM
    SIM --> |"Robot state"| SE
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [README.md:9-11](), [README.md:82-97](), [MPC_Controller/robot_runner/RobotRunnerFSM.py](), [MPC_Controller/common/StateEstimator.py](), [MPC_Controller/FSM_states/ControlFSM.py]()

### System Interface Diagram

```mermaid
flowchart LR
    subgraph "User Interface"
        GP["Gamepad Input"]
        CP["Checkpoint Policy"]
    end
    
    subgraph "System Control"
        RR["RobotRunnerFSM/RobotRunnerMin/\nRobotRunnerPolicy"]
    end
    
    subgraph "Robot Models"
        RM["RobotType"]
    end
    
    GP --> RR
    CP --> RR
    RR --> RM
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [RL_MPC_Locomotion.py:1-74](), [MPC_Controller/common/Quadruped.py]()

## Hierarchical Control Framework

The system implements a hierarchical control architecture where higher-level components make decisions that are executed by lower-level components:

```mermaid
flowchart TD
    subgraph "High Level (Policy)"
        NNP["Neural Network Policy"]
        RL["RL Algorithm"]
    end
    
    subgraph "Mid Level (Planning)"
        MPC["ConvexMPCLocomotion"]
        FSM["ControlFSM"]
        GAIT["Gait Management"]
        FT["FootSwingTrajectory"]
    end
    
    subgraph "Low Level (Execution)"
        LC["LegController"]
        SE["StateEstimator"]
    end
    
    NNP --> |"MPC Weights"| MPC
    RL --> |"Trains"| NNP
    
    FSM --> |"State selection"| MPC
    MPC --> |"Uses"| GAIT
    MPC --> |"Uses"| FT
    
    MPC --> |"Desired foot forces"| LC
    SE --> |"Robot state"| MPC
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [README.md:82-97](), [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py](), [MPC_Controller/FSM_states/ControlFSM.py]()

### Control Modes

The system supports different control modes, each implemented by a specific RobotRunner implementation:

| Control Mode | Implementation | Description |
|--------------|----------------|-------------|
| FSM | RobotRunnerFSM | Full control with Finite State Machine for state management |
| Min | RobotRunnerMin | Minimal MPC controller without FSM |
| Policy | RobotRunnerPolicy | Uses a trained RL policy to provide MPC weights |

Sources: [RL_MPC_Locomotion.py:62-71]()

## Data Flow

The system's data flow shows how information travels from inputs to outputs through the various components:

```mermaid
sequenceDiagram
    participant GP as Gamepad/Commands
    participant RR as RobotRunner
    participant FSM as ControlFSM
    participant MPC as ConvexMPCLocomotion
    participant WP as WeightPolicy
    participant LC as LegController
    participant SE as StateEstimator
    participant SIM as Simulation/Robot
    
    GP->>RR: Command input
    WP->>MPC: Weight parameters
    RR->>FSM: Run state machine
    FSM->>MPC: Select locomotion state
    SE->>MPC: Current robot state
    MPC->>MPC: Optimize foot forces
    MPC->>LC: Desired foot positions/forces
    LC->>SIM: Joint torques
    SIM->>SE: Robot state feedback
```

Sources: [RL_MPC_Locomotion.py:95-101](), [MPC_Controller/robot_runner/RobotRunnerFSM.py](), [MPC_Controller/common/LegController.py:108-132]()

### Key Data Transformations

1. **Command to Motion**: User commands (via gamepad) are translated into desired robot velocities
2. **Policy to Weights**: Neural network policy provides weight parameters to the MPC controller
3. **MPC Optimization**: MPC computes optimal foot forces based on current state and objectives
4. **Forces to Torques**: Leg controller converts desired foot forces to joint torques
5. **Robot Feedback**: Robot state is estimated from sensor measurements for control loop closure

Sources: [README.md:82-97](), [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py]()

## MPC Controller Architecture

The MPC controller is the core component of the system, responsible for generating optimal control actions:

```mermaid
flowchart TB
    subgraph "ConvexMPCLocomotion"
        WM["Weight Matrix Construction"]
        OPT["Optimization Problem Setup"]
        SOLVER["MPC OSQP Solver"]
    end
    
    subgraph "Supporting Components"
        GAIT["OffsetDurationGait"]
        FT["FootSwingTrajectory"]
        SE["StateEstimator"]
    end
    
    subgraph "Inputs/Outputs"
        CMD["Command Input"]
        ST["Robot State"]
        TRQ["Desired Forces/Torques"]
    end
    
    WP["WeightPolicy"] --> WM
    CMD --> WM
    ST --> OPT
    
    GAIT --> OPT
    FT --> OPT
    SE --> OPT
    
    WM --> OPT
    OPT --> SOLVER
    SOLVER --> TRQ
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py](), [README.md:82-97]()

### Key Components:

1. **ConvexMPCLocomotion**: Main MPC controller class that coordinates optimization
2. **OffsetDurationGait**: Manages gait patterns and foot contact scheduling
3. **FootSwingTrajectory**: Generates smooth foot trajectories during swing phase
4. **MPC Solver**: C++ implementation of the Quadratic Programming solver (OSQP)

Sources: [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py](), [MPC_Controller/convex_MPC/Gait.py](), [MPC_Controller/common/FootSwingTrajectory.py](), [MPC_Controller/convex_MPC/mpc_osqp.cc]()

## Finite State Machine

The system uses a Finite State Machine (FSM) to manage different robot states and behaviors:

```mermaid
stateDiagram-v2
    [*] --> PASSIVE: Initial State
    
    PASSIVE --> RECOVERY_STAND: control_mode = RECOVERY_STAND
    RECOVERY_STAND --> PASSIVE: control_mode = PASSIVE
    RECOVERY_STAND --> LOCOMOTION: control_mode = LOCOMOTION
    LOCOMOTION --> PASSIVE: control_mode = PASSIVE
    LOCOMOTION --> RECOVERY_STAND: Unstable
    
    state RECOVERY_STAND {
        [*] --> FoldLegs
        FoldLegs --> StandUp: Not upside down
        FoldLegs --> RollOver: Upside down
        StandUp --> Standing
        RollOver --> FoldLegs: After rollover
    }
    
    state LOCOMOTION {
        [*] --> Trot
        Trot --> Walk: Change gait
        Walk --> Bound: Change gait
        Bound --> Trot: Change gait
    }
```

Sources: [MPC_Controller/FSM_states/ControlFSM.py](), [MPC_Controller/FSM_states/FSM_State_RecoveryStand.py](), [MPC_Controller/FSM_states/FSM_State_Locomotion.py]()

### FSM States

| State | Description | Handler |
|-------|-------------|---------|
| PASSIVE | Robot motors disabled | - |
| RECOVERY_STAND | Robot recovering and standing up | FSM_State_RecoveryStand |
| LOCOMOTION | Robot actively moving | FSM_State_Locomotion |

Sources: [MPC_Controller/FSM_states/ControlFSM.py](), [README.md:82-97]()

## Reinforcement Learning Integration

The RL components of the system are responsible for training the high-level policy that provides optimal weights to the MPC controller:

```mermaid
flowchart TD
    subgraph "RL Training Infrastructure"
        HYDRA["Hydra Configuration"]
        TRAIN["Training Runner"]
        VEC["Vectorized Environment"]
        POLICY["RL Policy"]
    end
    
    subgraph "Environment Components"
        TASK["Aliengo Environment"]
        REWARD["Reward Functions"]
        OBS["Observation Space"]
    end
    
    subgraph "Deployment"
        CKPT["Policy Checkpoint"]
        WP["WeightPolicy"]
        MPC["MPC Controller"]
    end
    
    HYDRA --> TRAIN
    TRAIN --> VEC
    VEC --> TASK
    TASK --> REWARD
    TASK --> OBS
    
    TRAIN --> POLICY
    POLICY --> CKPT
    CKPT --> WP
    WP --> MPC
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [RL_Environment/train.py](), [RL_Environment/WeightPolicy.py](), [RL_Environment/tasks/aliengo.py]()

### Training to Deployment Pipeline

1. **Training**: Policy is trained in the RL environment using Isaac Gym simulation
2. **Checkpoint**: Trained policy is saved as a checkpoint
3. **Loading**: Policy checkpoint is loaded by the WeightPolicy class
4. **Integration**: Weight Policy provides optimal parameters to the MPC controller
5. **Execution**: MPC controller uses these weights for optimal control

Sources: [README.md:58-78](), [RL_Environment/WeightPolicy.py]()

## System Implementation Details

### Class Relationships

```mermaid
classDiagram
    class Quadruped {
        +DTYPE[] _bodyMass
        +DTYPE[] _bodyInertia
        +String _bodyName
        +init(RobotType)
    }
    
    class RobotRunner {
        +init(RobotType)
        +run(dof_states, body_states, commands)
    }
    
    class RobotRunnerFSM {
        -ControlFSM _controlFSM
        -LegController _legController
        -StateEstimator _stateEstimator
        +run(dof_states, body_states, commands)
    }
    
    class RobotRunnerPolicy {
        -WeightPolicy _weightPolicy
        +run(dof_states, body_states, commands)
    }
    
    class ControlFSM {
        -FSM_State[] _states
        -FSM_StateEnum _currentState
        +initialize()
        +runFSM()
    }
    
    class ConvexMPCLocomotion {
        -FootSwingTrajectory _footSwingTrajectories[4]
        -OffsetDurationGait _gaitScheduler
        +run(DesiredStateCommand, StateEstimator)
    }
    
    class LegController {
        -LegControllerCommand[] commands
        -LegControllerData[] datas
        +updateData(dof_states)
        +updateCommand()
    }
    
    class WeightPolicy {
        -load_policy(checkpoint)
        +predict(state)
    }
    
    RobotRunner <|-- RobotRunnerFSM
    RobotRunner <|-- RobotRunnerPolicy
    RobotRunnerFSM --> ControlFSM
    RobotRunnerFSM --> LegController
    RobotRunnerFSM --> StateEstimator
    RobotRunnerPolicy --> WeightPolicy
    ControlFSM --> ConvexMPCLocomotion
    ConvexMPCLocomotion --> LegController
    Quadruped <-- RobotRunner
```

Sources: [MPC_Controller/common/Quadruped.py](), [MPC_Controller/robot_runner/RobotRunnerFSM.py](), [MPC_Controller/robot_runner/RobotRunnerPolicy.py](), [MPC_Controller/FSM_states/ControlFSM.py](), [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py](), [MPC_Controller/common/LegController.py](), [RL_Environment/WeightPolicy.py]()

## Robot Models

The system supports multiple quadruped robot models:

| Robot Type | Description |
|------------|-------------|
| Aliengo | Unitree Robotics Aliengo model |
| Go1 | Unitree Robotics Go1 model |
| A1 | Unitree Robotics A1 model |

Each robot model has specific physical parameters (mass, inertia, link lengths) defined in the Quadruped class.

Sources: [README.md:44-48](), [MPC_Controller/common/Quadruped.py]()

## Simulation Environment

The system uses NVIDIA Isaac Gym for simulation:

```mermaid
flowchart TB
    subgraph "Isaac Gym Components"
        GYM["Isaac Gym API"]
        SIM["Simulation"]
        ENV["Environments"]
        VIZ["Visualization"]
    end
    
    subgraph "RL-MPC Components"
        CTRL["MPC Controller"]
        TASK["Robot Task Definition"]
        TRAIN["RL Training"]
    end
    
    CTRL --> GYM
    TASK --> ENV
    TRAIN --> ENV
    GYM --> SIM
    SIM --> VIZ
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [README.md:6](), [RL_MPC_Locomotion.py:30-49](), [RL_Environment/sim_utils.py]()

### Simulation Integration Points

1. **Robot State**: Simulation provides joint and body states to the controllers
2. **Control Actions**: Joint torques computed by the controller are applied to the simulated robot
3. **Training Environment**: RL policy is trained using parallel simulation environments
4. **Visualization**: Rendered output for user monitoring and debugging

Sources: [RL_MPC_Locomotion.py:95-101](), [README.md:58-64]()

## Summary

The RL-MPC Locomotion system implements a hierarchical control framework that combines the adaptability of reinforcement learning with the reliability of model predictive control. The high-level RL policy provides optimal weight parameters to the lower-level MPC controller, which then generates joint torques for quadruped locomotion. The system includes a comprehensive infrastructure for simulation, training, and deployment, supporting multiple robot models and control modes.

This architecture enables efficient quadruped locomotion while providing a framework that can be extended for various terrain types and robot behaviors.

---

