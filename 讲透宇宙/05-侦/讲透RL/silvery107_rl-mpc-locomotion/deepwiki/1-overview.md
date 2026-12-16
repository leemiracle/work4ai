<!-- source: DeepWiki mcp.deepwiki.com · repo silvery107/rl-mpc-locomotion · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MPC_Controller/common/LegController.py](MPC_Controller/common/LegController.py)
- [README.md](README.md)
- [RL_MPC_Locomotion.py](RL_MPC_Locomotion.py)
- [images/MPC_Sim2Real.gif](images/MPC_Sim2Real.gif)
- [images/MPC_Stair_Demo.gif](images/MPC_Stair_Demo.gif)
- [images/RL_MPC_Compare.gif](images/RL_MPC_Compare.gif)
- [images/RL_Paraller_16.gif](images/RL_Paraller_16.gif)
- [images/controller_blocks.png](images/controller_blocks.png)
- [images/training_data_flow.png](images/training_data_flow.png)

</details>



This document provides an introduction to the RL-MPC Locomotion framework, a hierarchical control system for quadruped robot locomotion that combines Reinforcement Learning (RL) and Model Predictive Control (MPC). This implementation enables fast simulation, efficient RL training, and robust quadruped locomotion control in various environments.

## Purpose and Scope

The RL-MPC Locomotion framework aims to:

1. Provide a fast simulation and RL training framework for quadruped locomotion tasks
2. Implement a hierarchical control approach where an RL-trained policy network dynamically predicts optimal weight parameters for an MPC controller
3. Create a portable control framework that can be integrated with various simulators and robot platforms
4. Enable training in simulation and potential transfer to real robot hardware

The MPC controller is based on [MIT's Cheetah Software](https://github.com/mit-biomimetics/Cheetah-Software) but implemented in Python, and the RL training component leverages NVIDIA's Isaac Gym for parallel simulation.

For installation instructions, see [Installation](#1.1). For basic usage, refer to the [Quick Start Guide](#1.2).

## System Architecture

### Hierarchical Control Framework

The core of the RL-MPC Locomotion system is a hierarchical control architecture that combines the analytical precision of model-based control with the adaptability of learning-based approaches.

**Hierarchical Control Architecture Diagram**

```mermaid
graph TD
    subgraph "High-Level Controller"
        NN["Neural Network Policy"]
    end
    
    subgraph "Low-Level Controller"
        MPC["Model Predictive Controller"]
        JointPD["Joint PD Controller"]
    end
    
    subgraph "Robot"
        Dynamics["Robot Dynamics"]
        StateProc["State Processing"]
    end
    
    NN --> |"Weights"| MPC
    MPC --> |"Reaction Force"| JointPD
    JointPD --> |"Joint Torque"| Dynamics
    Dynamics --> |"Sensor Data"| StateProc
    StateProc --> |"States"| MPC
    StateProc --> |"States"| NN
```

Sources: [README.md:2-6](), [images/controller_blocks.png]()

### Key Components

The system consists of several interconnected components:

1. **Neural Network Policy**: A high-level policy trained via reinforcement learning that provides optimal weight parameters to the MPC controller
2. **Model Predictive Controller**: Computes optimal reaction forces for the robot's feet based on a simplified dynamics model
3. **Joint PD Controller**: Converts desired reaction forces into joint torques
4. **Robot Model**: Represents the physical properties and kinematics of the quadruped robot
5. **State Estimator**: Processes sensor data to estimate the robot's state
6. **Finite State Machine**: Manages different robot control states like passive, recovery, and locomotion

**System Components Diagram**

```mermaid
graph TD
    subgraph "Robot Control"
        Runner["RobotRunner"] --> |"Manages"| FSM["ControlFSM"]
        FSM --> |"State: Locomotion"| ConvexMPC["ConvexMPCLocomotion"]
        FSM --> |"State: Recovery"| Recovery["RecoveryStand"]
        ConvexMPC --> |"Uses"| MPCSolver["OSQP Solver"]
        ConvexMPC --> |"Uses"| GaitGenerator["Gait"]
        ConvexMPC --> |"Uses"| FootTraj["FootSwingTrajectory"]
        ConvexMPC --> |"Updates"| LegCtrl["LegController"]
    end
    
    subgraph "State Estimation"
        StateEst["StateEstimator"]
    end
    
    subgraph "External Input"
        RLPolicy["WeightPolicy"]
        Gamepad["GamepadReader"]
    end
    
    subgraph "Simulation"
        IsaacGym["Isaac Gym"]
    end
    
    RLPolicy --> |"Weight Parameters"| ConvexMPC
    Gamepad --> |"Commands"| Runner
    Runner --> |"Torque Commands"| LegCtrl
    LegCtrl --> |"Joint Torques"| IsaacGym
    IsaacGym --> |"Robot State"| StateEst
    StateEst --> |"Estimated State"| ConvexMPC
    IsaacGym --> |"Joint State"| LegCtrl
```

Sources: [README.md:86-97](), [RL_MPC_Locomotion.py:47-101](), [MPC_Controller/common/LegController.py:65-132]()

## Data Flow

The control loop operates at each simulation step with the following data flow:

1. The robot's current state is measured from sensors/simulation
2. The State Estimator processes this data to provide a clean state estimate
3. The RL Policy (if enabled) calculates weight parameters for the MPC controller
4. The MPC controller computes optimal reaction forces based on the current state and a simplified dynamics model
5. These forces are converted to joint torques by the Leg Controller
6. The joint torques are applied to the robot in simulation or on real hardware

**Control Flow Diagram**

```mermaid
flowchart TD
    subgraph "Simulation Loop"
        direction LR
        sim["Isaac Gym Simulation"] --> |"Step Physics"| fetch["Fetch Results"]
        fetch --> |"Get States"| input["Process Inputs"]
        input --> |"Run Controllers"| apply["Apply Torques"]
        apply --> sim
    end
    
    subgraph "Controller Execution"
        getState["Get DOF/Body States"] --> |"Robot State"| estState["State Estimation"]
        estState --> |"Pose/Velocity"| runControl["Run Controller"]
        runControl --> |"Compute Leg Torques"| applyTorque["Apply Joint Torques"]
    end
    
    fetch --> getState
    apply --> applyTorque
```

Sources: [RL_MPC_Locomotion.py:81-102]()

### RL Training Flow

The RL training component operates in parallel across multiple environments to efficiently learn weight parameters for the MPC controller:

**RL Training Flow Diagram**

```mermaid
flowchart TD
    subgraph "GPU Processing"
        direction LR
        env["PhyX Simulation"] --> |"Parallel Environments"| obs["Observation & Reward Calculation"]
        obs --> |"State/Reward Data"| learning["Learning Framework"]
        learning --> |"Actions"| controllers["MPC Controllers"]
        controllers --> env
    end
    
    subgraph "Training Process"
        train["train.py"] --> |"Creates"| vecTask["Vectorized Environment"]
        vecTask --> |"Defines"| aliengo["Aliengo Environment"]
        aliengo --> |"Uses"| weights["Weight Policy"]
        weights --> |"Updates"| policy["Policy Network"]
    end
```

Sources: [README.md:99-107](), [images/training_data_flow.png]()

## Supported Robots and Controllers

### Robot Models

The framework currently supports the following quadruped robot models:

- **Aliengo**: Unitree Robotics Aliengo quadruped
- **Go1**: Unitree Robotics Go1 quadruped
- **A1**: Unitree Robotics A1 quadruped

### Controller Types

Three controller modes are available:

1. **FSM**: The full controller with Finite State Machine that manages transitions between different robot states
2. **Min**: A minimal MPC controller without FSM
3. **Policy**: Uses the RL-trained policy to provide weights to the MPC controller

## Usage Examples

The framework can be used in several ways:

- **Run MPC controller**: Execute the MPC controller with manual gamepad input
  ```bash
  python RL_MPC_Locomotion.py --robot=Aliengo
  ```

- **Train new policy**: Train a reinforcement learning policy to generate MPC weights
  ```bash
  cd RL_Environment
  python train.py task=Aliengo headless=False
  ```

- **Run with pre-trained policy**: Use a trained policy to control the MPC
  ```bash
  python RL_MPC_Locomotion.py --robot=Aliengo --mode=Policy --checkpoint=path/to/ckpt
  ```

Sources: [README.md:43-80](), [RL_MPC_Locomotion.py:13-21]()

## Finite State Machine

The robot's behavior is managed through a Finite State Machine (FSM) that handles different control states.

**FSM State Diagram**

```mermaid
stateDiagram-v2
    [*] --> PASSIVE: "Initial State"
    
    PASSIVE --> RECOVERY_STAND: "Parameters.control_mode = RECOVERY_STAND"
    RECOVERY_STAND --> PASSIVE: "Parameters.control_mode = PASSIVE"
    RECOVERY_STAND --> LOCOMOTION: "Parameters.control_mode = LOCOMOTION"
    LOCOMOTION --> PASSIVE: "Parameters.control_mode = PASSIVE"
    
    state RECOVERY_STAND {
        [*] --> FoldLegs
        FoldLegs --> StandUp: "Not upside down"
        FoldLegs --> RollOver: "Upside down"
        StandUp --> FoldLegs: "Body height too low"
        RollOver --> FoldLegs: "After rollover complete"
    }
```

The FSM manages transitions between three main states:
- **PASSIVE**: The robot is inactive with no torques applied
- **RECOVERY_STAND**: The robot attempts to stand up from any position
- **LOCOMOTION**: The robot is actively walking/running using the MPC controller

The gamepad can be used to manually trigger state transitions by pressing the RB button to switch between LOCOMOTION and RECOVERY_STAND states.

Sources: [README.md:56-57](), [RL_MPC_Locomotion.py:103-105]()

This overview provides a high-level understanding of the RL-MPC Locomotion framework. For more detailed information on specific components, please refer to the corresponding wiki pages.

---

