# Page: Overview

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [MPC_Controller/convex_MPC/mpc_osqp.cc](MPC_Controller/convex_MPC/mpc_osqp.cc)
- [RL_Environment/cfg/config.yaml](RL_Environment/cfg/config.yaml)
- [environment.yml](environment.yml)
- [setup.py](setup.py)

</details>



This page provides comprehensive instructions for setting up the RL-MPC Locomotion development environment, installing all necessary dependencies, and building the project. The installation process involves setting up a Python environment, cloning external repositories, and compiling C++ components for the MPC controller.

## Prerequisites

Before beginning the installation process, ensure your system meets the following requirements:

- **Operating System**: Linux (preferred) or macOS
- **CUDA-capable GPU**: Required for Isaac Gym physics simulation
- **Python 3.8**: Required for compatibility with the dependencies
- **Git**: Required for cloning the repository and submodules
- **C++ Compiler**: Required for building the MPC controller

Sources: [setup.py:148-181](), [environment.yml:6-8]()

## Installation Workflow

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Initialize Submodules"]
    B --> C["Create Conda Environment"]
    C --> D["Install Dependencies"]
    D --> E["Build C++ Components"]
    E --> F["Verify Installation"]
    
    subgraph "Environment Setup"
        C
        D
    end
    
    subgraph "Build Process"
        E
    end
```

Sources: [environment.yml](), [setup.py](), [.gitmodules]()

## 1. Clone the Repository

Clone the repository and initialize all required submodules:

```bash
git clone https://github.com/silvery107/rl-mpc-locomotion
cd rl-mpc-locomotion
git submodule update --init --recursive
```

The repository includes several essential submodules:

```mermaid
graph TD
    MainRepo["rl-mpc-locomotion"] --> Pybind11["extern/pybind11"]
    MainRepo --> QPOASES["extern/qpoases"]
    MainRepo --> Eigen3["extern/eigen3"] 
    MainRepo --> RSL_RL["extern/rsl_rl"]
    
    Pybind11 --> |"Used for"| PythonBindings["Python C++ Bindings"]
    QPOASES --> |"Used for"| QPSolver["QP Solver Alternative"]
    Eigen3 --> |"Used for"| LinearAlgebra["Linear Algebra Operations"]
    RSL_RL --> |"Used for"| RLFramework["Reinforcement Learning Framework"]
```

Sources: [.gitmodules:1-14]()

## 2. Set Up the Conda Environment

The project uses Conda for environment management. Create the environment using the provided configuration file:

```bash
conda env create -f environment.yml
conda activate rlmpc
```

The environment includes the following key dependencies:

| Category | Dependencies |
|----------|-------------|
| Python | Python 3.8 |
| Deep Learning | PyTorch 1.10.0, CUDA Toolkit 11.3 |
| Scientific Computing | NumPy 1.20.0, SciPy |
| Visualization | TensorBoard |
| Configuration | Hydra Core 1.1.0, OmegaConf 2.1 |
| Input Handling | inputs 0.5 |
| C++ Integration | pybind11 |

Sources: [environment.yml:1-19]()

## 3. Installing Isaac Gym

The RL-MPC Locomotion project relies on NVIDIA's Isaac Gym for physics simulation. This is a separate package that must be downloaded and installed from NVIDIA's website.

1. Download Isaac Gym from [NVIDIA's Isaac Gym website](https://developer.nvidia.com/isaac-gym)
2. Extract the downloaded archive
3. Install the Isaac Gym Python package:

```bash
cd isaacgym/python
pip install -e .
```

Sources: [RL_Environment/cfg/config.yaml:18-26]()

## 4. Build the MPC Controller

The MPC controller is implemented in C++ and must be compiled before use. The build process is managed by `setup.py` and creates Python bindings for the C++ code:

```bash
pip install -e .
```

This command:
1. Compiles the C++ MPC controller code
2. Links against required libraries (OSQP, qpOASES)
3. Creates Python bindings using pybind11
4. Installs the package in development mode

```mermaid
flowchart TD
    Setup["setup.py"] --> CompileC++["Compile C++ Code"]
    CompileC++ --> BuildOSQP["Build OSQP Solver"]
    CompileC++ --> BuildQPOASES["Build qpOASES Solver"]
    BuildOSQP --> CreateBindings["Create Python Bindings"]
    BuildQPOASES --> CreateBindings
    CreateBindings --> InstallPackage["Install Package"]
    
    subgraph "C++ Components"
        BuildOSQP
        BuildQPOASES
        MPC["MPC_Controller/convex_MPC/mpc_osqp.cc"]
    end
    
    MPC --> CompileC++
```

Sources: [setup.py:101-194](), [MPC_Controller/convex_MPC/mpc_osqp.cc:950-983]()

## 5. Build System Details

The build system compiles the MPC controller in `MPC_Controller/convex_MPC/mpc_osqp.cc` along with related libraries:

| Component | Purpose |
|-----------|---------|
| OSQP | Primary QP solver for the MPC controller |
| qpOASES | Alternative QP solver |
| Eigen | Linear algebra operations |
| pybind11 | Python C++ bindings |

The compiled module (`mpc_osqp`) provides Python bindings for the `ConvexMpc` class, which implements the MPC controller.

Sources: [setup.py:101-147](), [MPC_Controller/convex_MPC/mpc_osqp.cc:178-553]()

## 6. Configuration

After installation, you may need to configure the system before running. Configuration files are located in the `RL_Environment/cfg` directory:

- `config.yaml`: Main configuration file with settings for the simulation environment
- Task-specific configuration files (e.g., `Aliengo.yaml`)

Key configuration options include:

| Option | Description |
|--------|-------------|
| `physics_engine` | Physics engine to use (PhysX or Flex) |
| `pipeline` | Pipeline for running physics (GPU or CPU) |
| `sim_device` | Device for running the physics simulation |
| `rl_device` | Device for running the RL algorithms |

Sources: [RL_Environment/cfg/config.yaml:18-27]()

## 7. Verify Installation

To verify that the installation was successful, you can run one of the example scripts provided in the repository. For more information about running the system, refer to the [Quick Start Guide](#1.2).

## Troubleshooting

If you encounter issues during installation, check the following:

1. **CUDA Compatibility**: Ensure your NVIDIA drivers are compatible with CUDA 11.3
2. **Compiler Issues**: Make sure you have a modern C++ compiler (C++17 support required)
3. **Missing Dependencies**: Verify all submodules were correctly initialized
4. **Isaac Gym Issues**: Check that Isaac Gym was correctly installed

For operating system-specific issues:

- **Linux**: The build script adds specific flags for Linux builds [setup.py:149-168]()
- **macOS**: macOS builds require additional flags and frameworks [setup.py:169-180]()

Windows is not officially supported.

Sources: [setup.py:149-182]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MPC_Controller/common/LegController.py](MPC_Controller/common/LegController.py)
- [MPC_Controller/robot_runner/RobotRunnerFSM.py](MPC_Controller/robot_runner/RobotRunnerFSM.py)
- [MPC_Controller/robot_runner/RobotRunnerMin.py](MPC_Controller/robot_runner/RobotRunnerMin.py)
- [MPC_Controller/robot_runner/RobotRunnerPolicy.py](MPC_Controller/robot_runner/RobotRunnerPolicy.py)
- [README.md](README.md)
- [RL_Environment/sim_utils.py](RL_Environment/sim_utils.py)
- [RL_MPC_Locomotion.py](RL_MPC_Locomotion.py)
- [test/MPC_terrain_show.py](test/MPC_terrain_show.py)
- [test/simulator_test.py](test/simulator_test.py)

</details>



This guide provides step-by-step instructions for running your first quadruped robot simulation using the RL-MPC Locomotion framework. It covers basic simulation setup, controller modes, gamepad controls, and how to use pretrained policies. For detailed information about the system architecture, see [System Architecture](#2).

## Basic Simulation Setup

To quickly get started with the RL-MPC Locomotion framework, follow these steps to run a basic simulation with the Model Predictive Control (MPC) system.

### Running Your First Simulation

1. After installing the dependencies (see [Installation](#1.1)), run the MPC controller on an Aliengo robot:

```bash
python RL_MPC_Locomotion.py --robot=Aliengo
```

This command launches a simulation with the default Finite State Machine (FSM) controller. You can also use other supported robot types: `Go1` and `A1`.

Sources: [README.md:44-48](), [RL_MPC_Locomotion.py:13-22]()

### Controller Modes

The framework offers three different controller modes:

```bash
python RL_MPC_Locomotion.py --robot=Aliengo --mode=<mode>
```

Where `<mode>` can be one of:

- `Fsm` (default): Full Finite State Machine controller with recovery and locomotion states
- `Min`: Minimal MPC controller without FSM state management
- `Policy`: Uses a trained neural network policy to dynamically predict MPC weights

Sources: [README.md:44-48](), [RL_MPC_Locomotion.py:61-71]()

## Simulation Control Flow

Below is a diagram showing the basic control flow when running a simulation:

```mermaid
flowchart TD
    UserInput["Command Line Arguments"] --> Main["RL_MPC_Locomotion.py"]
    Main --> |"Creates"| SimSetup["Simulation Setup"]
    SimSetup --> |"Initializes"| Envs["Environment & Robot"]
    
    Main --> |"Creates"| Controller["Robot Controller"]
    Controller --> |"Based on mode parameter"| ControllerType
    
    subgraph ControllerType["Controller Types"]
        FSM["RobotRunnerFSM"]
        Min["RobotRunnerMin"]
        Policy["RobotRunnerPolicy"]
    end
    
    Envs --> SimLoop["Simulation Loop"]
    ControllerType --> SimLoop
    
    subgraph SimLoop["Main Simulation Loop"]
        Step["Step Physics"]
        Fetch["Fetch Results"]
        GetCommands["Get Commands"]
        RunControllers["Run Controllers"]
        ApplyTorques["Apply Joint Torques"]
        RenderViewer["Render Viewer"]
    end
    
    GamepadInput["Gamepad Input"] --> |"If enabled"| GetCommands
```

Sources: [RL_MPC_Locomotion.py:31-133](), [MPC_Controller/robot_runner/RobotRunnerFSM.py:13-70](), [MPC_Controller/robot_runner/RobotRunnerMin.py:14-76](), [MPC_Controller/robot_runner/RobotRunnerPolicy.py:19-97]()

## Using Gamepad Control

By default, the simulation expects a gamepad for control input. If you don't have a gamepad, add the `--disable-gamepad` flag:

```bash
python RL_MPC_Locomotion.py --robot=Aliengo --disable-gamepad
```

### Gamepad Controls

When using a gamepad (Xbox-like controller), the following controls are available:

```mermaid
graph TD
    subgraph "Gamepad Controls"
        LStick["Left Stick"] --> |"Forward/backward\nLeft/right"| RobotMovement["Robot Movement"]
        RStick["Right Stick"] --> |"Turn left/right"| RobotRotation["Robot Rotation"]
        LB["LB Button"] --> |"Switch between\nTrot, Walk, Bound"| GaitSwitch["Gait Type Switch"]
        RB["RB Button"] --> |"Switch between\nLocomotion, Recovery Stand"| FSMSwitch["FSM State Switch"]
    end
```

Sources: [README.md:50-57](), [RL_MPC_Locomotion.py:86-93]()

## Controller Architecture

The following diagram shows the structure of the controller system and how data flows through it:

```mermaid
flowchart TD
    subgraph "User Input"
        Commands["Commands from Gamepad\nor Disabled"]
    end
    
    subgraph "Robot Runner"
        Runner["RobotRunner (FSM, Min, or Policy)"]
        StateEstimator["StateEstimator"]
        LegController["LegController"]
        DesiredCommand["DesiredStateCommand"]
    end
    
    subgraph "Controllers"
        FSM_Control["ControlFSM (in FSM mode)"]
        MPC_Direct["ConvexMPCLocomotion (in Min mode)"]
        Policy["WeightPolicy (in Policy mode)"]
    end
    
    Commands --> |"Updates commands"| Runner
    Runner --> |"Updates"| StateEstimator
    Runner --> |"Zero commands"| LegController
    Runner --> |"Update command"| DesiredCommand
    
    StateEstimator --> |"Provides state data"| FSM_Control
    StateEstimator --> |"Provides state data"| MPC_Direct
    StateEstimator --> |"Provides state data"| Policy
    
    FSM_Control --> |"Sets commands"| LegController
    MPC_Direct --> |"Sets commands"| LegController
    Policy --> |"Provides weights"| FSM_Control
    
    LegController --> |"Calculates torques"| JointTorques["Joint Torques"]
```

Sources: [MPC_Controller/robot_runner/RobotRunnerFSM.py:46-70](), [MPC_Controller/robot_runner/RobotRunnerMin.py:54-76](), [MPC_Controller/robot_runner/RobotRunnerPolicy.py:62-97](), [MPC_Controller/common/LegController.py:108-132]()

## Using Trained Policies

To run a simulation with a pretrained policy that dynamically predicts MPC weights:

1. First, make sure to set `bridge_MPC_to_RL` to `False` in `MPC_Controller/Parameters.py`
2. Run the simulation with the Policy mode:

```bash
python RL_MPC_Locomotion.py --robot=Aliengo --mode=Policy --checkpoint=path/to/checkpoint
```

If no checkpoint is specified, it will load the latest run for the specified robot type.

Sources: [README.md:74-80](), [RL_MPC_Locomotion.py:69-71](), [MPC_Controller/robot_runner/RobotRunnerPolicy.py:19-47]()

## Training a New Policy

To train a new policy:

1. Navigate to the RL environment directory:
```bash
cd RL_Environment
```

2. Train a new policy:
```bash
python train.py task=Aliengo headless=False
```

3. During training:
   - Press the `v` key to disable viewer updates (and again to resume)
   - Set `headless=True` to train without rendering for faster training
   - Run `tensorboard --logdir runs` to visualize training progress

4. To load and test a trained checkpoint:
```bash
python train.py task=Aliengo checkpoint=runs/Aliengo/nn/Aliengo.pth test=True num_envs=4
```

Set `test=False` to continue training from this checkpoint.

Sources: [README.md:58-72]()

## Adding Terrains

To test robot performance on different terrains, you can modify the simulation setup. The default simulation includes a flat ground, but you can add different terrain types:

```python
# Add a flat ground
add_ground(gym, sim)

# Add a slope
add_terrain(gym, sim, "slope")

# Add stairs
add_terrain(gym, sim, "stair", 3.95, True)

# Add random uneven terrain
add_random_uniform_terrain(gym, sim)
```

Sources: [RL_MPC_Locomotion.py:35-40](), [test/MPC_terrain_show.py:22-25](), [RL_Environment/sim_utils.py:136-240]()

## Troubleshooting

If you encounter issues with the simulation:

1. **Gamepad not recognized**: Make sure your gamepad is connected before starting the simulation. If you don't have a gamepad, use the `--disable-gamepad` flag.

2. **Robot falling over**: The FSM includes a recovery state. If using a gamepad, press `RB` to switch to Recovery Stand mode, then back to Locomotion once the robot is stable.

3. **Simulation performance**: Adjust the `--render-fps` parameter to change the rendering frame rate (default is 30 FPS). This doesn't affect the physics simulation but can improve performance on slower machines.

4. **Visualization**: You can adjust the camera position by modifying the `cam_pos` parameter in the code if needed.

Sources: [RL_MPC_Locomotion.py:18-20](), [RL_MPC_Locomotion.py:77-79]()

---

# Page: System Architecture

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

# Page: Hierarchical Control Framework

# Hierarchical Control Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MPC_Controller/FSM_states/FSM_State_Locomotion.py](MPC_Controller/FSM_states/FSM_State_Locomotion.py)
- [MPC_Controller/Parameters.py](MPC_Controller/Parameters.py)
- [MPC_Controller/common/LegController.py](MPC_Controller/common/LegController.py)
- [MPC_Controller/common/Quadruped.py](MPC_Controller/common/Quadruped.py)
- [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py](MPC_Controller/convex_MPC/ConvexMPCLocomotion.py)
- [MPC_Controller/math_utils/orientation_tools.py](MPC_Controller/math_utils/orientation_tools.py)
- [MPC_Controller/robot_runner/__init__.py](MPC_Controller/robot_runner/__init__.py)
- [MPC_Controller/utils.py](MPC_Controller/utils.py)
- [README.md](README.md)
- [RL_Environment/WeightPolicy.py](RL_Environment/WeightPolicy.py)
- [RL_Environment/tasks/base/vec_task.py](RL_Environment/tasks/base/vec_task.py)
- [RL_Environment/tasks/legged_config_ppo.py](RL_Environment/tasks/legged_config_ppo.py)
- [RL_Environment/train.py](RL_Environment/train.py)
- [RL_Environment/utils/rsl_rl_utils.py](RL_Environment/utils/rsl_rl_utils.py)
- [RL_MPC_Locomotion.py](RL_MPC_Locomotion.py)

</details>



The Hierarchical Control Framework is the core architecture that enables effective quadruped locomotion by combining a high-level Reinforcement Learning (RL) policy with a low-level Model Predictive Control (MPC) system. This page explains how these two control layers are organized and interact with each other to achieve robust locomotion control.

For information about the data flow through the system, see [Data Flow](#2.2). For details on the MPC controller implementation specifically, see [MPC Controller](#3).

## Overview of the Hierarchical Approach

The control framework separates locomotion control into two hierarchical levels:

1. **High-level Policy (RL)**: A neural network trained through reinforcement learning that outputs optimal MPC parameters
2. **Low-level Controller (MPC)**: A convex model predictive controller that computes optimal contact forces and joint torques

This hierarchical design leverages the complementary strengths of data-driven RL and model-based control to achieve efficient and robust quadruped locomotion.

```mermaid
flowchart TD
    subgraph "High-Level Control"
        RL["Reinforcement Learning Policy"] --> |"Generates weights"| Weights["MPC Weight Parameters"]
    end

    subgraph "Low-Level Control"
        MPC["Model Predictive Controller"] --> |"Generates"| Forces["Contact Forces"]
        Forces --> |"Converted to"| Torques["Joint Torques"]
        FSM["Finite State Machine"] --> |"Manages state"| MPC
    end

    subgraph "Robot Hardware/Simulation"
        Torques --> Robot["Quadruped Robot"]
        Robot --> |"State feedback"| StateEstimator["State Estimator"]
        StateEstimator --> MPC
        StateEstimator --> RL
    end

    Weights --> MPC
    UserCommand["User Commands"] --> MPC
```

Sources:
- [README.md:2-4]()
- [RL_MPC_Locomotion.py:62-74]()
- [MPC_Controller/FSM_states/FSM_State_Locomotion.py:17-29]()

## High-Level Control: RL Policy

The high-level component is a neural network policy trained using Proximal Policy Optimization (PPO). This policy takes observations about the robot's state and outputs a set of weight parameters that tune the MPC controller's objective function.

### Policy Architecture

The RL policy is implemented in the `WeightPolicy` class, which loads a pre-trained neural network model:

```mermaid
classDiagram
    class WeightPolicy {
        +actor_critic: ActorCritic
        +policy: Function
        +step(): numpy.ndarray
        +compute_observations(dof_states, se_result, commands, actions)
    }

    class ActorCritic {
        +act_inference(obs): torch.Tensor
    }

    WeightPolicy --> ActorCritic: Uses
```

Sources:
- [RL_Environment/WeightPolicy.py:33-67]()
- [RL_Environment/WeightPolicy.py:94-123]()

### Weight Parameter Generation

The RL policy transforms robot observations into MPC weight parameters through the following steps:

1. The policy receives observations including:
   - Base linear and angular velocities
   - Projected gravity vector
   - User commands
   - Joint positions and velocities

2. It then outputs 12 weight parameters that are scaled according to `Parameters.MPC_param_scale` and `Parameters.MPC_param_const`:

```mermaid
flowchart LR
    Obs["Observations\n(48-dim vector)"] --> NN["Neural Network Policy"]
    NN --> RawWeights["Raw weights\n(-1 to 1 range)"]
    RawWeights --> Scaling["Scaling & Offset\nMPC_param_scale/const"]
    Scaling --> MPCWeights["MPC Weights\n(12-dim vector)"]
```

Sources:
- [RL_Environment/WeightPolicy.py:125-145]()
- [RL_Environment/WeightPolicy.py:94-123]()
- [MPC_Controller/Parameters.py:23-33]()

## Low-Level Control: MPC

The low-level component uses a Convex Model Predictive Controller that optimizes ground reaction forces over a short time horizon to achieve desired robot motions.

### MPC Controller Structure

The MPC controller is implemented in the `ConvexMPCLocomotion` class, which:
- Generates optimal contact forces using a convex optimization solver
- Manages different gaits (trotting, bounding, walking, etc.)
- Creates smooth foot swing trajectories

```mermaid
classDiagram
    class ConvexMPCLocomotion {
        +horizonLength: int
        +footSwingTrajectories: List[FootSwingTrajectory]
        +gait types: OffsetDurationGait
        +initialize(data)
        +run(data)
        +solveDenseMPC(mpcTable, data)
    }

    class OffsetDurationGait {
        +getContactState(): List
        +getSwingState(): List
        +getMpcTable(): List
    }

    class FootSwingTrajectory {
        +setHeight(height)
        +setInitialPosition(pos)
        +setFinalPosition(pos)
        +computeSwingTrajectoryBezier()
    }

    ConvexMPCLocomotion --> OffsetDurationGait: Uses
    ConvexMPCLocomotion --> FootSwingTrajectory: Uses
```

Sources:
- [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:24-88]()
- [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:171-185]()

### Integration with OSQP Solver

The MPC controller uses a C++-based OSQP solver for the quadratic programming optimization:

```mermaid
flowchart TD
    subgraph "ConvexMPCLocomotion"
        init["initialize()\nSetup solver with robot parameters"] --> solve["solveDenseMPC()\nCalls the optimizer"]
    end
    
    subgraph "OSQP Solver"
        compute["compute_contact_forces()\nQuadratic programming solver"]
    end
    
    solve --> |"Calls"| compute
    compute --> |"Returns"| GRF["Ground Reaction Forces"]
    GRF --> |"Applied to"| LegController["Leg Controller"]
```

Sources:
- [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:89-108]()
- [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:128-186]()

## Integration Between Layers

### Weight Transfer from RL to MPC

The key integration point is how weights from the RL policy are transferred to the MPC controller:

```mermaid
flowchart LR
    subgraph "RL Environment"
        Policy["Weight Policy"] --> |"Generates"| Weights["MPC Weights\n[rpy, xyz, angular_vel, lin_vel]"]
    end
    
    subgraph "MPC Controller"
        DesiredState["Desired State Command"] --> MPC["ConvexMPCLocomotion"]
        Weights --> |"Applied to"| MPC
        MPC --> |"Optimizes"| QP["OSQP Solver"]
        QP --> |"Returns"| Forces["Contact Forces"]
    end
```

Sources:
- [RL_Environment/WeightPolicy.py:110-123]()
- [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:133-135]()

### Data Flow in RobotRunnerPolicy

The `RobotRunnerPolicy` class serves as the bridge between the RL policy and the MPC controller:

```mermaid
sequenceDiagram
    participant RL as WeightPolicy
    participant Runner as RobotRunnerPolicy
    participant MPC as ConvexMPCLocomotion
    participant Robot as Quadruped Robot
    
    Runner->>RL: compute_observations(state data)
    RL->>RL: process observations
    RL->>Runner: MPC weight parameters
    Runner->>MPC: Set MPC weights
    MPC->>MPC: solveDenseMPC()
    MPC->>Robot: Apply optimal forces/torques
    Robot->>Runner: New state data
```

Sources:
- [RL_MPC_Locomotion.py:69]()
- [RL_MPC_Locomotion.py:97-101]()

## Finite State Machine Integration

The hierarchical control framework incorporates a Finite State Machine (FSM) to manage different behavioral states of the robot.

### FSM States

```mermaid
stateDiagram-v2
    [*] --> PASSIVE: Initial State
    
    PASSIVE --> RECOVERY_STAND: control_mode = RECOVERY_STAND
    RECOVERY_STAND --> PASSIVE: control_mode = PASSIVE
    RECOVERY_STAND --> LOCOMOTION: control_mode = LOCOMOTION
    LOCOMOTION --> RECOVERY_STAND: Safety check fails
    LOCOMOTION --> PASSIVE: control_mode = PASSIVE
    
    LOCOMOTION: Uses ConvexMPCLocomotion
    RECOVERY_STAND: Robot stabilizes posture
    PASSIVE: No active control
```

Sources:
- [MPC_Controller/FSM_states/FSM_State_Locomotion.py:54-84]()
- [MPC_Controller/utils.py:26-30]()

### FSM in the Control Hierarchy

The FSM sits between the high-level policy and the low-level controllers, selecting which controller to activate based on the current state:

```mermaid
flowchart TD
    subgraph "State Management"
        FSM["Control FSM"] --> |"Current state"| StateSelect["State Selection"]
        StateSelect --> Passive["Passive State"]
        StateSelect --> Recovery["Recovery Stand State"]
        StateSelect --> Locomotion["Locomotion State"]
    end
    
    subgraph "Controllers"
        Locomotion --> |"Activates"| MPC["ConvexMPCLocomotion"]
        Recovery --> |"Activates"| StandController["Stand Controller"]
        Passive --> |"Zero torques"| NoControl["No Control"]
    end
    
    subgraph "Command Sources"
        RL["RL Policy"] --> |"Weights if in\npolicy mode"| MPC
        User["User Commands"] --> FSM
    end
```

Sources:
- [MPC_Controller/FSM_states/FSM_State_Locomotion.py:11-29]()
- [MPC_Controller/FSM_states/FSM_State_Locomotion.py:138-139]()
- [MPC_Controller/Parameters.py:35-42]()

## MPC Controller Integration with Leg Control

The MPC controller outputs optimal contact forces that are converted to joint torques through the leg controller:

```mermaid
flowchart TD
    MPC["ConvexMPCLocomotion"] --> |"Desired foot positions\nand contact forces"| LegController["LegController"]
    
    subgraph "Leg Controller"
        LegController --> |"Converts to"| JointTorques["Joint Torques"]
        Kinematics["Jacobian Calculations"] --> LegController
    end
    
    JointTorques --> |"Applied to"| Robot["Robot Joints"]
    Robot --> |"Joint states"| StateEstimator["State Estimator"]
    StateEstimator --> MPC
```

Sources:
- [MPC_Controller/common/LegController.py:117-132]()
- [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:342-374]()

## Usage Modes

The hierarchical control framework can operate in three main modes:

| Mode | Description | Implementation |
|------|-------------|----------------|
| FSM | Standard mode with full FSM support | `RobotRunnerFSM` |
| MIN | Minimal MPC controller without FSM | `RobotRunnerMin` |
| POLICY | Uses RL policy to provide MPC weights | `RobotRunnerPolicy` |

Sources:
- [RL_MPC_Locomotion.py:63-69]()
- [MPC_Controller/utils.py:12-15]()

## Training the RL Policy

The training process for the high-level RL policy uses Isaac Gym for parallel simulation:

```mermaid
flowchart LR
    subgraph "Training Setup"
        Config["Hydra Configuration"] --> |"Configures"| PPORunner["OnPolicyRunner (PPO)"]
        PPORunner --> |"Trains"| Policy["RL Policy"]
    end
    
    subgraph "Environment"
        SimEnv["Isaac Gym Environment"] --> |"Provides"| States["Robot States"]
        States --> PPORunner
        PPORunner --> |"Actions\n(MPC Weights)"| SimEnv
    end
    
    Policy --> |"Saved checkpoint"| Deployment["Deployment in\nRobotRunnerPolicy"]
```

Sources:
- [RL_Environment/train.py:46-61]()
- [RL_Environment/train.py:80-83]()
- [RL_Environment/tasks/legged_config_ppo.py:2-40]()

## Benefits of the Hierarchical Approach

The hierarchical control framework offers several advantages:

1. **Combines learning and model-based control**: Leverages data-driven adaptation while maintaining model-based stability
2. **Fast real-time performance**: MPC optimization runs efficiently for real-time control
3. **Interpretable intermediate variables**: Weight parameters have physical meaning, unlike end-to-end approaches
4. **Safety guarantees**: FSM provides safety checks and failure recovery mechanisms
5. **Flexibility**: Can run with fixed weights or learned policy-generated weights

Sources:
- [README.md:2-4]()
- [MPC_Controller/Parameters.py:35-42]()
- [MPC_Controller/FSM_states/FSM_State_Locomotion.py:104-136]()

---

# Page: Data Flow

# Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MPC_Controller/FSM_states/FSM_State_Locomotion.py](MPC_Controller/FSM_states/FSM_State_Locomotion.py)
- [MPC_Controller/Parameters.py](MPC_Controller/Parameters.py)
- [MPC_Controller/common/LegController.py](MPC_Controller/common/LegController.py)
- [MPC_Controller/common/Quadruped.py](MPC_Controller/common/Quadruped.py)
- [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py](MPC_Controller/convex_MPC/ConvexMPCLocomotion.py)
- [MPC_Controller/math_utils/orientation_tools.py](MPC_Controller/math_utils/orientation_tools.py)
- [MPC_Controller/robot_runner/RobotRunnerFSM.py](MPC_Controller/robot_runner/RobotRunnerFSM.py)
- [MPC_Controller/robot_runner/RobotRunnerMin.py](MPC_Controller/robot_runner/RobotRunnerMin.py)
- [MPC_Controller/robot_runner/RobotRunnerPolicy.py](MPC_Controller/robot_runner/RobotRunnerPolicy.py)
- [MPC_Controller/utils.py](MPC_Controller/utils.py)
- [README.md](README.md)
- [RL_Environment/sim_utils.py](RL_Environment/sim_utils.py)
- [RL_MPC_Locomotion.py](RL_MPC_Locomotion.py)
- [test/MPC_terrain_show.py](test/MPC_terrain_show.py)
- [test/simulator_test.py](test/simulator_test.py)

</details>



This document describes how data flows through the RL-MPC locomotion control system, from user inputs and sensor data to the final joint torques that control the robot. It covers the pathways of information between major system components and the transformation of data at each stage of the control pipeline.

For information about the overall hierarchical control framework, see [Hierarchical Control Framework](#2.1).

## Overview

The RL-MPC locomotion system processes data through a hierarchical control framework, transforming high-level commands and sensor data into precise joint torques for quadruped locomotion. Data flows from input sources through state estimation, a finite state machine (FSM), model predictive control (MPC), and finally to the leg controller.

```mermaid
flowchart TD
    subgraph "Input Sources"
        UserInput["User Commands"]
        Sensors["Robot Sensors"]
        Policy["RL Policy (Optional)"]
    end

    subgraph "State Processing"
        StateEstimator["StateEstimator"]
        DesiredCommand["DesiredStateCommand"]
    end

    subgraph "Control Logic"
        FSM["Control FSM"]
        MPC["ConvexMPCLocomotion"]
    end

    subgraph "Output Generation"
        LegController["LegController"]
        Robot["Robot Actuators"]
    end

    UserInput --> DesiredCommand
    Sensors --> StateEstimator
    Policy --> MPC

    StateEstimator --> FSM
    StateEstimator --> MPC
    DesiredCommand --> FSM
    DesiredCommand --> MPC

    FSM --> MPC
    MPC --> LegController
    LegController --> Robot
```

Sources: [RL_MPC_Locomotion.py:30-132](), [MPC_Controller/Parameters.py:1-49](), [README.md:1-123]()

## Input Data Sources

### User Commands

User commands are processed through either gamepad inputs or automated command sequences:

1. **Gamepad Input**: Provides velocity commands (x, y directions and yaw rotation) and mode selections (gait type, FSM state).

2. **Automated Commands**: Can be generated programmatically or through a preset sequence for testing.

The raw input data is converted to command vectors used by the control system.

```mermaid
flowchart LR
    subgraph "Gamepad Input Processing"
        GamepadPhysical["Physical Gamepad"]
        GamepadReader["GamepadReader"]
        Commands["Command Vector\n[x_vel, y_vel, yaw_rate]"]
        GaitSelection["Gait Selection\n(Trot, Walk, Bound)"]
        ModeSelection["Mode Selection\n(Locomotion, Recovery)"]
    end

    GamepadPhysical --> GamepadReader
    GamepadReader --> Commands
    GamepadReader --> GaitSelection
    GamepadReader --> ModeSelection

    Commands --> DesiredStateCommand
    GaitSelection --> Parameters
    ModeSelection --> Parameters
```

Sources: [RL_MPC_Locomotion.py:28-29](), [RL_MPC_Locomotion.py:87-105](), [RL_Environment/gamepad_reader.py]()

### Robot State Data

The state data comes from the Isaac Gym simulator (in the real world, this would come from robot sensors):

1. **DOF States**: Joint positions and velocities for all 12 joints (3 per leg)
2. **Body States**: Position, orientation, linear and angular velocities of the robot's body

```mermaid
flowchart LR
    subgraph "Simulator State Data"
        IsaacGym["Isaac Gym Simulator"]
        DOFStates["DOF States\n- Joint Positions\n- Joint Velocities"]
        BodyStates["Body States\n- Position\n- Orientation\n- Linear Velocity\n- Angular Velocity"]
    end

    IsaacGym --> DOFStates
    IsaacGym --> BodyStates
    
    DOFStates --> LegController
    BodyStates --> StateEstimator
```

Sources: [RL_MPC_Locomotion.py:97-100](), [MPC_Controller/common/LegController.py:89-107](), [MPC_Controller/common/StateEstimator.py]()

### RL Policy Weights (Optional)

When using the policy mode, a trained reinforcement learning policy provides optimized weights for the MPC controller:

```mermaid
flowchart TD
    subgraph "Policy Mode"
        PolicyCheckpoint["Trained Policy Checkpoint"]
        WeightPolicy["WeightPolicy Class"]
        MPCWeights["MPC Weights Vector\n[12 Parameters]"]
    end

    PolicyCheckpoint --> WeightPolicy
    WeightPolicy --> MPCWeights
    MPCWeights --> MPC["ConvexMPCLocomotion"]
```

Sources: [RL_MPC_Locomotion.py:69](), [MPC_Controller/robot_runner/RobotRunnerPolicy.py:44-47](), [MPC_Controller/robot_runner/RobotRunnerPolicy.py:76-90]()

## Data Processing Flow

### State Estimation Pipeline

The `StateEstimator` processes raw body state data into a coherent robot state representation:

```mermaid
flowchart LR
    subgraph "State Estimation Process"
        BodyStates["Raw Body States"]
        FootPositions["Foot Positions"]
        
        Position["Robot Position"]
        Orientation["Orientation (RPY)"]
        Velocity["Linear Velocity"]
        AngularVelocity["Angular Velocity"]
        ContactState["Foot Contact States"]
        GroundNormal["Ground Normal Vector"]
        
        StateEstimatorResult["StateEstimatorResult"]
    end
    
    BodyStates --> Position
    BodyStates --> Orientation
    BodyStates --> Velocity
    BodyStates --> AngularVelocity
    FootPositions --> GroundNormal
    FootPositions --> ContactState
    
    Position --> StateEstimatorResult
    Orientation --> StateEstimatorResult
    Velocity --> StateEstimatorResult
    AngularVelocity --> StateEstimatorResult
    GroundNormal --> StateEstimatorResult
    ContactState --> StateEstimatorResult
```

Sources: [MPC_Controller/common/StateEstimator.py](), [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:265-268]()

### Command Processing

The `DesiredStateCommand` class transforms user inputs into target states for the control system:

```mermaid
flowchart LR
    subgraph "Command Processing"
        UserCmd["User Command Vector"]
        PolicyWeights["Policy Weights (Optional)"]
        
        DesiredCommand["DesiredStateCommand"]
        
        VelocityCmd["Velocity Commands"]
        MpcWeights["MPC Weights"]
    end
    
    UserCmd --> DesiredCommand
    PolicyWeights --> DesiredCommand
    
    DesiredCommand --> VelocityCmd
    DesiredCommand --> MpcWeights
```

Sources: [MPC_Controller/common/DesiredStateCommand.py](), [MPC_Controller/robot_runner/RobotRunnerFSM.py:51-52](), [MPC_Controller/robot_runner/RobotRunnerPolicy.py:89]()

## Control Logic Flow

### Finite State Machine

The Control FSM manages transitions between different robot states and delegates control to the appropriate state handler:

```mermaid
stateDiagram-v2
    [*] --> PASSIVE
    
    PASSIVE --> RECOVERY_STAND: control_mode=RECOVERY_STAND
    RECOVERY_STAND --> PASSIVE: control_mode=PASSIVE
    RECOVERY_STAND --> LOCOMOTION: control_mode=LOCOMOTION
    LOCOMOTION --> PASSIVE: control_mode=PASSIVE
    LOCOMOTION --> RECOVERY_STAND: Unsafe Condition
    
    note right of LOCOMOTION
        Data passed to ConvexMPCLocomotion
        when in this state
    end
```

Sources: [MPC_Controller/FSM_states/ControlFSM.py](), [MPC_Controller/FSM_states/FSM_State_Locomotion.py:61-104]()

### MPC Controller Data Flow

The core of the locomotion control happens in the `ConvexMPCLocomotion` class:

```mermaid
flowchart TD
    subgraph "ConvexMPCLocomotion Data Flow"
        StateData["State Estimator Data"]
        CommandData["Desired Command Data"]
        Gait["Gait Pattern\n(trotting, walking, etc.)"]
        
        SwingTrajectory["FootSwingTrajectory"]
        MPCSolver["MPC OSQP Solver"]
        
        ContactForces["Optimal Contact Forces"]
        FootPositions["Desired Foot Positions"]
    end
    
    StateData --> MPCSolver
    CommandData --> MPCSolver
    Gait --> MPCSolver
    
    MPCSolver --> ContactForces
    StateData --> SwingTrajectory
    CommandData --> SwingTrajectory
    Gait --> SwingTrajectory
    
    SwingTrajectory --> FootPositions
    
    ContactForces --> LegController
    FootPositions --> LegController
```

Sources: [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:128-215](), [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:271-374]()

## Output Generation

### Leg Controller

The `LegController` transforms high-level commands (foot positions and forces) into joint torques:

```mermaid
flowchart TD
    subgraph "Leg Controller Data Flow"
        FootPosition["Desired Foot Position"]
        FootVelocity["Desired Foot Velocity"]
        FootForce["Feed-Forward Force"]
        
        JointState["Current Joint State\n(q, qd)"]
        Jacobian["Leg Jacobian"]
        
        CartesianPD["Cartesian PD Control"]
        JointPD["Joint PD Control"]
        
        JointTorque["Joint Torques"]
    end
    
    FootPosition --> CartesianPD
    FootVelocity --> CartesianPD
    FootForce --> JointTorque
    
    JointState --> Jacobian
    Jacobian --> CartesianPD
    CartesianPD --> JointTorque
    
    JointState --> JointPD
    JointPD --> JointTorque
```

Sources: [MPC_Controller/common/LegController.py:108-132]()

## Complete Data Flow

The following diagram shows the complete end-to-end data flow through the system:

```mermaid
flowchart TD
    subgraph "Inputs"
        GamepadInput["Gamepad Input"]
        SimulatorState["Isaac Gym State"]
        Policy["RL Policy (optional)"]
    end
    
    subgraph "Robot Runner"
        RobotRunner["RobotRunner\n(FSM, Min, or Policy)"]
    end
    
    subgraph "State Processing"
        StateEstimator["StateEstimator"]
        DesiredStateCommand["DesiredStateCommand"]
    end
    
    subgraph "Control System"
        ControlFSM["ControlFSM"]
        FSMLocomotion["FSM_State_Locomotion"]
        ConvexMPC["ConvexMPCLocomotion"]
        MPCSolver["MPC OSQP Solver"]
        FootSwing["FootSwingTrajectory"]
    end
    
    subgraph "Output Generation"
        LegController["LegController"]
        JointTorques["Joint Torques"]
    end
    
    GamepadInput --> RobotRunner
    SimulatorState --> RobotRunner
    Policy --> RobotRunner
    
    RobotRunner --> StateEstimator
    RobotRunner --> DesiredStateCommand
    
    SimulatorState --> StateEstimator
    GamepadInput --> DesiredStateCommand
    Policy --> DesiredStateCommand
    
    StateEstimator --> ControlFSM
    DesiredStateCommand --> ControlFSM
    
    ControlFSM --> FSMLocomotion
    FSMLocomotion --> ConvexMPC
    
    StateEstimator --> ConvexMPC
    DesiredStateCommand --> ConvexMPC
    
    ConvexMPC --> MPCSolver
    ConvexMPC --> FootSwing
    
    MPCSolver --> ConvexMPC
    FootSwing --> ConvexMPC
    
    ConvexMPC --> LegController
    LegController --> JointTorques
    
    JointTorques --> SimulatorState
```

Sources: [RL_MPC_Locomotion.py:30-132](), [MPC_Controller/robot_runner/RobotRunnerFSM.py:46-70](), [MPC_Controller/robot_runner/RobotRunnerPolicy.py:62-97](), [MPC_Controller/robot_runner/RobotRunnerMin.py:54-75](), [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:222-374]()

## Data Flow During MPC Optimization

The Model Predictive Control optimization process is a critical component. Here's a more detailed look at the data flow during the MPC computation:

```mermaid
flowchart TD
    subgraph "MPC Optimization Data Flow"
        RobotState["Robot State\n- Position\n- Orientation\n- Velocity\n- Angular Velocity"]
        
        DesiredState["Desired State\n- Target Position\n- Target Velocity\n- Target Orientation"]
        
        GaitTable["Gait Contact Table\n[Contact States for Horizon]"]
        
        Weights["MPC Weights\n- State Error Costs\n- Control Costs"]
        
        FootPositions["Foot Positions\n(Base Frame)"]
        
        FrictionCoeffs["Friction Coefficients"]
        
        MPCSolver["MPC OSQP Solver"]
        
        ContactForces["Optimal Contact Forces"]
    end
    
    RobotState --> MPCSolver
    DesiredState --> MPCSolver
    GaitTable --> MPCSolver
    Weights --> MPCSolver
    FootPositions --> MPCSolver
    FrictionCoeffs --> MPCSolver
    
    MPCSolver --> ContactForces
```

Sources: [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:171-187]()

## Runtime Systems Integration

During runtime, the system components interact in a cycle as shown below:

```mermaid
sequenceDiagram
    participant Main as RL_MPC_Locomotion
    participant Robot as RobotRunner
    participant FSM as ControlFSM
    participant MPC as ConvexMPCLocomotion
    participant Leg as LegController
    participant Sim as Isaac Gym
    
    Main->>Sim: Step simulation
    Sim-->>Main: Update states
    
    Main->>Main: Process gamepad input
    Main->>Robot: run(dof_states, body_states, commands)
    
    Robot->>Leg: updateData(dof_states)
    Robot->>Robot: Update state estimator
    Robot->>Robot: Update desired command
    
    alt Policy Mode
        Robot->>Robot: Compute policy weights
    end
    
    Robot->>FSM: runFSM()
    
    alt State is LOCOMOTION
        FSM->>MPC: run(data)
        MPC->>MPC: Update gait and footswing
        MPC->>MPC: Solve MPC optimization
        MPC->>Leg: Set commands
    end
    
    Robot->>Leg: updateCommand()
    Leg-->>Robot: Return joint torques
    Robot-->>Main: Return joint torques
    Main->>Sim: Apply joint torques
    
    Main->>Sim: Render frame
```

Sources: [RL_MPC_Locomotion.py:81-122](), [MPC_Controller/robot_runner/RobotRunnerFSM.py:46-70]()

## Data Structures

The main data structures that flow through the system include:

| Data Structure | Description | Key Fields |
|----------------|-------------|------------|
| `StateEstimatorResult` | Contains the estimated robot state | Position, orientation (RPY), velocity, angular velocity, foot contact states |
| `DesiredStateCommand` | Contains the target state for the robot | Velocity commands, MPC weights |
| `LegControllerCommand` | Contains commands for each leg | Desired position, velocity, feed-forward force, PD gains |
| `LegControllerData` | Contains the current state of each leg | Joint positions, velocities, foot positions in base frame |
| `ControlFSMData` | Contains all data needed for the FSM | References to quadruped, state estimator, leg controller, and desired command |
| `FootSwingTrajectory` | Contains data for foot trajectory generation | Initial position, final position, swing height, phase |

Sources: [MPC_Controller/common/LegController.py:8-75](), [MPC_Controller/FSM_states/ControlFSMData.py](), [MPC_Controller/common/FootSwingTrajectory.py]()

## Summary

The data flow in the RL-MPC locomotion system follows a hierarchical pattern:

1. **Inputs**: Robot state data from sensors/simulator and user commands
2. **Processing**: State estimation and command processing
3. **Control Logic**: FSM state management and MPC optimization
4. **Output Generation**: Conversion of high-level commands to joint torques

This data flow enables the system to convert high-level locomotion commands into precise joint torques while maintaining balance and following the desired gait pattern. The RL policy (when used) enhances this process by providing optimized weights for the MPC controller.

---

# Page: MPC Controller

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

# Page: Convex MPC Locomotion

# Convex MPC Locomotion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MPC_Controller/FSM_states/FSM_State_Locomotion.py](MPC_Controller/FSM_states/FSM_State_Locomotion.py)
- [MPC_Controller/Parameters.py](MPC_Controller/Parameters.py)
- [MPC_Controller/common/FootSwingTrajectory.py](MPC_Controller/common/FootSwingTrajectory.py)
- [MPC_Controller/common/Quadruped.py](MPC_Controller/common/Quadruped.py)
- [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py](MPC_Controller/convex_MPC/ConvexMPCLocomotion.py)
- [MPC_Controller/convex_MPC/mpc_osqp.cc](MPC_Controller/convex_MPC/mpc_osqp.cc)
- [MPC_Controller/math_utils/orientation_tools.py](MPC_Controller/math_utils/orientation_tools.py)
- [MPC_Controller/utils.py](MPC_Controller/utils.py)

</details>



This document details the Convex Model Predictive Control (MPC) locomotion controller implementation in the RL-MPC Locomotion framework. The controller generates optimal contact forces and foot trajectories for quadruped robots to achieve stable and dynamic locomotion with various gaits. For information about the state machine that manages this controller, see [Control FSM](#4.1), and for details on specific gait implementations, see [Gait Management](#3.2).

## 1. System Overview

The Convex MPC Locomotion controller sits at the core of the locomotion control pipeline, activated when the robot's finite state machine is in the LOCOMOTION state. It translates high-level motion commands into joint torques by optimizing for contact forces that satisfy the robot's dynamics and physical constraints.

### MPC Control Architecture

```mermaid
flowchart TD
    subgraph "Control System"
        FSM_State_Locomotion["FSM_State_Locomotion"] --> |run| ConvexMPCLocomotion
        ConvexMPCLocomotion --> |compute_contact_forces| ConvexMpc["ConvexMpc C++ Solver"]
        ConvexMPCLocomotion --> |setIterations| OffsetDurationGait
        ConvexMPCLocomotion --> |computeSwingTrajectoryBezier| FootSwingTrajectory
        ConvexMPCLocomotion --> |commands| LegController["data._legController"]
    end
    
    StateEstimator["data._stateEstimator"] --> |"getResult(): position, vBody, rpyBody"| ConvexMPCLocomotion
    DesiredStateCommand["data._desiredStateCommand"] --> |"x_vel_cmd, y_vel_cmd, yaw_turn_rate"| ConvexMPCLocomotion
    Parameters["Parameters"] --> |"cmpc_gait, cmpc_alpha, flat_ground"| ConvexMPCLocomotion
    
    OffsetDurationGait --> |"getContactState(), getMpcTable()"| ConvexMPCLocomotion
    ConvexMpc --> |"predicted_contact_forces"| ConvexMPCLocomotion
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources: [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:24-88](), [MPC_Controller/FSM_states/FSM_State_Locomotion.py:11-22]()

## 2. Core Components

### 2.1 ConvexMPCLocomotion Class Structure

The `ConvexMPCLocomotion` class manages all aspects of the MPC-based locomotion control.

```mermaid
classDiagram
    class ConvexMPCLocomotion {
        -iterationsBetweenMPC: int
        -horizonLength: int = 10
        -dt: float
        -dtMPC: float
        -trotting: OffsetDurationGait
        -bounding: OffsetDurationGait
        -pronking: OffsetDurationGait
        -pacing: OffsetDurationGait
        -galloping: OffsetDurationGait
        -walking: OffsetDurationGait
        -trotRunning: OffsetDurationGait
        -iterationCounter: int
        -pFoot: np.ndarray
        -f_ff: np.ndarray
        -footSwingTrajectories: list[FootSwingTrajectory]
        -_cpp_mpc: mpc.ConvexMpc
        +initialize(data: ControlFSMData)
        +run(data: ControlFSMData)
        -__SetupCommand(data: ControlFSMData)
        -solveDenseMPC(mpcTable: list, data: ControlFSMData)
        -updateMPCIfNeeded(mpcTable: list, data: ControlFSMData)
    }
```

Sources: [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:24-378]()

### 2.2 MPC Solver Integration

The controller interfaces with a C++ MPC solver that formulates and solves the quadratic programming problem to find optimal contact forces.

```mermaid
sequenceDiagram
    participant ConvexMPCLoc as "ConvexMPCLocomotion"
    participant CPPSolver as "mpc.ConvexMpc (C++)"
    
    ConvexMPCLoc->>ConvexMPCLoc: initialize(data)
    ConvexMPCLoc->>CPPSolver: ConvexMpc(bodyMass, bodyInertia, NUM_LEGS, horizonLength, dtMPC, alpha, solver_type)
    
    Note over ConvexMPCLoc,CPPSolver: During MPC update
    
    ConvexMPCLoc->>ConvexMPCLoc: solveDenseMPC(mpcTable, data)
    ConvexMPCLoc->>CPPSolver: compute_contact_forces(mpc_weight, com_position, com_velocity, com_roll_pitch_yaw, gravity_projection_vec, com_angular_velocity, mpcTable, foot_positions, friction_coeffs, desired_com_position, desired_com_velocity, desired_com_roll_pitch_yaw, desired_com_angular_velocity)
    CPPSolver-->>ConvexMPCLoc: predicted_contact_forces
    ConvexMPCLoc->>ConvexMPCLoc: store forces in f_ff
```

Sources: [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:101-108](), [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:171-215](), [MPC_Controller/convex_MPC/mpc_osqp.cc:186-191](), [MPC_Controller/convex_MPC/mpc_osqp.cc:578-596]()

## 3. Controller Implementation

### 3.1 Initialization Process

The initialization process sets up the controller and creates the C++ solver instance.

```mermaid
flowchart TD
    FSM_Locomotion["FSM_State_Locomotion"] -->|"cMPC = ConvexMPCLocomotion(dt, iterations)"| Create["Create ConvexMPCLocomotion"]
    FSM_Locomotion -->|"cMPC.initialize(data)"| Initialize["Initialize Controller"]
    Initialize -->|"_cpp_mpc = mpc.ConvexMpc(...)"| CreateSolver["Create C++ Solver"]
    Initialize -->|"iterationCounter = 0"| ResetCounters["Reset Counters"]
    Initialize -->|"firstSwing = [True, True, True, True]"| ResetSwingFlags["Reset Swing Flags"]
```

Sources: [MPC_Controller/FSM_states/FSM_State_Locomotion.py:19-21](), [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:89-115]()

### 3.2 Gait Management

The controller supports multiple predefined gaits through the `OffsetDurationGait` class. Each gait defines the timing and sequence of foot movements.

| Gait Type | Offset Array | Duration Array | Description |
|-----------|--------------|----------------|-------------|
| Trotting | [0, 5, 5, 0] | [5, 5, 5, 5] | Diagonal legs move together |
| Bounding | [5, 5, 0, 0] | [4, 4, 4, 4] | Front and rear legs move together |
| Pronking | [0, 0, 0, 0] | [4, 4, 4, 4] | All legs move simultaneously |
| Pacing | [5, 0, 5, 0] | [5, 5, 5, 5] | Same-side legs move together |
| Galloping | [0, 2, 7, 9] | [4, 4, 4, 4] | Sequential leg movement (fast) |
| Walking | [0, 3, 5, 8] | [5, 5, 5, 5] | Sequential leg movement (stable) |
| Trot Running | [0, 5, 5, 0] | [4, 4, 4, 4] | Faster trot with shorter stance |

Sources: [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:29-56](), [MPC_Controller/utils.py:17-24](), [MPC_Controller/Parameters.py:16]()

### 3.3 Foot Trajectory Generation

For legs in swing phase, the controller generates smooth foot trajectories using Bezier curves through the `FootSwingTrajectory` class.

```mermaid
flowchart TD
    swingState["swingState > 0"] -->|"True (Foot in Swing)"| swingCalc["Calculate Swing Trajectory"]
    swingCalc -->|"setInitialPosition(pFoot)"| ftInit["Initialize Trajectory"]
    swingCalc -->|"setFinalPosition(Pf)"| ftFinal["Set Target Position"]
    swingCalc -->|"setHeight(bodyHeight/3)"| ftHeight["Set Swing Height"]
    ftInit --> bezier["computeSwingTrajectoryBezier(swingState, swingTime)"]
    ftFinal --> bezier
    ftHeight --> bezier
    bezier --> getPos["Get position and velocity"]
    getPos --> legCmd["Update leg controller commands"]
    legCmd -->|"commands[foot].pDes = pDesLeg"| setPos["Set Position Command"]
    legCmd -->|"commands[foot].vDes = vDesLeg"| setVel["Set Velocity Command"]
    legCmd -->|"commands[foot].kpCartesian = Kp"| setGains["Set Cartesian Gains"]
```

Sources: [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:286-311](), [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:334-350](), [MPC_Controller/common/FootSwingTrajectory.py:7-70]()

### 3.4 Control Loop Execution

During each control iteration, the following sequence is executed:

```mermaid
sequenceDiagram
    participant FSM as "FSM_State_Locomotion"
    participant CMPC as "ConvexMPCLocomotion"
    participant Gait as "OffsetDurationGait"
    participant Solver as "ConvexMpc"
    participant FootSwing as "FootSwingTrajectory"
    participant Leg as "LegController"
    
    FSM->>CMPC: run(data)
    CMPC->>CMPC: __SetupCommand(data)
    CMPC->>Gait: setIterations(iterationsBetweenMPC, iterationCounter)
    
    CMPC->>CMPC: Update foot_positions and pFoot
    CMPC->>Gait: getContactState(), getSwingState(), getMpcTable()
    
    opt (iterationCounter % iterationsBetweenMPC) == 0
        CMPC->>CMPC: solveDenseMPC(mpcTable, data)
        CMPC->>Solver: compute_contact_forces(...)
        Solver-->>CMPC: predicted_contact_forces
    end
    
    loop for each foot
        alt foot in swing phase
            CMPC->>FootSwing: computeSwingTrajectoryBezier(swingState, swingTime)
            FootSwing-->>CMPC: trajectory position and velocity
            CMPC->>Leg: commands[foot].pDes = pDesLeg
            CMPC->>Leg: commands[foot].vDes = vDesLeg
            CMPC->>Leg: commands[foot].kpCartesian = Kp
            CMPC->>Leg: commands[foot].kdCartesian = Kd
        else foot in stance phase
            CMPC->>Leg: commands[foot].pDes = pDesLeg
            CMPC->>Leg: commands[foot].vDes = vDesLeg
            CMPC->>Leg: commands[foot].forceFeedForward = f_ff[foot]
            CMPC->>Leg: commands[foot].kdJoint = 0.2*I
        end
    end
```

Sources: [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:222-378](), [MPC_Controller/FSM_states/FSM_State_Locomotion.py:44-49](), [MPC_Controller/FSM_states/FSM_State_Locomotion.py:138-139]()

## 4. MPC Problem Formulation

### 4.1 State Space Representation

The MPC controller uses a 13-dimensional state vector representing:
- Roll, pitch, yaw (3)
- Position x, y, z (3)
- Angular velocity ωx, ωy, ωz (3)
- Linear velocity vx, vy, vz (3)
- Gravity constant (1)

```mermaid
flowchart LR
    subgraph "State Vector"
        roll["Roll"] 
        pitch["Pitch"]
        yaw["Yaw"]
        px["Position X"]
        py["Position Y"]
        pz["Position Z"]
        wx["Angular Vel X"]
        wy["Angular Vel Y"] 
        wz["Angular Vel Z"]
        vx["Linear Vel X"]
        vy["Linear Vel Y"]
        vz["Linear Vel Z"]
        g["Gravity (-9.8)"]
    end
```

Sources: [MPC_Controller/convex_MPC/mpc_osqp.cc:180-181](), [MPC_Controller/convex_MPC/mpc_osqp.cc:630-633]()

### 4.2 Optimization Formulation

The MPC optimization problem is formulated as a quadratic program (QP):

- **Objective**: Minimize deviation from desired state and control effort
- **Decision Variables**: Contact forces for each foot over prediction horizon
- **Constraints**: Friction cone constraints, force limits based on contact state

The QP formulation uses the following weights to prioritize tracking different state components:

| Component | Aliengo Weight | Go1 Weight | Description |
|-----------|----------------|------------|-------------|
| Roll/Pitch | 1.0, 1.5 | 10.0, 15.0 | Orientation stability |
| Yaw | 0.0 | 0.0 | Yaw tracking (low priority) |
| Position X/Y | 0.0, 0.0 | 0.0, 0.0 | Horizontal position (low priority) |
| Position Z | 50.0 | 500.0 | Height tracking (high priority) |
| Angular velocity | 0.0, 0.0, 0.1 | 0.0, 0.0, 1.0 | Angular rate tracking |
| Linear velocity | 1.0, 1.0, 0.1 | 10.0, 10.0, 1.0 | Velocity tracking |

Sources: [MPC_Controller/common/Quadruped.py:29-36](), [MPC_Controller/common/Quadruped.py:52-56](), [MPC_Controller/convex_MPC/mpc_osqp.cc:450-476]()

### 4.3 Foot Placement Strategy

The controller uses a Raibert-style foot placement heuristic that calculates target foot landing positions based on current and desired velocities:

```
pfx_rel = seResult.vBody[0] * (0.5 + Parameters.cmpc_bonus_swing) * stance_time + 
          0.03 * (seResult.vBody[0] - v_des_robot[0]) + 
          (0.5 * seResult.position[2] / 9.81) * (seResult.vBody[1] * self._yaw_turn_rate)
```

This formula accounts for:
- Current forward velocity (first term)
- Velocity error correction (second term)
- Centrifugal forces during turning (third term)

Similar calculations are performed for the lateral (Y) component.

Sources: [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:297-310]()

## 5. Integration with Control Framework

### 5.1 FSM State Locomotion

The Convex MPC controller is used within the `FSM_State_Locomotion` class, which is one of the main states in the robot's finite state machine.

```mermaid
stateDiagram-v2
    PASSIVE --> RECOVERY_STAND: "control_mode = RECOVERY_STAND"
    RECOVERY_STAND --> LOCOMOTION: "control_mode = LOCOMOTION"
    LOCOMOTION --> RECOVERY_STAND: "unsafe or control_mode = RECOVERY_STAND"
    LOCOMOTION --> PASSIVE: "control_mode = PASSIVE"
    
    state LOCOMOTION {
        [*] --> Initialize: "onEnter()"
        Initialize --> RunMPC: "run()"
        RunMPC --> CheckTransition: "checkTransition()"
        CheckTransition --> RunMPC: "no transition needed"
        CheckTransition --> ExitState: "transition requested"
    }
```

Sources: [MPC_Controller/FSM_states/FSM_State_Locomotion.py:11-139](), [MPC_Controller/utils.py:26-31]()

### 5.2 Safety Checks

The locomotion state includes safety checks to prevent unsafe operation:

| Safety Check | Threshold | Action if Violated |
|--------------|-----------|-------------------|
| Roll angle | ±40 degrees | Transition to RECOVERY_STAND |
| Pitch angle | ±40 degrees | Transition to RECOVERY_STAND |
| Leg Z position | > 0 | Transition to RECOVERY_STAND |
| Leg Y position | > 0.18 m | Transition to RECOVERY_STAND |

Sources: [MPC_Controller/FSM_states/FSM_State_Locomotion.py:104-136]()

## 6. Configuration Parameters

The MPC controller behavior can be configured through various parameters:

| Parameter | Description | Location |
|-----------|-------------|----------|
| `cmpc_gait` | Selected gait pattern | [Parameters.py:16]() |
| `cmpc_alpha` | Regularization parameter (default: 1e-5) | [Parameters.py:6]() |
| `cmpc_bonus_swing` | Adjustment for foot placement | [Parameters.py:5]() |
| `cmpc_x_drag` | Damping factor for X direction | [Parameters.py:4]() |
| `flat_ground` | Simplified ground normal assumption | [Parameters.py:22]() |
| `MPC_param_scale` | Scaling factors for MPC weights | [Parameters.py:25-28]() |
| `MPC_param_const` | Constants for MPC weights | [Parameters.py:30-33]() |

Sources: [MPC_Controller/Parameters.py:1-49]()

## 7. Robot-Specific Configuration

The controller's parameters are tuned for different robot models:

```mermaid
flowchart TD
    RobotType["RobotType Enum"] --> |"initialization"| Quadruped["Quadruped Class"]
    Quadruped --> |"ALIENGO"| AQuad["Aliengo Parameters"]
    Quadruped --> |"GO1"| GQuad["Go1 Parameters"]
    Quadruped --> |"A1"| AOneQuad["A1 Parameters"]
    
    AQuad --> MPC["MPC Controller"]
    GQuad --> MPC
    AOneQuad --> MPC
    
    MPC --> |"_bodyMass, _bodyInertia"| Solver["ConvexMpc Solver"]
    MPC --> |"_mpc_weights"| Solver
    MPC --> |"_bodyHeight"| SwingHeight["Swing Trajectory Height"]
    MPC --> |"_friction_coeffs"| FrictionCons["Friction Constraints"]
```

Sources: [MPC_Controller/common/Quadruped.py:6-108](), [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:102-108]()

## 8. Performance Considerations

The MPC optimization is computationally intensive, so the controller employs several strategies to maintain real-time performance:

1. **Reduced update frequency**: The MPC solver runs at a lower frequency than the control loop, controlled by `iterationsBetweenMPC`
2. **Warm starting**: The OSQP solver uses the previous solution to warm start the next optimization
3. **Tunable precision**: The solver's precision can be adjusted via the `eps_abs` and `eps_rel` parameters

Sources: [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:217-221](), [MPC_Controller/convex_MPC/mpc_osqp.cc:706-712]()

---

# Page: Gait Management

# Gait Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MPC_Controller/FSM_states/FSM_State_Locomotion.py](MPC_Controller/FSM_states/FSM_State_Locomotion.py)
- [MPC_Controller/Parameters.py](MPC_Controller/Parameters.py)
- [MPC_Controller/common/Quadruped.py](MPC_Controller/common/Quadruped.py)
- [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py](MPC_Controller/convex_MPC/ConvexMPCLocomotion.py)
- [MPC_Controller/convex_MPC/Gait.py](MPC_Controller/convex_MPC/Gait.py)
- [MPC_Controller/math_utils/orientation_tools.py](MPC_Controller/math_utils/orientation_tools.py)
- [MPC_Controller/utils.py](MPC_Controller/utils.py)

</details>



## Purpose and Scope

This page details the gait management system within the RL-MPC Locomotion framework. It explains how different quadruped gaits are defined, selected, and implemented in the control system. For information about how these gaits are used to generate foot trajectories, see [Foot Trajectory Generation](#3.3).

## Introduction to Quadruped Gaits

Quadruped robots can move using various gaits characterized by specific sequences and timings of leg movements. Each gait is defined by which legs are in contact with the ground (stance phase) or in the air (swing phase) at any given time.

```mermaid
graph LR
    subgraph "Key Gait Types"
        Trotting["Trotting (Diagonal legs move together)"]
        Bounding["Bounding (Front/back pairs move together)"]
        Pronking["Pronking (All legs move together)"]
        Pacing["Pacing (Same-side legs move together)"]
        Walking["Walking (Sequential leg movement)"]
        Galloping["Galloping (Sequential with overlapping phases)"]
    end
```

Sources: [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:30-56]()

## Gait Implementation Architecture

The gait management system is implemented through the `OffsetDurationGait` class and selection mechanisms in the `ConvexMPCLocomotion` class.

```mermaid
classDiagram
    class OffsetDurationGait {
        __offsets: np.ndarray
        __durations: np.ndarray
        __offsetsFloat: np.ndarray
        __durationsFloat: np.ndarray
        __nIterations: int
        __name: str
        __stance: int
        __swing: int
        __mpc_table: list
        
        +setIterations(iterationsPerMPC, currentIteration)
        +getContactState(): np.ndarray
        +getSwingState(): np.ndarray
        +getMpcTable(): list
        +getCurrentGaitPhase(): int
        +getCurrentSwingTime(dtMPC, leg): float
        +getCurrentStanceTime(dtMPC, leg): float
    }
    
    class ConvexMPCLocomotion {
        -trotting: OffsetDurationGait
        -bounding: OffsetDurationGait
        -pronking: OffsetDurationGait
        -pacing: OffsetDurationGait
        -galloping: OffsetDurationGait
        -walking: OffsetDurationGait
        -trotRunning: OffsetDurationGait
        -current_gait: int
        
        +run(data: ControlFSMData)
    }
    
    class Parameters {
        +cmpc_gait: GaitType
    }
    
    class GaitType {
        <<enumeration>>
        TROT
        BOUND
        WALK
    }
    
    ConvexMPCLocomotion "1" *-- "7" OffsetDurationGait : contains
    Parameters -- GaitType : defines
    ConvexMPCLocomotion ..> Parameters : references
```

Sources: [MPC_Controller/convex_MPC/Gait.py:3-93](), [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:24-56](), [MPC_Controller/utils.py:17-24](), [MPC_Controller/Parameters.py:16]()

## Gait Definition

### The OffsetDurationGait Class

The `OffsetDurationGait` class defines a parameterized gait through offset and duration values. Each gait is characterized by:

1. **Number of segments** (`nSegment`): Total segments in one gait cycle
2. **Offset array** (`offset`): When each leg begins its stance phase (0-indexed)
3. **Duration array** (`durations`): How long each leg stays in stance phase
4. **Name** (`name`): Identifier for the gait

```mermaid
flowchart TB
    subgraph "OffsetDurationGait Construction"
        Input["Inputs:
        nSegment, offsets, durations, name"]
        
        Calc1["Calculate phase values:
        __offsetsFloat = offsets / nSegment
        __durationsFloat = durations / nSegment"]
        
        Calc2["Calculate gait parameters:
        __stance = durations[0]
        __swing = nSegment - durations[0]"]
        
        Init["Initialize MPC table"]
        
        Input --> Calc1 --> Calc2 --> Init
    end
```

Sources: [MPC_Controller/convex_MPC/Gait.py:10-24]()

### Predefined Gait Parameters

The framework provides several predefined gaits with specific offset and duration parameters:

| Gait | Offsets | Durations | Description |
|------|---------|-----------|-------------|
| Trotting | [0, 5, 5, 0] | [5, 5, 5, 5] | Diagonal legs move together |
| Bounding | [5, 5, 0, 0] | [4, 4, 4, 4] | Front and back pairs move together |
| Pronking | [0, 0, 0, 0] | [4, 4, 4, 4] | All legs move simultaneously |
| Pacing | [5, 0, 5, 0] | [5, 5, 5, 5] | Same-side legs move together |
| Galloping | [0, 2, 7, 9] | [4, 4, 4, 4] | Sequential with specific timing |
| Walking | [0, 3, 5, 8] | [5, 5, 5, 5] | Sequential leg movement |
| Trot Running | [0, 5, 5, 0] | [4, 4, 4, 4] | Faster version of trotting |

Sources: [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:30-56]()

## Gait Visualization and Timing

Each gait's timing pattern can be visualized as a sequence of stance and swing phases per leg.

```mermaid
gantt
    title "Gait Contact Patterns (Trotting Example)"
    dateFormat s
    axisFormat %S
    
    section "Front Left"
    Stance    :a1, 0, 0.5s
    Swing     :a2, after a1, 0.5s
    
    section "Front Right"
    Swing     :b1, 0, 0.5s
    Stance    :b2, after b1, 0.5s
    
    section "Rear Left"
    Swing     :c1, 0, 0.5s
    Stance    :c2, after c1, 0.5s
    
    section "Rear Right"
    Stance    :d1, 0, 0.5s
    Swing     :d2, after d1, 0.5s
```

Sources: [MPC_Controller/convex_MPC/Gait.py:30-93](), [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:30-32]()

### Contact and Swing State Calculation

The `OffsetDurationGait` class provides methods to calculate the current state of each leg:

1. **Contact State** (`getContactState`): Returns a normalized value [0,1] for each leg indicating progress through the stance phase
2. **Swing State** (`getSwingState`): Returns a normalized value [0,1] for each leg indicating progress through the swing phase

```mermaid
flowchart TD
    subgraph "Contact State Calculation"
        Start1["Calculate phase - offset"]
        Wrap1["Wrap around if negative"]
        Check1["Check if beyond duration"]
        Normalize1["Normalize to 0-1 range"]
        
        Start1 --> Wrap1 --> Check1 --> Normalize1
    end
    
    subgraph "Swing State Calculation"
        Start2["Calculate swing offset = offset + duration"]
        Wrap2["Wrap around if > 1"]
        Calc2["Calculate swing duration = 1 - stance duration"]
        Prog2["Calculate progress through swing phase"]
        Normalize2["Normalize to 0-1 range"]
        
        Start2 --> Wrap2 --> Calc2 --> Prog2 --> Normalize2
    end
```

Sources: [MPC_Controller/convex_MPC/Gait.py:30-67]()

## MPC Table Generation

The `getMpcTable` method generates a binary contact schedule for the MPC solver, indicating which legs should be in contact at each future timestep of the prediction horizon.

```mermaid
flowchart LR
    subgraph "MPC Table Generation"
        Loop["Loop through prediction horizon"]
        CalcIter["Calculate future iteration:
        iter = (i + current_iteration + 1) % nIterations"]
        CalcProgress["Calculate leg progress:
        progress = iter - offsets"]
        CheckContact["Check if within duration:
        if progress < duration then contact = 1 else 0"]
        
        Loop --> CalcIter --> CalcProgress --> CheckContact
    end
    
    subgraph "Contact Table Example"
        TableEx["
        Leg 0: 1 1 1 1 1 0 0 0 0 0
        Leg 1: 0 0 0 0 0 1 1 1 1 1
        Leg 2: 0 0 0 0 0 1 1 1 1 1
        Leg 3: 1 1 1 1 1 0 0 0 0 0"]
    end
```

Sources: [MPC_Controller/convex_MPC/Gait.py:69-84]()

## Gait Selection Process

In the `ConvexMPCLocomotion` class, the appropriate gait is selected based on the `Parameters.cmpc_gait.value` parameter:

```mermaid
flowchart TD
    Start["run() method called"]
    GaitParam["Read Parameters.cmpc_gait.value"]
    
    Switch{"Select gait based on value"}
    Trot["Use trotting (default)"]
    Bound["Use bounding (1)"]
    Pronk["Use pronking (2)"]
    Pace["Use pacing (3)"]
    Gallop["Use galloping (5)"]
    Walk["Use walking (6)"]
    TrotRun["Use trot running (7)"]
    
    SetGait["Set current_gait and
    call gait.setIterations()"]
    
    Start --> GaitParam --> Switch
    Switch -->|"default (0)"| Trot
    Switch -->|"1"| Bound
    Switch -->|"2"| Pronk
    Switch -->|"3"| Pace
    Switch -->|"5"| Gallop
    Switch -->|"6"| Walk
    Switch -->|"7"| TrotRun
    
    Trot --> SetGait
    Bound --> SetGait
    Pronk --> SetGait
    Pace --> SetGait
    Gallop --> SetGait
    Walk --> SetGait
    TrotRun --> SetGait
```

Sources: [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:223-244](), [MPC_Controller/Parameters.py:16](), [MPC_Controller/utils.py:17-24]()

## Gait Integration with MPC Control

The selected gait provides critical information used in the MPC controller:

```mermaid
flowchart TB
    subgraph "Gait Management"
        SelectGait["Select gait based on
        Parameters.cmpc_gait"]
        
        CalcContacts["Calculate contact states
        contactStates = gait.getContactState()"]
        
        CalcSwing["Calculate swing states
        swingStates = gait.getSwingState()"]
        
        GenMPCTable["Generate MPC table
        mpcTable = gait.getMpcTable()"]
    end
    
    subgraph "MPC Control"
        UpdateMPC["Update MPC solver if needed
        updateMPCIfNeeded(mpcTable, data)"]
        
        SolveMPC["Solve dense MPC optimization
        solveDenseMPC(mpcTable, data)"]
        
        CalcForces["Calculate optimal
        contact forces"]
    end
    
    subgraph "Foot Trajectory Generation"
        GetSwingTimes["Get swing times from gait
        swingTimes = gait.getCurrentSwingTime()"]
        
        GenTrajectory["Generate foot swing
        trajectories"]
        
        ApplyForces["Apply calculated
        feed-forward forces"]
    end
    
    SelectGait --> CalcContacts
    SelectGait --> CalcSwing
    SelectGait --> GenMPCTable
    
    GenMPCTable --> UpdateMPC --> SolveMPC --> CalcForces
    
    CalcContacts --> GenTrajectory
    CalcSwing --> GenTrajectory
    GetSwingTimes --> GenTrajectory
    
    CalcForces --> ApplyForces
```

Sources: [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:270-378]()

## Gait and MPC Operation Flow

The following sequence diagram shows how the gait management interacts with other components in the system:

```mermaid
sequenceDiagram
    participant FSM as FSM_State_Locomotion
    participant CMPC as ConvexMPCLocomotion
    participant Gait as OffsetDurationGait
    participant MPC as MPC_OSQP_Solver
    participant Foot as FootSwingTrajectory
    participant Leg as LegController
    
    FSM->>CMPC: run(data)
    CMPC->>CMPC: __SetupCommand(data)
    CMPC->>CMPC: Select gait based on Parameters.cmpc_gait
    
    CMPC->>Gait: setIterations(iterationsBetweenMPC, iterationCounter)
    
    loop For each leg
        CMPC->>Gait: getCurrentSwingTime(dtMPC, leg)
    end
    
    CMPC->>Gait: getContactState()
    CMPC->>Gait: getSwingState()
    CMPC->>Gait: getMpcTable()
    
    CMPC->>CMPC: updateMPCIfNeeded(mpcTable, data)
    CMPC->>MPC: compute_contact_forces(...)
    
    loop For each leg
        CMPC->>Foot: computeSwingTrajectoryBezier() or use stance control
        CMPC->>Leg: Set commands (position, velocity, force)
    end
```

Sources: [MPC_Controller/FSM_states/FSM_State_Locomotion.py:44-49](), [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:222-378]()

## Configuration and Customization

Gait selection is controlled through the `Parameters.cmpc_gait` parameter. This can be modified to select different predefined gaits:

| Value | GaitType | Description |
|-------|----------|-------------|
| 0 | TROT | Default trotting gait |
| 1 | BOUND | Bounding gait |
| 2 | (PRONK) | Pronking gait |
| 3 | (PACE) | Pacing gait |
| 5 | (GALLOP) | Galloping gait |
| 6 | WALK | Walking gait |
| 7 | (TROT_RUNNING) | Fast trotting gait |

Note: Values in parentheses aren't explicitly defined in the GaitType enum but are supported in the code.

Sources: [MPC_Controller/Parameters.py:16](), [MPC_Controller/utils.py:17-24](), [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:223-244]()

## Robot-Specific Considerations

Different robot models may require gait parameter adjustments for optimal performance. The `Quadruped` class contains robot-specific parameters that influence gait execution:

```mermaid
classDiagram
    class Quadruped {
        +_bodyHeight: float
        +_abadLinkLength: float
        +_hipLinkLength: float
        +_kneeLinkLength: float
        +_bodyMass: float
        +_friction_coeffs: np.ndarray
        +getHipLocation(leg: int): np.ndarray
    }
    
    class RobotType {
        <<enumeration>>
        ALIENGO
        A1
        GO1
    }
    
    Quadruped --> RobotType: constructed with
```

Sources: [MPC_Controller/common/Quadruped.py:6-108]()

## Summary

The gait management system in the RL-MPC locomotion framework provides:

1. A flexible way to define different quadruped gaits using the `OffsetDurationGait` class
2. Methods to calculate leg contact and swing states throughout the gait cycle
3. Integration with the MPC controller for optimal force calculation
4. Support for various predefined gaits (trotting, bounding, walking, etc.)
5. Configuration through a simple parameter interface

This system forms a critical component of the locomotion control pipeline, translating high-level gait concepts into concrete contact patterns used by the MPC controller to generate optimal forces for stable quadruped movement.

---

# Page: Foot Trajectory Generation

# Foot Trajectory Generation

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



## Purpose and Scope

This document describes the foot trajectory generation system in the RL-MPC locomotion framework. It covers how the quadruped robot generates smooth foot motion trajectories during locomotion, particularly during the swing phase when a foot is not in contact with the ground. This subsystem determines both where a foot should be placed and the path it should follow to get there. 

For information about how gait patterns determine which feet should be in swing or stance phase at a given time, see [Gait Management](#3.2).

Sources: [MPC_Controller/common/FootSwingTrajectory.py:1-71](), [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:274-312]()

## System Overview

The foot trajectory generation system is responsible for creating smooth, natural foot motions that enable stable and efficient locomotion. This involves two main components:

1. **Trajectory Calculation**: Computing a smooth path for the foot to follow during the swing phase
2. **Foot Placement Strategy**: Determining the optimal target position for foot placement

```mermaid
flowchart TD
    subgraph "Foot Trajectory Generation"
        FST["FootSwingTrajectory Class"]
        FPS["Foot Placement Strategy"]
    end

    subgraph "Inputs"
        State["Robot State"]
        Des["Desired Command"]
        Gait["Gait Parameters"]
    end

    subgraph "Outputs"
        Pos["Desired Foot Positions"]
        Vel["Desired Foot Velocities"]
    end

    State --> FPS
    Des --> FPS
    Gait --> FST
    FPS --> FST
    FST --> Pos
    FST --> Vel
```

Sources: [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:24-88](), [MPC_Controller/common/FootSwingTrajectory.py:7-71]()

## Foot Swing Trajectory Class

The `FootSwingTrajectory` class is responsible for computing smooth trajectories for a foot during its swing phase. It maintains the start position, target position, and current state of the foot.

```mermaid
classDiagram
    class FootSwingTrajectory {
        -_p0: np.ndarray
        -_pf: np.ndarray
        -_p: np.ndarray
        -_v: np.ndarray
        -_a: np.ndarray
        -_height: float
        +setInitialPosition(p0)
        +setFinalPosition(pf)
        +setHeight(h)
        +getPosition()
        +getVelocity()
        +getAcceleration()
        +computeSwingTrajectoryBezier(phase, swingTime)
    }
```

### Key Attributes:
- `_p0`: Initial foot position at the start of swing
- `_pf`: Final target foot position
- `_p`: Current position at a given point along the trajectory
- `_v`: Current velocity at a given point along the trajectory
- `_a`: Current acceleration at a given point along the trajectory
- `_height`: Maximum height the foot will reach during swing

### Key Methods:
- `setInitialPosition(p0)`: Sets the starting location of the foot
- `setFinalPosition(pf)`: Sets the desired final position of the foot
- `setHeight(h)`: Sets the maximum height of the swing
- `computeSwingTrajectoryBezier(phase, swingTime)`: Computes the swing trajectory using cubic Bezier curves

Sources: [MPC_Controller/common/FootSwingTrajectory.py:7-71]()

## Bezier Curve Trajectory Generation

The foot trajectory follows a cubic Bezier curve for smooth motion. The implementation divides the swing into two phases:

1. **Lift Phase (0-0.5)**: The foot lifts from the ground to the maximum height
2. **Placement Phase (0.5-1.0)**: The foot moves from the maximum height to the target position

```mermaid
graph TD
    Start["Initial Position (p0)"] -->|"Phase < 0.5"| MidPoint["Maximum Height Position"]
    MidPoint -->|"Phase >= 0.5"| End["Final Position (pf)"]
    
    subgraph "Bezier Curve Calculation"
        BP["cubicBezier()"]
        BD["cubicBezierFirstDerivative()"]
        BDD["cubicBezierSecondDerivative()"]
    end
    
    Start --> BP
    End --> BP
    BP --> Position["Current Position (p)"]
    
    Start --> BD
    End --> BD
    BD --> Velocity["Current Velocity (v)"]
    
    Start --> BDD
    End --> BDD
    BDD --> Acceleration["Current Acceleration (a)"]
```

### Implementation Detail:
The method `computeSwingTrajectoryBezier(phase, swingTime)` calculates:
- Horizontal (x, y) motion directly from initial to final position
- Vertical (z) motion follows an arc, reaching a maximum height at phase 0.5
- Position, velocity, and acceleration are calculated to ensure smooth transitions

Sources: [MPC_Controller/common/FootSwingTrajectory.py:54-71]()

## Foot Placement Strategy

The target foot position (where the foot should land) is calculated in the `ConvexMPCLocomotion` class. This involves sophisticated calculations that account for:

1. Current robot state (position, velocity, orientation)
2. Desired velocity and turning rate
3. Stance time (how long the foot will be on the ground in the next step)
4. Physical constraints of the robot

```mermaid
flowchart LR
    subgraph "Inputs to Foot Placement"
        RobotState["Robot State"]
        DesiredCmd["Desired Command"]
        GaitInfo["Gait Information"]
    end
    
    subgraph "Calculation Components"
        HipOffset["Hip Location + Offset"]
        YawCorrection["Yaw Rotation Correction"]
        VelocityTerm["Velocity-based Adjustment"]
        DynamicCorrection["Dynamic Stability Correction"]
    end
    
    subgraph "Final Output"
        TargetPos["Target Foot Position (Pf)"]
    end
    
    RobotState --> HipOffset
    RobotState --> VelocityTerm
    DesiredCmd --> YawCorrection
    DesiredCmd --> VelocityTerm
    GaitInfo --> VelocityTerm
    
    HipOffset --> YawCorrection
    YawCorrection --> VelocityTerm
    VelocityTerm --> DynamicCorrection
    DynamicCorrection --> TargetPos
```

### Key Calculations:

1. **Base Position**: Starts with the hip location plus an offset
   ```python
   pRobotFrame = data._quadruped.getHipLocation(i) + offset
   ```

2. **Yaw Rotation Correction**: Adjusts for the turning motion
   ```python
   pYawCorrected = coordinateRotation(CoordinateAxis.Z, -self._yaw_turn_rate*stance_time/2) @ pRobotFrame
   ```

3. **Forward Position**: Adds velocity-based terms
   ```python
   Pf = seResult.position + (pYawCorrected + v_des_robot * self.swingTimeRemaining[i])
   ```

4. **Dynamic Corrections**: Adds terms to account for robot dynamics
   ```python
   pfx_rel = seResult.vBody[0] * (0.5 + Parameters.cmpc_bonus_swing) * stance_time + 
             0.03 * (seResult.vBody[0] - v_des_robot[0]) + 
             (0.5 * seResult.position[2] / 9.81) * (seResult.vBody[1] * self._yaw_turn_rate)
   ```

Sources: [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:287-311]()

## Integration with Locomotion Control

The foot trajectory generation is tightly integrated with the overall locomotion control system. Here's how it fits into the control loop:

```mermaid
sequenceDiagram
    participant FSM as "Control FSM"
    participant CMPC as "ConvexMPCLocomotion"
    participant Gait as "Gait Controller"
    participant FST as "FootSwingTrajectory"
    participant LC as "Leg Controller"
    
    FSM->>CMPC: run(data)
    CMPC->>Gait: getContactState()
    CMPC->>Gait: getSwingState()
    
    loop for each foot
        CMPC->>FST: setHeight(bodyHeight/3)
        CMPC->>CMPC: Calculate target position
        CMPC->>FST: setFinalPosition(targetPos)
        
        alt foot in swing
            CMPC->>FST: computeSwingTrajectoryBezier(swingState, swingTime)
            FST->>CMPC: getPosition(), getVelocity()
            CMPC->>LC: Set command position and velocity
        else foot in stance
            CMPC->>FST: getPosition(), getVelocity()
            CMPC->>LC: Set command position, velocity, and force
        end
    end
```

### Key Implementation Points:

1. The `ConvexMPCLocomotion.run()` method orchestrates the entire process:
   - Determines which feet are in swing vs. stance phase
   - Calculates target positions for each foot
   - Generates trajectories for feet in swing phase
   - Sends commands to the leg controller

2. Different control strategies are applied depending on phase:
   - **Swing Phase**: Position and velocity control with higher stiffness (Kp/Kd)
   - **Stance Phase**: Position, velocity, and force feedback with lower stiffness

3. Each foot's trajectory is calculated independently but coordinated through the gait patterns

Sources: [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:222-378](), [MPC_Controller/FSM_states/FSM_State_Locomotion.py:138-139]()

## Parameter Configuration and Tuning

The foot trajectory generation system can be tuned through several parameters:

| Parameter | Description | Location | Default Value |
|-----------|-------------|----------|--------------|
| `_body_height` | Height of robot body from ground | Robot-specific | 0.26-0.35m depending on robot |
| `cmpc_bonus_swing` | Adjusts swing trajectory | Parameters.py | 0.0 |
| Swing Height | Max height foot reaches | Calculated as body_height/3 | ~0.09-0.12m |
| Kp/Kd | PD gains for tracking trajectories | ConvexMPCLocomotion | Kp=[700,0,0;0,700,0;0,0,150], Kd=[7,0,0;0,7,0;0,0,7] |

### Robot-Specific Configuration:

Different robot models (Aliengo, Go1, A1) have different configurations that affect foot trajectory generation:

- **Limb Dimensions**: Affect the workspace and reachability of feet
- **Body Height**: Determines default swing height
- **Mass/Inertia**: Impact the dynamics calculations for foot placement

Sources: [MPC_Controller/common/Quadruped.py:13-108](), [MPC_Controller/Parameters.py:1-49](), [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:82-84]()

## Example Operation

Here's a concrete example of how the foot trajectory generation works during a trotting gait:

1. The trotting gait alternates diagonal legs in swing and stance:
   ```
   Front-Left & Rear-Right swing together
   Front-Right & Rear-Left swing together
   ```

2. For a foot starting its swing phase:
   - Initial position is set to the current foot position
   - Target position is calculated based on velocity and stance time
   - The trajectory is computed to lift the foot and move it to the target

3. During the swing:
   - The trajectory is continuously recalculated based on the swing phase
   - The foot follows an arc-like path, reaching maximum height at mid-swing
   - The velocity profile ensures smooth acceleration and deceleration

4. Upon completion of swing:
   - The foot is placed at the target position
   - Control switches to stance phase with force feedback
   - The next swing is planned when the gait dictates

Sources: [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:29-56](), [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:317-377]()

## Debugging and Visualization

When troubleshooting foot trajectory issues, several diagnostic features are available:

1. Parameter `cmpc_print_states` can be enabled to output current state information:
   ```
   COM RPY: roll, pitch, yaw
   COM Pos: x, y, z
   COM Ang: angular velocities
   COM Vel: linear velocities
   GND Vec: ground normal vector
   ```

2. The logger can record trajectory data when `cmpc_enable_log` is enabled

3. Safety checks in `locomotionSafe()` verify that foot positions remain within reasonable bounds:
   ```python
   if p_leg[2] > 0:
       print("[FSM LOCOMOTION] Unsafe locomotion: leg %d is above hip (%.3f m)" % (leg, p_leg[2]))
       return False
   ```

Sources: [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:157-169](), [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:191-215](), [MPC_Controller/FSM_states/FSM_State_Locomotion.py:104-136]()

---

# Page: Finite State Machine

# Finite State Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MPC_Controller/FSM_states/ControlFSM.py](MPC_Controller/FSM_states/ControlFSM.py)
- [MPC_Controller/FSM_states/ControlFSMData.py](MPC_Controller/FSM_states/ControlFSMData.py)
- [MPC_Controller/FSM_states/FSM_State.py](MPC_Controller/FSM_states/FSM_State.py)
- [MPC_Controller/FSM_states/FSM_State_Passive.py](MPC_Controller/FSM_states/FSM_State_Passive.py)
- [MPC_Controller/FSM_states/FSM_State_RecoveryStand.py](MPC_Controller/FSM_states/FSM_State_RecoveryStand.py)
- [MPC_Controller/FSM_states/__init__.py](MPC_Controller/FSM_states/__init__.py)
- [MPC_Controller/common/DesiredStateCommand.py](MPC_Controller/common/DesiredStateCommand.py)
- [MPC_Controller/common/StateEstimator.py](MPC_Controller/common/StateEstimator.py)

</details>



The Finite State Machine (FSM) component in the RL-MPC Locomotion framework serves as the behavioral control layer for quadruped robots. It manages transitions between different operational states and ensures the appropriate controllers are active based on the robot's current state. This page provides a comprehensive overview of the FSM design, implementation, and integration with other system components. For details about the MPC controller that works in conjunction with the FSM, see [MPC Controller](#3).

## Overview

The Finite State Machine is implemented as a hierarchical control structure that coordinates the robot's behavior across different states. It manages state transitions, executes state-specific behaviors, and provides a clean interface between high-level commands and low-level controllers.

```mermaid
stateDiagram-v2
    [*] --> "PASSIVE": "Initial State"
    
    "PASSIVE" --> "RECOVERY_STAND": "Parameters.control_mode = RECOVERY_STAND"
    "RECOVERY_STAND" --> "PASSIVE": "Parameters.control_mode = PASSIVE"
    "RECOVERY_STAND" --> "LOCOMOTION": "Parameters.control_mode = LOCOMOTION"
    "LOCOMOTION" --> "PASSIVE": "Parameters.control_mode = PASSIVE"
    
    state "RECOVERY_STAND" {
        [*] --> "FoldLegs"
        "FoldLegs" --> "StandUp": "Not upside down"
        "FoldLegs" --> "RollOver": "Upside down"
        "StandUp" --> "FoldLegs": "Body height too low"
        "RollOver" --> "FoldLegs": "After rollover complete"
    }
```

Sources: [MPC_Controller/FSM_states/ControlFSM.py:57-139](), [MPC_Controller/FSM_states/FSM_State_RecoveryStand.py:12-236]()

## FSM Architecture

The FSM follows an object-oriented design pattern with a base state class and derived concrete state implementations. This architecture enables modular state behaviors while sharing common functionality.

```mermaid
classDiagram
    class "ControlFSM" {
        +initialize()
        +runFSM()
        +getNextState()
        +printInfo()
        -statesList: FSM_StatesList
        -currentState: FSM_State
        -nextState: FSM_State
        -operatingMode: FSM_OperatingMode
    }
    
    class "FSM_State" {
        +onEnter()
        +run()
        +onExit()
        +checkTransition()
        +transition()
        +jointPDControl()
        #_data: ControlFSMData
        #stateName: FSM_StateName
        #nextStateName: FSM_StateName
    }
    
    class "FSM_State_Passive" {
        +onEnter()
        +run()
        +onExit()
        +checkTransition()
        +transition()
    }
    
    class "FSM_State_RecoveryStand" {
        +onEnter()
        +run()
        +onExit()
        +checkTransition()
        +transition()
        -_StandUp()
        -_FoldLegs()
        -_RollOver()
        -_UpsideDown()
    }
    
    class "FSM_State_Locomotion" {
        +onEnter()
        +run()
        +onExit()
        +checkTransition()
        +transition()
    }
    
    class "ControlFSMData" {
        +_quadruped: Quadruped
        +_stateEstimator: StateEstimator
        +_legController: LegController
        +_desiredStateCommand: DesiredStateCommand
    }
    
    "ControlFSM" --> "FSM_State"
    "FSM_State" <|-- "FSM_State_Passive"
    "FSM_State" <|-- "FSM_State_RecoveryStand"
    "FSM_State" <|-- "FSM_State_Locomotion"
    "FSM_State" --> "ControlFSMData"
```

Sources: [MPC_Controller/FSM_states/ControlFSM.py:20-196](), [MPC_Controller/FSM_states/FSM_State.py:7-83](), [MPC_Controller/FSM_states/ControlFSMData.py:1-16]()

## FSM Operating Modes

The FSM operates in three distinct modes that determine its execution behavior:

| Mode | Description |
|------|-------------|
| NORMAL | Regular operation within a state. The current state's behavior is executed and transition conditions are checked. |
| TRANSITIONING | Managing transitions between states. The current state's transition logic is executed until the transition is complete. |
| TEST | Special testing mode where the current state's behavior is executed without checking transitions. |

Sources: [MPC_Controller/FSM_states/ControlFSM.py:76-126]()

## FSM States

### FSM_State Base Class

The `FSM_State` class serves as the abstract base class for all concrete state implementations. It defines the interface that all states must implement and provides common utility methods.

Key methods in the base state class:
- `onEnter()`: Initialization when entering the state
- `run()`: Main execution logic for the state
- `onExit()`: Cleanup when exiting the state
- `checkTransition()`: Determines if a transition to another state is needed
- `transition()`: Handles the transition process
- `jointPDControl()`: Utility method for joint position control

Sources: [MPC_Controller/FSM_states/FSM_State.py:7-83]()

### Passive State

The Passive state (`FSM_State_Passive`) is a safe state where minimal control is applied. It's used as the initial state and for emergency stops.

Key characteristics:
- Applies minimal joint commands
- Can only transition to Recovery Stand state
- Serves as a safety fallback state

Sources: [MPC_Controller/FSM_states/FSM_State_Passive.py:7-86]()

### Recovery Stand State

The Recovery Stand state (`FSM_State_RecoveryStand`) helps the robot get into a stable standing position. It includes sophisticated recovery behaviors based on the robot's orientation and position.

```mermaid
flowchart TD
    subgraph "Recovery Stand State"
        direction TB
        Entry["onEnter()"] --> CheckOrientation{"Check orientation \n and body height"}
        CheckOrientation -->|"Upside down"| FoldLegs["Set _flag = FoldLegs"]
        CheckOrientation -->|"Not upside down,\n0.2 < height < 0.45"| StandUp["Set _flag = StandUp"]
        CheckOrientation -->|"Not upside down,\nheight outside range"| FoldLegsAlt["Set _flag = FoldLegs"]
        
        Run["run()"] --> FlagCheck{"Check _flag"}
        FlagCheck -->|"_flag = StandUp"| StandUpAction["_StandUp()"]
        FlagCheck -->|"_flag = FoldLegs"| FoldLegsAction["_FoldLegs()"]
        FlagCheck -->|"_flag = RollOver"| RollOverAction["_RollOver()"]
        
        StandUpAction --> CheckHeight{"Check if\nbody height\ntoo low"}
        CheckHeight -->|"Yes"| ResetToFold["Reset to FoldLegs"]
        
        FoldLegsAction --> CheckComplete{"Check if\nfolding complete"}
        CheckComplete -->|"Complete and\nupside down"| SetRollOver["Set _flag = RollOver"]
        CheckComplete -->|"Complete and\nnot upside down"| SetStandUp["Set _flag = StandUp"]
        
        RollOverAction --> CheckRollComplete{"Check if\nroll complete"}
        CheckRollComplete -->|"Complete"| SetFoldLegs["Set _flag = FoldLegs"]
    end
```

Key features:
- Sub-states for different recovery behaviors:
  - **FoldLegs**: Configures legs in a tucked position
  - **StandUp**: Extends legs to stand the robot up
  - **RollOver**: Executes a roll-over maneuver when upside down
- Transition logic based on robot orientation
- Can transition to Passive or Locomotion states

Sources: [MPC_Controller/FSM_states/FSM_State_RecoveryStand.py:12-236]()

### Locomotion State

The Locomotion state is responsible for active movement using the MPC controller. While not fully detailed in the provided code, it interfaces with the MPC system to generate optimal foot trajectories and forces.

Key characteristics:
- Uses MPC controller for locomotion
- Handles gait selection and foot trajectory planning
- Transitions back to Passive state when commanded

Sources: [MPC_Controller/FSM_states/ControlFSM.py:42-45]()

## FSM Execution Flow

The FSM's execution is managed by the `runFSM()` method in the `ControlFSM` class. This method handles state execution, transition checks, and mode switching.

```mermaid
sequenceDiagram
    participant "External System" as External
    participant "ControlFSM" as FSM
    participant "Current State" as Current
    participant "Next State" as Next
    
    External->>FSM: "runFSM()"
    
    alt "operatingMode == NORMAL"
        FSM->>Current: "checkTransition()"
        Current-->>FSM: "nextStateName"
        
        alt "nextStateName != currentStateName"
            FSM->>FSM: "operatingMode = TRANSITIONING"
            FSM->>FSM: "nextState = getNextState(nextStateName)"
            FSM->>FSM: "printInfo(1)"
        else "No transition"
            FSM->>Current: "run()"
        end
        
    else "operatingMode == TRANSITIONING"
        FSM->>Current: "transition()"
        Current-->>FSM: "transitionDone"
        
        alt "transitionDone == true"
            FSM->>Current: "onExit()"
            FSM->>FSM: "printInfo(2)"
            FSM->>FSM: "currentState = nextState"
            FSM->>Next: "onEnter()"
            FSM->>FSM: "operatingMode = NORMAL"
        end
        
    else "operatingMode == TEST"
        FSM->>Current: "run()"
    end
    
    FSM->>FSM: "printInfo(0)"
```

Sources: [MPC_Controller/FSM_states/ControlFSM.py:78-139]()

## State Transition Logic

State transitions are managed through a combination of parameter changes and state-specific transition checks:

1. The `Parameters.control_mode` value is changed externally to request a state transition
2. The `checkTransition()` method in the current state detects this change
3. The FSM switches to TRANSITIONING mode
4. The `transition()` method in the current state prepares for the transition
5. Once complete, the FSM calls `onExit()` for the current state and `onEnter()` for the new state

This process ensures clean transitions between states with proper initialization and cleanup.

Sources: [MPC_Controller/FSM_states/FSM_State_Passive.py:52-86](), [MPC_Controller/FSM_states/FSM_State_RecoveryStand.py:114-160](), [MPC_Controller/FSM_states/ControlFSM.py:78-126]()

## Integration with Other Components

The FSM integrates with other system components through the `ControlFSMData` class, which provides access to:

- **Quadruped**: Robot model with physical parameters
- **StateEstimator**: Provides robot state information (position, orientation, velocity)
- **LegController**: Interfaces with joint-level control
- **DesiredStateCommand**: Contains command inputs from user or RL policy

Each state uses these components to implement its specific behavior, ensuring coordinated control across the system.

Sources: [MPC_Controller/FSM_states/ControlFSMData.py:1-16](), [MPC_Controller/common/StateEstimator.py:27-144](), [MPC_Controller/common/DesiredStateCommand.py:1-34]()

## Conclusion

The Finite State Machine provides a robust framework for managing robot behaviors in different situations. By separating control logic into distinct states and providing a clean transition mechanism, it enables sophisticated behaviors while maintaining safety and reliability. This design allows the robot to recover from falls, stand up, and engage in locomotion in a controlled manner.

---

# Page: Control FSM

# Control FSM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MPC_Controller/FSM_states/ControlFSM.py](MPC_Controller/FSM_states/ControlFSM.py)
- [MPC_Controller/FSM_states/ControlFSMData.py](MPC_Controller/FSM_states/ControlFSMData.py)
- [MPC_Controller/FSM_states/FSM_State.py](MPC_Controller/FSM_states/FSM_State.py)
- [MPC_Controller/FSM_states/FSM_State_Passive.py](MPC_Controller/FSM_states/FSM_State_Passive.py)
- [MPC_Controller/FSM_states/FSM_State_RecoveryStand.py](MPC_Controller/FSM_states/FSM_State_RecoveryStand.py)
- [MPC_Controller/FSM_states/__init__.py](MPC_Controller/FSM_states/__init__.py)
- [MPC_Controller/common/DesiredStateCommand.py](MPC_Controller/common/DesiredStateCommand.py)
- [MPC_Controller/common/StateEstimator.py](MPC_Controller/common/StateEstimator.py)
- [MPC_Controller/robot_runner/RobotRunnerFSM.py](MPC_Controller/robot_runner/RobotRunnerFSM.py)
- [MPC_Controller/robot_runner/RobotRunnerMin.py](MPC_Controller/robot_runner/RobotRunnerMin.py)
- [MPC_Controller/robot_runner/RobotRunnerPolicy.py](MPC_Controller/robot_runner/RobotRunnerPolicy.py)
- [RL_Environment/sim_utils.py](RL_Environment/sim_utils.py)
- [test/MPC_terrain_show.py](test/MPC_terrain_show.py)
- [test/simulator_test.py](test/simulator_test.py)

</details>



The Control Finite State Machine (FSM) is a core component of the RL-MPC locomotion framework. It manages the robot's behavioral states and transitions between them, ensuring that the robot operates safely and effectively in various conditions. This document covers the design, implementation, and integration of the Control FSM within the larger control system.

For information about specific FSM states, see [FSM States](#4.2).

## Purpose and Role

The Control FSM serves as the state manager for the quadruped robot, handling transitions between different control modes such as passive, recovery stand, and locomotion. The FSM ensures that state transitions occur properly and safely, with appropriate entry and exit procedures for each state.

Key responsibilities include:
- Managing state transitions based on commands or environmental conditions
- Executing the appropriate control logic for the current state
- Ensuring safety checks during state transitions
- Providing a framework for adding new robot behaviors

Sources: [MPC_Controller/FSM_states/ControlFSM.py:1-25](), [MPC_Controller/robot_runner/RobotRunnerFSM.py:1-7]()

## FSM Architecture

The Control FSM follows a classic state machine architecture with defined states, transitions, and operating modes.

### FSM State Diagram

```mermaid
stateDiagram-v2
    [*] --> PASSIVE: Initial State
    
    PASSIVE --> RECOVERY_STAND: Parameters.control_mode = RECOVERY_STAND
    RECOVERY_STAND --> PASSIVE: Parameters.control_mode = PASSIVE
    RECOVERY_STAND --> LOCOMOTION: Parameters.control_mode = LOCOMOTION
    LOCOMOTION --> PASSIVE: Parameters.control_mode = PASSIVE
    
    state RECOVERY_STAND {
        [*] --> FoldLegs
        FoldLegs --> StandUp: Not upside down
        FoldLegs --> RollOver: Upside down
        StandUp --> FoldLegs: Body height too low
        RollOver --> FoldLegs: After rollover complete
    }
```

Sources: [MPC_Controller/FSM_states/ControlFSM.py:27-49](), [MPC_Controller/FSM_states/FSM_State_RecoveryStand.py:8-11]()

### FSM States

The FSM implements three primary states:

1. **PASSIVE**: A safe state where the robot applies minimal torque, essentially disabling active control
2. **RECOVERY_STAND**: Helps the robot achieve a stable standing posture from any position (including being upside down)
3. **LOCOMOTION**: Handles active locomotion using the MPC controller

Each state implements methods for entering the state, running the state's control logic, exiting the state, checking for transitions, and handling the transition process.

Sources: [MPC_Controller/FSM_states/FSM_State.py:7-45](), [MPC_Controller/FSM_states/FSM_State_Passive.py:7-24](), [MPC_Controller/FSM_states/FSM_State_RecoveryStand.py:12-64]()

### FSM Operating Modes

The Control FSM operates in three modes:

1. **NORMAL**: Standard operation where the current state's control logic is executed
2. **TRANSITIONING**: Activated when moving between states
3. **TEST**: Used for testing specific state behaviors

Sources: [MPC_Controller/FSM_states/ControlFSM.py:76-77](), [MPC_Controller/FSM_states/ControlFSM.py:82-135]()

## FSM Implementation Details

### Class Structure

```mermaid
classDiagram
    class "ControlFSM" {
        -ControlFSMData data
        -FSM_StatesList statesList
        -FSM_State currentState
        -FSM_State nextState
        -FSM_StateName nextStateName
        -bool transitionDone
        -FSM_OperatingMode operatingMode
        +initialize()
        +runFSM()
        +getNextState(FSM_StateName)
        +printInfo(int)
    }
    
    class "FSM_StatesList" {
        +FSM_State invalid
        +FSM_State_Passive passive
        +FSM_State_RecoveryStand recoveryStand
        +FSM_State_Locomotion locomotion
    }
    
    class "FSM_State" {
        #ControlFSMData _data
        +FSM_StateName stateName
        +FSM_StateName nextStateName
        +string stateString
        +bool transitionDone
        +onEnter()
        +run()
        +onExit()
        +checkTransition()
        +transition()
        +jointPDControl(int, np.ndarray, np.ndarray)
    }
    
    class "FSM_State_Passive" {
        +onEnter()
        +run()
        +onExit()
        +checkTransition()
        +transition()
    }
    
    class "FSM_State_RecoveryStand" {
        -int _flag
        -np.ndarray fold_jpos
        -np.ndarray stand_jpos
        -np.ndarray rolling_jpos
        +onEnter()
        +run()
        +onExit()
        +checkTransition()
        +transition()
        -_StandUp(int)
        -_FoldLegs(int)
        -_RollOver(int)
    }
    
    class "ControlFSMData" {
        +Quadruped _quadruped
        +StateEstimator _stateEstimator
        +LegController _legController
        +DesiredStateCommand _desiredStateCommand
    }
    
    FSM_State <|-- FSM_State_Passive
    FSM_State <|-- FSM_State_RecoveryStand
    FSM_State --o ControlFSM : currentState
    FSM_StatesList --o ControlFSM
    ControlFSMData --o ControlFSM
    ControlFSMData --o FSM_State
```

Sources: [MPC_Controller/FSM_states/ControlFSM.py:20-195](), [MPC_Controller/FSM_states/FSM_State.py:7-83](), [MPC_Controller/FSM_states/FSM_State_Passive.py:7-86](), [MPC_Controller/FSM_states/FSM_State_RecoveryStand.py:12-236](), [MPC_Controller/FSM_states/ControlFSMData.py:1-16]()

### FSM Initialization

The FSM is initialized with a list of states and starts in a default state (typically Passive). The initialization process:

1. Creates instances of all possible states
2. Sets the initial state based on `Parameters.control_mode`
3. Calls `onEnter()` for the initial state
4. Sets the operating mode to normal

```python
def initialize(self):
    if Parameters.control_mode is FSM_StateName.LOCOMOTION:
        self.currentState = self.statesList.locomotion
    elif Parameters.control_mode is FSM_StateName.PASSIVE:
        self.currentState = self.statesList.passive
    elif Parameters.control_mode is FSM_StateName.RECOVERY_STAND:
        self.currentState = self.statesList.recoveryStand
    else:
        raise Exception("Invalid Initial FSM State!")
        
    # Enter the new current state cleanly
    self.currentState.onEnter()
    # Initialize to not be in transition
    self.nextState = self.currentState
    # Initialize FSM mode to normal operation
    self.operatingMode = Parameters.operatingMode
```

Sources: [MPC_Controller/FSM_states/ControlFSM.py:60-77]()

## FSM Execution Flow

The `runFSM()` method is called on each control loop iteration and executes the following process:

### Main Execution Flow Diagram

```mermaid
flowchart TD
    Start["Start runFSM()"] --> CheckMode{"Check operatingMode"}
    
    CheckMode -->|"TEST"| RunState["Run current state\ncurrentState.run()"]
    CheckMode -->|"NORMAL"| CheckTransition["Check for transitions\nnextStateName = currentState.checkTransition()"]
    CheckMode -->|"TRANSITIONING"| HandleTransition["Handle transition\ntransitionDone = currentState.transition()"]
    
    CheckTransition --> SameState{"nextStateName ==\ncurrentState.stateName?"}
    SameState -->|"Yes"| RunState
    SameState -->|"No"| StartTransition["Start transition\noperatingMode = TRANSITIONING\nnextState = getNextState(nextStateName)"]
    
    HandleTransition --> TransitionDone{"transitionDone?"}
    TransitionDone -->|"No"| End
    TransitionDone -->|"Yes"| FinalizeTransition["Finalize transition\ncurrentState.onExit()\ncurrentState = nextState\ncurrentState.onEnter()\noperatingMode = NORMAL"]
    
    RunState --> End
    StartTransition --> End
    FinalizeTransition --> End
    
    End["End runFSM()"]
```

Sources: [MPC_Controller/FSM_states/ControlFSM.py:78-139]()

### State Transition Process

State transitions follow a specific sequence:

1. **Transition Check**: `checkTransition()` detects if a transition should occur and returns the next state name
2. **Transition Start**: FSM sets operating mode to TRANSITIONING and identifies the next state object
3. **Transition Execution**: `transition()` method of the current state is called to handle transition-specific logic
4. **Transition Completion**: When transition is complete, FSM calls `onExit()` for the current state, switches to the next state, and calls `onEnter()` for the new state
5. **Return to Normal**: FSM returns to NORMAL operating mode

Sources: [MPC_Controller/FSM_states/ControlFSM.py:87-125]()

## Integration with Robot Control System

The Control FSM is integrated into the robot control system through the `RobotRunnerFSM` class, which coordinates all components required for robot control.

### Integration Diagram

```mermaid
flowchart TD
    subgraph "External Inputs"
        Commands["User Commands\nx_vel, y_vel, yaw_rate"]
        SensorData["Sensor Data\nDOF states, Body states"]
    end
    
    subgraph "RobotRunnerFSM"
        DesiredStateCommand["DesiredStateCommand\nupdateCommand()"]
        LegController["LegController\nupdateData(), zeroCommand()"]
        StateEstimator["StateEstimator\nupdate()"]
        ControlFSM["ControlFSM\nrunFSM()"]
    end
    
    subgraph "FSM Components"
        CurrentState["Current FSM State\nrun()"]
        StateLogic["State-Specific Logic\ne.g., recovery, locomotion"]
    end
    
    subgraph "Output"
        JointTorques["Joint Torques"]
    end
    
    Commands --> DesiredStateCommand
    SensorData --> |"DOF states"| LegController
    SensorData --> |"Body states"| StateEstimator
    
    DesiredStateCommand --> ControlFSM
    LegController --> ControlFSM
    StateEstimator --> ControlFSM
    
    ControlFSM --> CurrentState
    CurrentState --> StateLogic
    StateLogic --> LegController
    
    LegController --> |"updateCommand()"| JointTorques
```

Sources: [MPC_Controller/robot_runner/RobotRunnerFSM.py:13-71](), [MPC_Controller/robot_runner/RobotRunnerPolicy.py:16-97]()

### Data Flow in Each Control Cycle

In each control cycle, the data flows through the system as follows:

1. Robot state data (joint positions, velocities, body pose) is collected
2. User commands are processed and passed to `DesiredStateCommand`
3. `LegController` and `StateEstimator` are updated with the latest data
4. The Control FSM is run with the updated data
5. The current state's control logic is executed
6. `LegController` computes the required joint torques based on the state's commands
7. Joint torques are applied to the robot

This cycle repeats at the control frequency (typically around 100Hz).

Sources: [MPC_Controller/robot_runner/RobotRunnerFSM.py:46-71](), [test/MPC_terrain_show.py:112-117]()

## Recovery Stand State Example

The `FSM_State_RecoveryStand` provides an excellent example of a complex FSM state implementation. This state helps the robot recover its standing posture from any position, including when the robot is upside down.

### Recovery Stand Sub-States

```mermaid
stateDiagram-v2
    [*] --> FoldLegs: Enter RecoveryStand
    
    FoldLegs --> StandUp: Body not upside down
    FoldLegs --> RollOver: Body upside down
    
    StandUp --> FoldLegs: If body height too low
    RollOver --> FoldLegs: After rollover complete
    
    StandUp --> [*]: Success exit to Locomotion
```

The recovery process uses three sub-states:

1. **FoldLegs**: Folds the legs to a safe position
2. **StandUp**: Extends the legs to lift the body to standing height
3. **RollOver**: Executes a sequence to flip the robot over when it's upside down

Each sub-state has defined joint position targets and timing parameters to ensure smooth motion.

Sources: [MPC_Controller/FSM_states/FSM_State_RecoveryStand.py:12-236]()

## System Integration

When integrated into the complete RL-MPC Locomotion system, the Control FSM serves as the behavior manager that coordinates with both high-level (RL policy) and low-level (MPC locomotion) components.

### Complete System Integration

```mermaid
flowchart TD
    subgraph "Command Input"
        UserCommands["User Commands\nGamepad Input"]
        RLPolicy["RL Policy\nWeightPolicy"]
    end
    
    subgraph "Robot Runner"
        RobotRunner["RobotRunnerFSM/Policy"]
    end
    
    subgraph "State Management"
        ControlFSM["ControlFSM"]
        PassiveState["FSM_State_Passive"]
        RecoveryState["FSM_State_RecoveryStand"]
        LocomotionState["FSM_State_Locomotion"]
    end
    
    subgraph "Controllers"
        ConvexMPC["ConvexMPCLocomotion"]
        LegController["LegController"]
    end
    
    subgraph "State Estimation"
        StateEstimator["StateEstimator"]
    end
    
    subgraph "Robot Model"
        Quadruped["Quadruped Model"]
    end
    
    subgraph "Simulator"
        IsaacGym["Isaac Gym"]
    end
    
    UserCommands --> RobotRunner
    RLPolicy --> RobotRunner
    
    RobotRunner --> ControlFSM
    ControlFSM --> PassiveState
    ControlFSM --> RecoveryState
    ControlFSM --> LocomotionState
    
    LocomotionState --> ConvexMPC
    ConvexMPC --> LegController
    RecoveryState --> LegController
    PassiveState --> LegController
    
    LegController --> IsaacGym
    IsaacGym --> StateEstimator
    
    Quadruped --> StateEstimator
    Quadruped --> LegController
    Quadruped --> ConvexMPC
    
    StateEstimator --> ControlFSM
```

Sources: [MPC_Controller/robot_runner/RobotRunnerFSM.py:1-71](), [MPC_Controller/robot_runner/RobotRunnerPolicy.py:16-97](), [test/MPC_terrain_show.py:72-117]()

## Summary

The Control FSM forms a critical part of the RL-MPC locomotion framework, managing robot behavioral states and ensuring safe transitions between different control modes. Its modular design allows for:

1. Clear separation of different robot behaviors
2. Safe handling of transitions between states
3. Easy addition of new behaviors through new state implementations
4. Integration with both high-level RL policy and low-level MPC locomotion controllers

This state machine architecture enables robust and flexible control of quadruped robots in various conditions, from passive safety to recovery and active locomotion.

Sources: [MPC_Controller/FSM_states/ControlFSM.py:1-196](), [MPC_Controller/FSM_states/FSM_State.py:7-83]()

---

# Page: FSM States

# FSM States

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MPC_Controller/FSM_states/ControlFSM.py](MPC_Controller/FSM_states/ControlFSM.py)
- [MPC_Controller/FSM_states/ControlFSMData.py](MPC_Controller/FSM_states/ControlFSMData.py)
- [MPC_Controller/FSM_states/FSM_State.py](MPC_Controller/FSM_states/FSM_State.py)
- [MPC_Controller/FSM_states/FSM_State_Locomotion.py](MPC_Controller/FSM_states/FSM_State_Locomotion.py)
- [MPC_Controller/FSM_states/FSM_State_Passive.py](MPC_Controller/FSM_states/FSM_State_Passive.py)
- [MPC_Controller/FSM_states/FSM_State_RecoveryStand.py](MPC_Controller/FSM_states/FSM_State_RecoveryStand.py)
- [MPC_Controller/FSM_states/__init__.py](MPC_Controller/FSM_states/__init__.py)
- [MPC_Controller/Parameters.py](MPC_Controller/Parameters.py)
- [MPC_Controller/common/DesiredStateCommand.py](MPC_Controller/common/DesiredStateCommand.py)
- [MPC_Controller/common/Quadruped.py](MPC_Controller/common/Quadruped.py)
- [MPC_Controller/common/StateEstimator.py](MPC_Controller/common/StateEstimator.py)
- [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py](MPC_Controller/convex_MPC/ConvexMPCLocomotion.py)
- [MPC_Controller/math_utils/orientation_tools.py](MPC_Controller/math_utils/orientation_tools.py)
- [MPC_Controller/utils.py](MPC_Controller/utils.py)

</details>



This page documents the Finite State Machine (FSM) states implemented in the RL-MPC Locomotion framework. The FSM is responsible for managing the robot's behavioral states and transitions between different control modes. For information about the overall FSM architecture and implementation, see [Control FSM](#4.1). For details on the MPC controller used in the locomotion state, see [Convex MPC Locomotion](#3.1).

## FSM State Overview

The RL-MPC Locomotion framework implements three primary states that control quadruped behavior:

1. **Passive State**: A safe state where the robot applies minimal control
2. **Recovery Stand State**: Manages robot recovery and standing up
3. **Locomotion State**: Controls the robot's walking behaviors using MPC

Each state follows a common interface but implements specific behaviors and transition logic.

Sources: [MPC_Controller/utils.py:26-30](), [MPC_Controller/FSM_states/ControlFSM.py:40-43]()

## FSM State Hierarchy

The following diagram illustrates the hierarchical relationship between the FSM state classes:

```mermaid
classDiagram
    class FSM_State {
        <<abstract>>
        #_data: ControlFSMData
        +stateName: FSM_StateName
        +nextStateName: FSM_StateName
        +stateString: str
        +transitionDone: bool
        +onEnter()
        +run()
        +onExit()
        +checkTransition()
        +transition()
        +jointPDControl()
        +turnOnAllSafetyChecks()
        +turnOffAllSafetyChecks()
    }

    class FSM_State_Passive {
        +iter: int
        +onEnter()
        +run()
        +onExit()
        +checkTransition()
        +transition()
    }

    class FSM_State_RecoveyrStand {
        +iter: int
        +_state_iter: int
        +_motion_start_iter: int
        +_flag: int
        +fold_jpos: np.ndarray
        +stand_jpos: np.ndarray
        +rolling_jpos: np.ndarray
        +_FoldLegs()
        +_StandUp()
        +_RollOver()
        +_UpsideDown()
        +_SetJPosInterPts()
    }

    class FSM_State_Locomotion {
        +cMPC: ConvexMPCLocomotion
        +iter: int
        +LocomotionControlStep()
        +locomotionSafe()
    }

    FSM_State <|-- FSM_State_Passive
    FSM_State <|-- FSM_State_RecoveyrStand
    FSM_State <|-- FSM_State_Locomotion
```

Sources: [MPC_Controller/FSM_states/FSM_State.py](), [MPC_Controller/FSM_states/FSM_State_Passive.py](), [MPC_Controller/FSM_states/FSM_State_RecoveryStand.py](), [MPC_Controller/FSM_states/FSM_State_Locomotion.py]()

## State Transition Flow

The FSM allows transitions between states based on commands and safety checks. The following diagram shows the possible transitions:

```mermaid
stateDiagram-v2
    [*] --> PASSIVE: Initial State
    
    PASSIVE --> RECOVERY_STAND: Parameters.control_mode = RECOVERY_STAND
    RECOVERY_STAND --> PASSIVE: Parameters.control_mode = PASSIVE
    RECOVERY_STAND --> LOCOMOTION: Parameters.control_mode = LOCOMOTION
    LOCOMOTION --> PASSIVE: Parameters.control_mode = PASSIVE
    LOCOMOTION --> RECOVERY_STAND: locomotionSafe() = false
```

Sources: [MPC_Controller/FSM_states/FSM_State_Passive.py:52-74](), [MPC_Controller/FSM_states/FSM_State_RecoveryStand.py:114-139](), [MPC_Controller/FSM_states/FSM_State_Locomotion.py:54-82]()

## PASSIVE State

The PASSIVE state is designed as a safe, minimal control state where the robot should not perform any significant movements.

### Characteristics:
- Sets all safety checks to false
- Minimal joint control for the first 10 iterations, then no control
- Serves as a safe fallback state

### Implementation:
```python
# Key behaviors from PASSIVE state
if iter < 10:
    # Apply minimal joint positions for initialization
    qDes = np.array([0.0, 0.01, 0.01], dtype=DTYPE).reshape((3,1))
    qdDes = np.zeros((3,1), dtype=DTYPE)
    # Control each leg
    for leg in range(4):
        jointPDControl(leg, qDes, qdDes)
else:
    # Do nothing
    pass
```

Sources: [MPC_Controller/FSM_states/FSM_State_Passive.py:7-86]()

## RECOVERY_STAND State

The RECOVERY_STAND state is responsible for getting the robot into a stable standing position from any initial configuration, including being upside down.

### Recovery Sub-states

```mermaid
stateDiagram-v2
    [*] --> FoldLegs
    
    FoldLegs --> StandUp: Not upside down
    FoldLegs --> RollOver: Upside down
    
    StandUp --> FoldLegs: Body height too low
    RollOver --> FoldLegs: After rollover complete
```

### Sub-state Details:

1. **FoldLegs**: Moves legs to a folded position to prepare for either standing up or rolling over
   - Uses `fold_jpos` joint positions
   - Transitions based on robot orientation

2. **StandUp**: Extends legs to lift the robot body to standing height
   - Uses `stand_jpos` joint positions
   - Returns to FoldLegs if body height remains too low

3. **RollOver**: Executes a rolling motion when the robot is upside down
   - Uses `rolling_jpos` joint positions
   - Returns to FoldLegs after completing the roll

### Key Joint Positions:

| Sub-state | Joint Positions |
|-----------|----------------|
| FoldLegs  | `[0.0, 1.4, -2.7]` for each leg |
| StandUp   | `[0.0, 0.8, -1.6]` for each leg |
| RollOver  | Front: `[1.3, 3.1, -2.77]`, Rear: `[0.0, 1.6, -2.77]` |

Sources: [MPC_Controller/FSM_states/FSM_State_RecoveryStand.py:8-235]()

## LOCOMOTION State

The LOCOMOTION state handles the robot's walking behavior using the Convex MPC controller.

### Characteristics:
- Initializes and runs the ConvexMPCLocomotion controller
- Performs safety checks to ensure proper operation
- Uses the Model Predictive Control (MPC) for generating optimal joint torques

### Safety Checks:
- Maximum roll: 40 degrees
- Maximum pitch: 40 degrees
- Leg z-position must be below hip
- Leg y-position must be within ±0.18m

### Implementation:
The LOCOMOTION state primarily delegates control to the ConvexMPCLocomotion controller:

```python
# Main locomotion control function
def LocomotionControlStep(self):
    self.cMPC.run(self._data)
```

The state monitors safety conditions and triggers a transition to RECOVERY_STAND if unsafe conditions are detected.

Sources: [MPC_Controller/FSM_states/FSM_State_Locomotion.py:11-139](), [MPC_Controller/convex_MPC/ConvexMPCLocomotion.py:24-378]()

## FSM State Lifecycle

Each FSM state implements a common lifecycle pattern with the following methods:

```mermaid
sequenceDiagram
    participant ControlFSM
    participant CurrentState
    participant NextState
    
    ControlFSM->>CurrentState: onEnter()
    loop Normal Operation
        ControlFSM->>CurrentState: checkTransition()
        alt No Transition
            ControlFSM->>CurrentState: run()
        else Transition Required
            ControlFSM->>CurrentState: transition()
            loop Until transitionDone = true
                ControlFSM->>CurrentState: transition()
            end
            ControlFSM->>CurrentState: onExit()
            ControlFSM->>NextState: onEnter()
            Note over ControlFSM,NextState: CurrentState = NextState
        end
    end
```

### Lifecycle Methods:

1. **onEnter()**: Called when entering the state
   - Initializes state-specific variables
   - Resets transition data

2. **run()**: Called on each control iteration
   - Executes the state's main functionality
   - For LOCOMOTION: runs the MPC controller
   - For RECOVERY_STAND: executes the appropriate sub-state
   - For PASSIVE: minimal or no control

3. **checkTransition()**: Determines if a transition should occur
   - Checks Parameters.control_mode for user commands
   - Performs state-specific safety checks

4. **transition()**: Manages the transition process
   - Prepares for exiting the current state
   - Returns true when transition is complete

5. **onExit()**: Called when exiting the state
   - Cleans up state resources
   - Performs final actions before transition

Sources: [MPC_Controller/FSM_states/FSM_State.py:7-83](), [MPC_Controller/FSM_states/ControlFSM.py:78-125]()

## FSM Control Flow

```mermaid
flowchart TD
    subgraph "FSM Implementation"
        FSMInit["Initialize FSM\nwith initial state"]
        RunFSM["Run FSM"]
        CheckMode{"Check\nOperating Mode"}
        RunNormal["Run normal state operations"]
        CheckTransition["Check for state transition"]
        TransitionDetected{"Transition\nDetected?"}
        RunTransition["Run transition logic"]
        TransitionComplete{"Transition\nComplete?"}
        ChangeState["Change current state\nand enter new state"]
    end

    FSMInit --> RunFSM
    RunFSM --> CheckMode
    
    CheckMode -->|"TEST"| RunNormal
    CheckMode -->|"NORMAL"| CheckTransition
    CheckMode -->|"TRANSITIONING"| RunTransition
    
    CheckTransition --> TransitionDetected
    TransitionDetected -->|"No"| RunNormal
    TransitionDetected -->|"Yes"| SetTransitioning["Set mode to TRANSITIONING"]
    
    RunTransition --> TransitionComplete
    TransitionComplete -->|"No"| RunFSM
    TransitionComplete -->|"Yes"| ExitOldState["Exit current state"]
    ExitOldState --> ChangeState
    ChangeState --> SetNormal["Set mode to NORMAL"]
    
    RunNormal --> RunFSM
    SetTransitioning --> RunFSM
    SetNormal --> RunFSM
```

Sources: [MPC_Controller/FSM_states/ControlFSM.py:78-139]()

## Parameters Affecting FSM States

The FSM state machine behavior is controlled by parameters in the Parameters class:

| Parameter | Description | Effect on FSM |
|-----------|-------------|--------------|
| `control_mode` | Current desired FSM state | Determines which state to transition to |
| `operatingMode` | FSM operating mode (TEST, NORMAL) | Controls whether transitions are allowed |
| `FSM_check_safety` | Enable safety checks | Controls whether safety checks are performed |
| `FSM_print_info` | Enable debug printing | Controls verbosity of FSM information |
| `locomotionUnsafe` | Global safety flag | Indicates unsafe locomotion condition |

Sources: [MPC_Controller/Parameters.py:35-48]()

## Integration with Robot Control System

The FSM states interact with other components of the robot control system:

```mermaid
flowchart TB
    subgraph "FSM States"
        FSM_Passive["FSM_State_Passive"]
        FSM_Recovery["FSM_State_RecoveryStand"]
        FSM_Locomotion["FSM_State_Locomotion"]
    end
    
    subgraph "Control Components"
        LegController["LegController"]
        StateEstimator["StateEstimator"]
        DesiredStateCommand["DesiredStateCommand"]
    end
    
    subgraph "MPC System"
        ConvexMPC["ConvexMPCLocomotion"]
        MPCSolver["MPC OSQP Solver"]
        Gait["OffsetDurationGait"]
    end
    
    ControlFSMData["ControlFSMData"] --> FSM_Passive
    ControlFSMData --> FSM_Recovery
    ControlFSMData --> FSM_Locomotion
    
    LegController --> ControlFSMData
    StateEstimator --> ControlFSMData
    DesiredStateCommand --> ControlFSMData
    
    FSM_Locomotion --> ConvexMPC
    ConvexMPC --> MPCSolver
    ConvexMPC --> Gait
    ConvexMPC --> LegController
```

Sources: [MPC_Controller/FSM_states/ControlFSM.py:28-43](), [MPC_Controller/FSM_states/FSM_State_Locomotion.py:17-22]()

---

# Page: Reinforcement Learning

# Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MPC_Controller/robot_runner/__init__.py](MPC_Controller/robot_runner/__init__.py)
- [RL_Environment/WeightPolicy.py](RL_Environment/WeightPolicy.py)
- [RL_Environment/cfg/task/A1.yaml](RL_Environment/cfg/task/A1.yaml)
- [RL_Environment/tasks/__init__.py](RL_Environment/tasks/__init__.py)
- [RL_Environment/tasks/a1.py](RL_Environment/tasks/a1.py)
- [RL_Environment/tasks/aliengo.py](RL_Environment/tasks/aliengo.py)
- [RL_Environment/tasks/base/vec_task.py](RL_Environment/tasks/base/vec_task.py)
- [RL_Environment/tasks/go1.py](RL_Environment/tasks/go1.py)
- [RL_Environment/tasks/legged_config_ppo.py](RL_Environment/tasks/legged_config_ppo.py)
- [RL_Environment/train.py](RL_Environment/train.py)
- [RL_Environment/utils/rsl_rl_utils.py](RL_Environment/utils/rsl_rl_utils.py)

</details>



This page provides a technical overview of the reinforcement learning (RL) components used in the RL-MPC Locomotion framework. It covers the RL environment design, training infrastructure, policy deployment, and the critical integration with the Model Predictive Control (MPC) system. For details about the MPC controller itself, see [MPC Controller](#3), and for information about the finite state machine implementation, see [Finite State Machine](#4).

## Purpose and Role

The RL system serves as the high-level controller in the hierarchical control framework, providing optimized parameters to the low-level MPC controller. Instead of directly generating joint torques, the RL policy produces weights that tune the MPC controller's behavior, leveraging the benefits of both approaches:

- RL provides adaptability and learning from experience
- MPC supplies real-time optimization with model-based constraints

This approach allows the system to maintain control robustness while optimizing for complex locomotion behaviors across different terrains and scenarios.

Sources: [RL_Environment/tasks/aliengo.py:227-268](), [RL_Environment/WeightPolicy.py:94-123]()

## Architecture Overview

### RL System Architecture

```mermaid
flowchart TD
    subgraph "Simulation Environment"
        IsaacGym["Isaac Gym Simulator"]
        RobotTask["Robot Task (Aliengo/Go1/A1)"]
        Rewards["Reward Computation"]
        Reset["Environment Reset"]
        Observations["Observation Collection"]
    end

    subgraph "Training Infrastructure"
        PPO["PPO Algorithm"]
        OnPolicyRunner["On-Policy Runner"]
        Hydra["Hydra Configuration"]
        Checkpoints["Policy Checkpoints"]
    end

    subgraph "Policy Deployment"
        WeightPolicy["Weight Policy"]
        NNInference["Neural Network Inference"]
        MPC["MPC Controller"]
    end

    RobotTask --> Rewards
    RobotTask --> Observations
    RobotTask --> Reset
    RobotTask <--> IsaacGym

    Observations --> PPO
    Rewards --> PPO
    
    PPO <--> OnPolicyRunner
    Hydra --> OnPolicyRunner
    OnPolicyRunner --> Checkpoints
    
    Checkpoints --> WeightPolicy
    Observations --> WeightPolicy
    WeightPolicy --> NNInference
    NNInference --> MPC
```

Sources: [RL_Environment/train.py:30-93](), [RL_Environment/WeightPolicy.py:33-89]()

### RL-MPC Integration

```mermaid
sequenceDiagram
    participant StateEstimator as "State Estimator"
    participant RLPolicy as "RL Policy (ActorCritic)"
    participant MPCController as "MPC Controller"
    participant Simulator as "Isaac Gym Simulator"
    
    Simulator->>StateEstimator: Robot state (position, velocity)
    StateEstimator->>RLPolicy: Observations (robot state, commands)
    RLPolicy->>RLPolicy: Neural network inference
    RLPolicy->>MPCController: MPC parameters (weights)
    MPCController->>MPCController: Solve optimization problem
    MPCController->>Simulator: Joint torques
    Simulator->>Simulator: Apply physics simulation step
```

Sources: [RL_Environment/tasks/aliengo.py:227-268](), [RL_Environment/WeightPolicy.py:94-123]()

## Environment Implementation

The RL environment is implemented using Isaac Gym, a GPU-accelerated physics simulation framework that allows parallel training across multiple environments simultaneously. The environment wraps around robot-specific tasks (Aliengo, Go1, A1) that define the observation space, reward function, and action application.

### Observation Space

Each robot task constructs observations that include:

| Observation Component | Description | Normalization |
|-------|-------------|--------------|
| Base position | Robot base position (x, y, z) | None |
| Base linear velocity | Robot base linear velocity (scaled) | Multiplied by `linearVelocityScale` |
| Base angular velocity | Robot base angular velocity (scaled) | Multiplied by `angularVelocityScale` |
| Commands | Target velocities (x, y, yaw) (scaled) | Multiplied by velocity scales |
| Joint positions | Difference from default positions (scaled) | Multiplied by `dofPositionScale` |
| Joint velocities | Joint velocities (scaled) | Multiplied by `dofVelocityScale` |
| Previous actions | Last actions applied | None |

The observation has a total dimension of 48 components for each robot model.

Sources: [RL_Environment/tasks/aliengo.py:410-444](), [RL_Environment/tasks/go1.py:410-444]()

### Reward Function

The reward function incentivizes the robot to track commanded velocities while minimizing energy consumption and avoiding undesired behaviors:

```mermaid
graph TD
    subgraph "Reward Components"
        Track["Velocity Tracking Rewards"]
        Penalty["Penalty Rewards"]
    end
    
    subgraph "Velocity Tracking"
        LinearXY["Linear XY Velocity Tracking"]
        AngularZ["Angular Z Velocity Tracking"]
    end
    
    subgraph "Penalties"
        LinearZ["Linear Z Velocity Penalty"]
        AngularXY["Angular XY Velocity Penalty"]
        Torque["Torque Usage Penalty"]
        Collision["Knee Collision Penalty"]
    end
    
    Track --> LinearXY
    Track --> AngularZ
    
    Penalty --> LinearZ
    Penalty --> AngularXY
    Penalty --> Torque
    Penalty --> Collision
    
    LinearXY --> Total["Total Reward"]
    AngularZ --> Total
    LinearZ --> Total
    AngularXY --> Total
    Torque --> Total
    Collision --> Total
```

The reward calculation is implemented using JIT-compiled PyTorch functions for performance optimization.

Sources: [RL_Environment/tasks/aliengo.py:357-407](), [RL_Environment/tasks/go1.py:357-407]()

### Environment Reset

The environment is reset when:
- The robot base collides with the ground
- Knee or hip joints collide with objects
- The episode reaches the maximum length

During reset, the environment:
1. Randomizes joint positions and velocities
2. Resets the MPC controller state
3. Resets the robot's root state
4. Assigns new random velocity commands

Sources: [RL_Environment/tasks/aliengo.py:321-349](), [RL_Environment/tasks/go1.py:321-349]()

## Training Process

### Training Infrastructure

The training process uses the PPO (Proximal Policy Optimization) algorithm implemented in the `rsl_rl` package. The `OnPolicyRunner` class handles:

1. Environment interaction and data collection
2. Policy and value function updates
3. Logging and checkpointing
4. Learning rate scheduling

Training is configured through Hydra, allowing for flexible parameter tuning.

Sources: [RL_Environment/train.py:30-93](), [RL_Environment/tasks/legged_config_ppo.py:1-41]()

### Neural Network Architecture

The policy architecture consists of:

```mermaid
flowchart TD
    Obs["Observations (48)"] --> Actor["Actor Network
    Hidden: [512, 256, 128]
    Activation: ELU"]
    
    Obs --> Critic["Critic Network
    Hidden: [512, 256, 128]
    Activation: ELU"]
    
    Actor --> Actions["Actions (12)"]
    Critic --> Value["Value Estimate (1)"]
```

The actor outputs the mean of a Gaussian distribution, with a learned or fixed standard deviation. Actions are then sampled from this distribution during training.

Sources: [RL_Environment/tasks/legged_config_ppo.py:5-9]()

### Training Configuration

Key training hyperparameters include:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Learning rate | 1.0e-3 | Initial learning rate |
| Schedule | Adaptive | Learning rate schedule (adjusts based on KL divergence) |
| Epochs | 5 | Number of policy update epochs per batch |
| Mini-batches | 4 | Number of mini-batches per update |
| Clip parameter | 0.2 | PPO clipping parameter |
| Value loss coefficient | 1.0 | Weight of value function loss |
| Entropy coefficient | 0.01 | Weight of entropy bonus |
| GAE lambda | 0.95 | GAE lambda parameter |
| Discount factor | 0.99 | Reward discount factor |
| Target KL | 0.01 | Target KL divergence for adaptive learning rate |

Sources: [RL_Environment/tasks/legged_config_ppo.py:11-24]()

## Weight Policy

The `WeightPolicy` class handles the deployment of trained policies. Rather than directly generating joint torques, the RL policy outputs parameters that are used to configure the MPC controller.

### Policy Loading and Inference

```mermaid
flowchart LR
    Checkpoint["Policy Checkpoint (.pth)"] --> Load["Load Model"]
    Load --> ActorCritic["ActorCritic Model"]
    
    StateEst["State Estimation"] --> ComputeObs["Compute Observations"]
    Commands["User Commands"] --> ComputeObs
    
    ComputeObs --> Obs["Observation Vector"]
    Obs --> ActorCritic
    ActorCritic --> RawActions["Raw Actions [-1, 1]"]
    
    RawActions --> Rescale["Rescale to MPC Parameters"]
    Rescale --> MPCParams["MPC Parameters"]
    
    MPCParams --> MPCController["MPC Controller"]
```

The `WeightPolicy` class:
1. Loads a trained model checkpoint
2. Processes observations from state estimation
3. Performs neural network inference
4. Rescales the outputs to appropriate MPC parameters
5. Provides these parameters to the MPC controller

Sources: [RL_Environment/WeightPolicy.py:33-161]()

### Integration with MPC

The key integration point between RL and MPC is in the `pre_physics_step` method of robot task classes, where actions from the RL policy are rescaled and provided to the MPC controller:

```python
# Rescale actions from [-1, 1] to MPC parameter range
actions_rescale = torch.mul(self.actions, 
                            torch.tensor(Parameters.MPC_param_scale,
                                        dtype=torch.float,
                                        device=self.device)).add(
                            torch.tensor(Parameters.MPC_param_const,
                                        dtype=torch.float,
                                        device=self.device))

# Convert to CPU for MPC controller
actions_cpu = actions_rescale.detach().cpu().numpy().astype(DTYPE)

# Feed actions into MPC controller for each environment
for idx, controller in enumerate(self.controllers):
    commands = np.concatenate((commands_cpu[idx], actions_cpu[idx], [0.0]), axis=0).astype(DTYPE)
    torques_cpu[idx] = controller.run(dof_state_cpu[idx*self.num_dof:(idx+1)*self.num_dof],
                                      root_states_cpu[idx],
                                      commands)
```

This mechanism allows the RL policy to tune the MPC controller's behavior without directly generating torques.

Sources: [RL_Environment/tasks/aliengo.py:227-268](), [RL_Environment/WeightPolicy.py:94-123]()

## Supported Robot Models

The system supports multiple robot models, each with its own RL task implementation:

1. **Aliengo**: Implementation in `RL_Environment/tasks/aliengo.py`
2. **Go1**: Implementation in `RL_Environment/tasks/go1.py`
3. **A1**: Implementation in `RL_Environment/tasks/a1.py`

Each robot task follows the same general structure but may have robot-specific parameters and configurations.

Sources: [RL_Environment/tasks/__init__.py:1-12]()

## Conclusion

The RL system in this codebase serves as a high-level controller that optimizes MPC parameters for quadruped locomotion. By integrating RL with MPC, the system combines the adaptability of learning-based approaches with the robustness of model-based control. The training process leverages GPU acceleration through Isaac Gym, allowing for efficient parallel simulation of many environments simultaneously.

This hierarchical approach enables the system to achieve complex locomotion behaviors while maintaining stability and control performance across different terrains and scenarios.

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RL_Environment/cfg/task/A1.yaml](RL_Environment/cfg/task/A1.yaml)
- [RL_Environment/cfg/task/Aliengo.yaml](RL_Environment/cfg/task/Aliengo.yaml)
- [RL_Environment/cfg/task/Go1.yaml](RL_Environment/cfg/task/Go1.yaml)
- [RL_Environment/tasks/__init__.py](RL_Environment/tasks/__init__.py)
- [RL_Environment/tasks/a1.py](RL_Environment/tasks/a1.py)
- [RL_Environment/tasks/aliengo.py](RL_Environment/tasks/aliengo.py)
- [RL_Environment/tasks/go1.py](RL_Environment/tasks/go1.py)

</details>



This page details the reinforcement learning (RL) environment implementation in the RL-MPC Locomotion framework. It explains how robot tasks are defined, how rewards are structured, and how the environment interfaces with the Isaac Gym simulation backend. For information about the training process, see [Training Process](#5.3), and for details on how trained policies are used, see [Weight Policy](#5.2).

## Environment Architecture Overview

The RL environment serves as the training ground for locomotion policies that will ultimately provide weights to the MPC controller. It's built on Isaac Gym's GPU-accelerated simulation capabilities to train policies efficiently through parallel simulation.

```mermaid
flowchart TB
    subgraph "Task Implementation"
        VecTask["VecTask Base Class"]
        TaskClasses["Robot Task Classes<br>(Aliengo, Go1, A1)"]
        RewardFn["Reward Functions<br>(compute_robot_reward)"]
        ObsFn["Observation Functions<br>(compute_robot_observations)"]
        
        VecTask --> TaskClasses
        TaskClasses --> RewardFn
        TaskClasses --> ObsFn
    end
    
    subgraph "Configuration System"
        YAMLConfig["YAML Configuration Files<br>(Aliengo.yaml, Go1.yaml, A1.yaml)"]
        HydraConfig["Hydra Configuration System"]
        
        HydraConfig --> YAMLConfig
        YAMLConfig --> TaskClasses
    end
    
    subgraph "Simulation"
        IsaacGym["Isaac Gym Physics Engine"]
        SimParams["Simulation Parameters"]
        
        TaskClasses --> IsaacGym
        YAMLConfig --> SimParams
        SimParams --> IsaacGym
    end

    classDef main font-weight:bold;
    class TaskClasses,IsaacGym main;
```

Sources:
- [RL_Environment/tasks/aliengo.py:22-127]()
- [RL_Environment/tasks/go1.py:22-127]()
- [RL_Environment/cfg/task/Aliengo.yaml:1-112]()

## Task Classes and Inheritance

The environment setup is built around a hierarchical task structure where robot-specific tasks inherit from a common base class.

```mermaid
classDiagram
    class VecTask {
        <<Base Class>>
        +create_sim()
        +step()
        +reset()
    }
    
    class Aliengo {
        +__init__(cfg, sim_device, graphics_device_id, headless)
        +create_sim()
        +_create_ground_plane()
        +_create_envs()
        +pre_physics_step(actions)
        +post_physics_step()
        +compute_reward(actions)
        +compute_observations()
        +reset_idx(env_ids)
    }
    
    class Go1 {
        +Similar methods as Aliengo
    }
    
    class A1Task {
        +Similar methods as Aliengo
    }
    
    VecTask <|-- Aliengo
    VecTask <|-- Go1
    VecTask <|-- A1Task
    
    note for Aliengo "Robot-specific task for the Aliengo quadruped"
    note for Go1 "Robot-specific task for the Go1 quadruped"
    note for A1Task "Robot-specific task for the A1 quadruped"
```

Sources:
- [RL_Environment/tasks/__init__.py:1-12]()
- [RL_Environment/tasks/aliengo.py:22-24]()
- [RL_Environment/tasks/go1.py:22-24]()
- [RL_Environment/tasks/a1.py:22-24]()

## Environment Initialization

When a task class is instantiated, it goes through several initialization steps to prepare the simulation environment and robot models.

```mermaid
flowchart TB
    Init["__init__()"]
    LoadConfig["Load configuration parameters"]
    CreateSim["Create simulation (create_sim())"]
    GroundPlane["Create ground plane"]
    CreateEnvs["Create environments and robot actors"]
    GymTensors["Initialize Gym state tensors"]
    ResetEnvs["Reset all environments"]
    
    Init --> LoadConfig
    LoadConfig --> CreateSim
    CreateSim --> GroundPlane
    GroundPlane --> CreateEnvs
    CreateEnvs --> GymTensors
    GymTensors --> ResetEnvs
    
    subgraph "Configuration Parameters"
        NormScales["Normalization scales"]
        RewardScales["Reward scales"]
        CommandRanges["Command velocity ranges"]
        PhysicsParams["Physics parameters"]
    end
    
    LoadConfig --> NormScales
    LoadConfig --> RewardScales
    LoadConfig --> CommandRanges
    LoadConfig --> PhysicsParams
```

Sources:
- [RL_Environment/tasks/aliengo.py:24-127]()
- [RL_Environment/tasks/aliengo.py:129-226]()

## Environment Configuration

The environment is configured through YAML files that define parameters for robot initialization, rewards, control, and physics simulation.

| Parameter Category | Description | Example Parameters |
|-------------------|-------------|-------------------|
| Base Initialization | Initial pose and velocity state | `pos: [0.0, 0.0, 0.4]`, `rot: [0.0, 0.0, 0.0, 1.0]` |
| Command Ranges | Min/max values for velocity commands | `linear_x: [-2.5, 2.5]`, `yaw: [-2.5, 2.5]` |
| Control Parameters | Action scaling and motor control | `stiffness: 0.0`, `actionScale: 0.5` |
| Default Joint Angles | Target angles when action is zero | `FL_hip_joint: 0.0`, `FL_calf_joint: -1.6` |
| Reward Scales | Weights for different reward components | `linearVelocityXYRewardScale: 1.0` |
| Normalization | Scales for observation normalization | `linearVelocityScale: 1` |
| Simulation | Physics engine parameters | `dt: 0.01`, `substeps: 2` |

Sources:
- [RL_Environment/cfg/task/Aliengo.yaml:1-112]()
- [RL_Environment/cfg/task/Go1.yaml:1-112]()
- [RL_Environment/cfg/task/A1.yaml:1-112]()

## Ground Plane and Environment Creation

The environment can be created with either a flat ground plane or randomized uneven terrain, depending on configuration.

```mermaid
flowchart TB
    subgraph "Ground Plane Creation"
        FlatCheck["Check Parameters.flat_ground"]
        CreateFlat["Create flat ground plane<br>with friction parameters"]
        CreateTerrain["Create random uniform terrain"]
        
        FlatCheck -->|True| CreateFlat
        FlatCheck -->|False| CreateTerrain
    end
    
    subgraph "Environment Creation"
        LoadAsset["Load robot URDF asset"]
        ConfigureAsset["Configure asset options"]
        CreateActors["Create actors in environments"]
        InitControllers["Initialize MPC controllers<br>if bridge_MPC_to_RL=True"]
        
        LoadAsset --> ConfigureAsset
        ConfigureAsset --> CreateActors
        CreateActors --> InitControllers
    end
```

Sources:
- [RL_Environment/tasks/aliengo.py:135-143]()
- [RL_Environment/tasks/aliengo.py:145-226]()

## Observation and Reward Structure

The environment provides observations to the policy and calculates rewards based on the robot's performance.

### Observation Structure

The observation vector contains information about the robot's state, allowing the policy to make informed decisions. The same structure is used across all robot types.

| Component | Description | Dimensions |
|-----------|-------------|------------|
| Base Position | Position of the robot's base | 3 |
| Base Linear Velocity | Linear velocity in robot's frame | 3 |
| Base Angular Velocity | Angular velocity in robot's frame | 3 |
| Command Velocities | Target velocities (x, y, yaw) | 3 |
| Joint Positions | Current joint angles (normalized) | 12 |
| Joint Velocities | Current joint velocities (normalized) | 12 |
| Previous Actions | Last actions taken by the policy | 12 |
| **Total Size** | | **48** |

Sources:
- [RL_Environment/tasks/aliengo.py:300-319]()
- [RL_Environment/tasks/aliengo.py:410-444]()

### Reward Components

The reward function incentivizes desired behaviors and penalizes undesired ones.

```mermaid
flowchart LR
    subgraph "Positive Rewards"
        VelXY["Linear Velocity XY<br>Tracking"]
        VelZ["Angular Velocity Z<br>Tracking"]
    end
    
    subgraph "Negative Rewards (Penalties)"
        LinVelZ["Linear Velocity Z<br>(Jumping)"]
        AngVelXY["Angular Velocity XY<br>(Rolling/Pitching)"]
        Collision["Knee Collision"]
        Torque["Torque Usage"]
    end
    
    TotalReward["Total Reward"]
    
    VelXY --> TotalReward
    VelZ --> TotalReward
    LinVelZ --o TotalReward
    AngVelXY --o TotalReward
    Collision --o TotalReward
    Torque --o TotalReward
```

Sources:
- [RL_Environment/tasks/aliengo.py:283-298]()
- [RL_Environment/tasks/aliengo.py:357-407]()
- [RL_Environment/cfg/task/Aliengo.yaml:58-69]()

### Reset Conditions

The environment automatically resets under certain conditions:

1. Base collision (robot falling)
2. Knee collision 
3. Hip collision
4. Timeout (episode length exceeded)

Sources:
- [RL_Environment/tasks/aliengo.py:400-405]()

## Environment Step Flow

Each environment step processes actions, computes physics, and updates observations and rewards.

```mermaid
sequenceDiagram
    participant Policy as "RL Policy"
    participant Env as "Environment (Task Class)"
    participant Physics as "Isaac Gym Physics"
    participant MPC as "MPC Controller (if bridge_MPC_to_RL=True)"
    
    Policy->>Env: Actions
    
    Note over Env: pre_physics_step()
    
    alt bridge_MPC_to_RL = True
        Env->>MPC: Process actions through MPC
        MPC->>Env: Return torques
    else
        Env->>Env: Calculate torques directly
    end
    
    Env->>Physics: Apply torques
    Physics->>Physics: Simulate physics step
    
    Note over Env: post_physics_step()
    
    Env->>Env: compute_observations()
    Env->>Env: compute_reward()
    
    Env->>Policy: Observations, Rewards, Done flags
```

Sources:
- [RL_Environment/tasks/aliengo.py:227-281]()

## MPC Integration

The environment can be configured to use the MPC controller during training, providing a bridge between RL and MPC components.

```mermaid
flowchart TB
    subgraph "Standard RL Training"
        Actions["Policy Actions<br>(-1 to 1)"]
        Torques["Direct Torque Calculation<br>PD Controller"]
    end
    
    subgraph "MPC Bridge Training"
        ActionsRL["Policy Actions<br>(-1 to 1)"]
        ActionRescale["Rescale Actions<br>to MPC Parameters"]
        MPCController["MPC Controller"]
        TorquesMPC["MPC-Generated Torques"]
    end
    
    Actions --> Torques
    ActionsRL --> ActionRescale
    ActionRescale --> MPCController
    MPCController --> TorquesMPC
    
    note "Controlled by Parameters.bridge_MPC_to_RL flag"
```

Sources:
- [RL_Environment/tasks/aliengo.py:229-271]()

## Environment Reset

The environment provides a method to reset specific environments, which is used both for initial setup and when a termination condition is met.

1. Randomize joint positions and velocities
2. Reset MPC controllers if using bridge mode
3. Reset robot root states
4. Randomize command velocities
5. Reset progress and status buffers

Sources:
- [RL_Environment/tasks/aliengo.py:321-349]()

## Supported Robot Models

The environment currently supports three quadruped robot models, each with its own task implementation but sharing the same basic structure.

| Robot Model | Task Class | Configuration File |
|-------------|------------|-------------------|
| Aliengo | `Aliengo` | `Aliengo.yaml` |
| Go1 | `Go1` | `Go1.yaml` |
| A1 | `A1Task` | `A1.yaml` |

All three robot models use the same observation space (48 dimensions) and action space (12 dimensions, representing the 12 actuated joints).

Sources:
- [RL_Environment/tasks/__init__.py:1-12]()
- [RL_Environment/tasks/aliengo.py:66-67]()
- [RL_Environment/tasks/go1.py:66-67]()
- [RL_Environment/tasks/a1.py:66-67]()

---

# Page: Weight Policy

# Weight Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MPC_Controller/common/LegController.py](MPC_Controller/common/LegController.py)
- [MPC_Controller/robot_runner/__init__.py](MPC_Controller/robot_runner/__init__.py)
- [README.md](README.md)
- [RL_Environment/WeightPolicy.py](RL_Environment/WeightPolicy.py)
- [RL_Environment/tasks/base/vec_task.py](RL_Environment/tasks/base/vec_task.py)
- [RL_Environment/tasks/legged_config_ppo.py](RL_Environment/tasks/legged_config_ppo.py)
- [RL_Environment/train.py](RL_Environment/train.py)
- [RL_Environment/utils/rsl_rl_utils.py](RL_Environment/utils/rsl_rl_utils.py)
- [RL_MPC_Locomotion.py](RL_MPC_Locomotion.py)

</details>



## Overview

The Weight Policy is a critical component in the RL-MPC Locomotion system that bridges the gap between Reinforcement Learning (RL) and Model Predictive Control (MPC). It loads a trained neural network policy and transforms its outputs into weight parameters for the MPC controller, creating a hierarchical control scheme where RL operates at a higher level by providing optimized weights to the lower-level MPC controller.

For information about the training process that produces these policies, see [Training Process](#5.3).

Sources: [README.md:101-107](), [RL_Environment/WeightPolicy.py:33-44]()

## Position in System Architecture

The Weight Policy sits at a strategic position in the control hierarchy. It takes state observations from the robot and produces MPC controller parameters that have been learned through RL training.

```mermaid
flowchart LR
    subgraph "Training Phase"
        Train["train.py"]
        RLEnv["RL Environment"]
        PPO["PPO Algorithm"]
        Checkpoint["Policy Checkpoint (.pth)"]
    end
    
    subgraph "Deployment Phase"
        StateEst["State Estimator"]
        WeightPol["WeightPolicy"]
        MPCCtrl["MPC Controller"]
        LegCtrl["Leg Controller"]
        Robot["Robot/Simulation"]
    end
    
    Train --> RLEnv
    RLEnv --> PPO
    PPO --> Checkpoint
    
    Checkpoint --> |"Load"| WeightPol
    StateEst --> |"Robot State"| WeightPol
    WeightPol --> |"MPC Parameters"| MPCCtrl
    MPCCtrl --> |"Foot Forces/Positions"| LegCtrl
    LegCtrl --> |"Joint Torques"| Robot
    Robot --> StateEst
```

Sources: [README.md:9-11](), [RL_MPC_Locomotion.py:18-19](), [RL_MPC_Locomotion.py:67-69]()

## Implementation

The `WeightPolicy` class is implemented in [RL_Environment/WeightPolicy.py]() and provides the functionality to load a trained policy and use it to generate MPC weights at runtime.

### Class Structure

```mermaid
classDiagram
    class WeightPolicy {
        +device: str
        +num_obs: int
        +num_actions: int
        +lin_vel_scale: float
        +ang_vel_scale: float
        +dof_pos_scale: float
        +dof_vel_scale: float
        +actor_critic: ActorCritic
        +policy: function
        +obs: Tensor
        +__init__(task, checkpoint, num_envs)
        +step(): numpy.ndarray
        +compute_observations(dof_states, se_result, _commands, _actions)
        -_preproc_obs(obs_batch): Tensor
        -_rescale_actions(low, high, action): Tensor
    }
```

Sources: [RL_Environment/WeightPolicy.py:33-161]()

### Initialization and Policy Loading

When initialized, the `WeightPolicy` class:

1. Sets up observation and action dimensions (48 and 12 by default)
2. Initializes Hydra configuration to load the correct checkpoint
3. Sets up scaling parameters for observations and actions
4. Creates and loads the actor-critic neural network model
5. Prepares the inference function for policy execution

```python
# Simplified initialization flow
self.actor_critic = ActorCritic(self.num_obs, self.num_obs, self.num_actions, **policy_cfg).to(self.device)
loaded_dict = torch.load(checkpoint)
self.actor_critic.load_state_dict(loaded_dict['model_state_dict'])
self.actor_critic.eval()
self.policy = self.actor_critic.act_inference
```

Sources: [RL_Environment/WeightPolicy.py:33-92]()

### Observation Processing

The `compute_observations` method transforms raw robot state data into the normalized observation vector expected by the neural network:

1. Takes the robot's state information (linear/angular velocity, joint positions, etc.)
2. Scales values using the configured scaling factors
3. Concatenates data into a unified observation vector
4. Converts to a PyTorch tensor for the neural network

Sources: [RL_Environment/WeightPolicy.py:125-145]()

### Action Generation

The `step` method produces MPC parameters from the current observation:

1. Preprocesses the observation tensor
2. Runs the policy inference to get raw actions
3. Clips actions to the valid range ([-1, 1])
4. Rescales the normalized actions to the actual parameter ranges used by the MPC controller
5. Returns the parameters as a numpy array

Sources: [RL_Environment/WeightPolicy.py:94-123]()

## Integration with MPC Controller

The Weight Policy integrates with the MPC controller through the `RobotRunnerPolicy` class, which is a specialized version of the robot runner that uses the Weight Policy to provide parameters to the MPC controller.

```mermaid
sequenceDiagram
    participant RL_MPC as "RL_MPC_Locomotion.py"
    participant RRP as "RobotRunnerPolicy"
    participant WP as "WeightPolicy"
    participant MPC as "MPCController"
    participant LC as "LegController"
    
    RL_MPC->>+RRP: init(checkpoint)
    RRP->>+WP: init(checkpoint)
    WP-->>-RRP: initialized
    RRP-->>-RL_MPC: initialized
    
    loop Every control step
        RL_MPC->>+RRP: run(dof_states, body_states, commands)
        RRP->>+WP: compute_observations(dof_states, state_estimate, commands, actions)
        WP-->>-RRP: observation tensor
        RRP->>+WP: step()
        WP-->>-RRP: MPC parameters
        RRP->>+MPC: updateMPCweights(parameters)
        MPC->>MPC: computeContactForces()
        MPC->>LC: updateCommand(forces, positions)
        LC-->>MPC: legTorques
        MPC-->>-RRP: legTorques
        RRP-->>-RL_MPC: legTorques
    end
```

Sources: [RL_MPC_Locomotion.py:67-74](), [RL_MPC_Locomotion.py:96-101]()

## Observation and Action Spaces

### Observation Space

The observation vector (48 dimensions) contains:

| Component | Dimensions | Description | Scaling Factor |
|-----------|------------|-------------|----------------|
| Base Linear Velocity | 3 | Robot body velocity in local frame | linearVelocityScale |
| Base Angular Velocity | 3 | Robot angular velocity in local frame | angularVelocityScale |
| Projected Gravity | 3 | Gravity vector in yaw-adjusted frame | - |
| Commands | 3 | Desired velocity and angular velocity | lin/ang velocity scales |
| Joint Positions | 12 | Current angles of all 12 joints | dofPositionScale |
| Joint Velocities | 12 | Current velocities of all 12 joints | dofVelocityScale |
| Previous Actions | 12 | Actions from previous step | - |

Sources: [RL_Environment/WeightPolicy.py:125-145]()

### Action Space

The action vector (12 dimensions) contains the weight parameters for the MPC controller. These are normalized to [-1, 1] during training and then rescaled to the actual parameter ranges using:

```python
actions_rescale = torch.mul(current_action, 
                            torch.tensor(Parameters.MPC_param_scale, dtype=torch.float, device=self.device)
                           ).add(torch.tensor(Parameters.MPC_param_const, dtype=torch.float, device=self.device))
```

Sources: [RL_Environment/WeightPolicy.py:111-123]()

## Usage

To run the system using a trained weight policy:

1. Ensure the `bridge_MPC_to_RL` parameter is set to `False` in `MPC_Controller/Parameters.py`
2. Run the MPC Locomotion script with the Policy mode and a checkpoint path:

```bash
python RL_MPC_Locomotion.py --robot=Aliengo --mode=Policy --checkpoint=path/to/checkpoint
```

If no checkpoint is provided, the system will attempt to load the latest trained model.

Sources: [README.md:73-79](), [RL_MPC_Locomotion.py:15-20](), [RL_MPC_Locomotion.py:69]()

## Technical Details

### Neural Network Structure

The policy uses an Actor-Critic architecture with the following structure:

| Component | Layers | Activation |
|-----------|--------|------------|
| Actor | [512, 256, 128] | ELU |
| Critic | [512, 256, 128] | ELU |

The network is defined and loaded using the PPO algorithm's infrastructure from the `rsl_rl` package.

Sources: [RL_Environment/tasks/legged_config_ppo.py:5-9](), [RL_Environment/WeightPolicy.py:64-88]()

### Policy Inference Timing

The policy includes an optional timing feature to measure inference performance:

```python
t_start = time.time()
with torch.no_grad():
    current_action = self.policy(obs.detach())
if Parameters.policy_print_time:
    print("Model Inference Time: {:.5f}".format(time.time()-t_start))
```

This can be useful for ensuring that the policy inference is fast enough for real-time control.

Sources: [RL_Environment/WeightPolicy.py:98-102]()

---

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MPC_Controller/robot_runner/__init__.py](MPC_Controller/robot_runner/__init__.py)
- [RL_Environment/WeightPolicy.py](RL_Environment/WeightPolicy.py)
- [RL_Environment/cfg/task/A1.yaml](RL_Environment/cfg/task/A1.yaml)
- [RL_Environment/tasks/__init__.py](RL_Environment/tasks/__init__.py)
- [RL_Environment/tasks/a1.py](RL_Environment/tasks/a1.py)
- [RL_Environment/tasks/aliengo.py](RL_Environment/tasks/aliengo.py)
- [RL_Environment/tasks/base/vec_task.py](RL_Environment/tasks/base/vec_task.py)
- [RL_Environment/tasks/go1.py](RL_Environment/tasks/go1.py)
- [RL_Environment/tasks/legged_config_ppo.py](RL_Environment/tasks/legged_config_ppo.py)
- [RL_Environment/train.py](RL_Environment/train.py)
- [RL_Environment/utils/rsl_rl_utils.py](RL_Environment/utils/rsl_rl_utils.py)
- [images/MPC_Sim2Real.gif](images/MPC_Sim2Real.gif)
- [images/MPC_Stair_Demo.gif](images/MPC_Stair_Demo.gif)
- [images/RL_MPC_Compare.gif](images/RL_MPC_Compare.gif)
- [images/RL_Paraller_16.gif](images/RL_Paraller_16.gif)

</details>



This page documents the training process for the reinforcement learning policy that provides weights to the Model Predictive Control (MPC) controller in the RL-MPC hierarchical locomotion framework. The training uses Isaac Gym for highly parallelized physics simulation, enabling efficient policy learning for quadruped robots.

For information about how the trained policy is used in the system, see [Weight Policy](#5.2).

## Training Architecture

The training infrastructure consists of multiple components working together to efficiently train policies that can be used by the MPC controller:

```mermaid
graph TD
    subgraph "Configuration" 
        HydraConfig["Hydra Configuration"]
        PPOConfig["LeggedCfgPPO"]
    end
    
    subgraph "Training Infrastructure"
        OnPolicyRunner["OnPolicyRunner"]
        RobotTask["Robot Task (Aliengo/Go1/A1)"]
        IsaacGym["Isaac Gym Simulator"]
        Checkpoint["Policy Checkpoint (.pth)"]
    end
    
    subgraph "Policy Deployment"
        WeightPolicy["WeightPolicy"]
        MPC["MPC Controller"]
    end
    
    HydraConfig -->|"configures"| OnPolicyRunner
    PPOConfig -->|"PPO parameters"| OnPolicyRunner
    OnPolicyRunner -->|"runs"| RobotTask
    RobotTask -->|"simulates in"| IsaacGym
    OnPolicyRunner -->|"saves"| Checkpoint
    Checkpoint -->|"loads"| WeightPolicy
    WeightPolicy -->|"weights"| MPC
```

Sources:
- [RL_Environment/train.py:4-18]()
- [RL_Environment/tasks/__init__.py:7-12]()
- [RL_Environment/WeightPolicy.py:33-43]()

## Training Process Flow

The following diagram illustrates the training workflow from initialization to policy checkpoint creation:

```mermaid
flowchart TD
    Start["Start Training"] --> ConfigSetup["Setup Hydra Config"]
    ConfigSetup --> EnvCreate["Create Robot Environment"]
    EnvCreate --> RunnerCreate["Create OnPolicyRunner"]
    RunnerCreate --> CheckpointCheck{"Checkpoint\nExists?"}
    
    CheckpointCheck -- "Yes" --> LoadCheckpoint["Load Policy from Checkpoint"]
    CheckpointCheck -- "No" --> StartTraining["Initialize New Policy"]
    
    LoadCheckpoint --> StartTraining
    StartTraining --> TrainLoop["Training Loop"]
    
    TrainLoop --> CollectData["Collect Data in Parallel Environments"]
    CollectData --> ComputeRewards["Compute Rewards"]
    ComputeRewards --> UpdatePolicy["Update Policy with PPO"]
    UpdatePolicy --> CheckProgress{"Max Iterations\nReached?"}
    
    CheckProgress -- "No" --> TrainLoop
    CheckProgress -- "Yes" --> SavePolicy["Save Policy Checkpoint"]
    SavePolicy --> End["End Training"]
```

The training process starts with setting up Hydra configuration in the `launch_hydra` function, creating a robot environment based on the configuration, and initializing the PPO runner. If a checkpoint exists, it loads the policy; otherwise, it starts training from scratch.

Sources:
- [RL_Environment/train.py:30-93]()

## Training Configuration

### Hydra Configuration System

The training system uses Hydra to manage configurations. This allows for hierarchical configuration with overrides through command-line arguments. The main configuration elements include:

1. **Simulation parameters** - Physics engine settings, timestep, gravity, etc.
2. **Environment parameters** - Number of environments, spacing, robot initialization
3. **Task-specific parameters** - Robot-specific settings for Aliengo, Go1, or A1
4. **Training parameters** - PPO hyperparameters, learning rates, etc.

### PPO Algorithm Configuration

The PPO training algorithm is configured through the `LeggedCfgPPO` class:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `actor_hidden_dims` | `[512, 256, 128]` | Neural network architecture for the policy |
| `critic_hidden_dims` | `[512, 256, 128]` | Neural network architecture for the value function |
| `activation` | `'elu'` | Activation function |
| `learning_rate` | `1.0e-3` | Learning rate for policy updates |
| `clip_param` | `0.2` | PPO clipping parameter for policy loss |
| `entropy_coef` | `0.01` | Entropy bonus coefficient |
| `num_learning_epochs` | `5` | Epochs per batch of data |
| `num_mini_batches` | `4` | Mini-batches per epoch |
| `gamma` | `0.99` | Discount factor |
| `lam` | `0.95` | GAE lambda parameter |
| `max_iterations` | `5000` | Maximum training iterations |

Sources:
- [RL_Environment/tasks/legged_config_ppo.py:2-41]()
- [RL_Environment/cfg/task/A1.yaml:1-112]()

## Task Environment Implementation

The training environments are implemented as vectorized tasks that inherit from the `VecTask` base class, which enables parallel simulation of multiple environments.

```mermaid
classDiagram
    class Env {
        <<abstract>>
        +num_envs: int
        +num_observations: int
        +num_actions: int
        +step(actions)
        +reset()
    }
    
    class VecTask {
        +sim: gymapi.Sim
        +gym: gymapi.Gym
        +create_sim()
        +pre_physics_step(actions)
        +post_physics_step()
    }
    
    class Aliengo {
        +controllers: list
        +robotType: RobotType.ALIENGO
        +_create_envs(num_envs, spacing, num_per_row)
        +compute_reward(actions)
        +compute_observations()
    }
    
    class Go1 {
        +controllers: list
        +robotType: RobotType.GO1
        +_create_envs(num_envs, spacing, num_per_row)
        +compute_reward(actions)
        +compute_observations()
    }
    
    class A1Task {
        +controllers: list
        +robotType: RobotType.A1
        +_create_envs(num_envs, spacing, num_per_row)
        +compute_reward(actions)
        +compute_observations()
    }
    
    Env <|-- VecTask
    VecTask <|-- Aliengo
    VecTask <|-- Go1
    VecTask <|-- A1Task
```

### Observation and Action Space

Each robot task defines specific observation and action spaces:

**Observations (48-dimensional vector):**
- Base position (3D)
- Base linear velocity (3D)
- Base angular velocity (3D)
- Command velocities (3D)
- Joint positions (12D)
- Joint velocities (12D)
- Previous actions (12D)

**Actions (12-dimensional vector):**
- Control parameters for the MPC controller

Sources:
- [RL_Environment/tasks/base/vec_task.py:140-224]()
- [RL_Environment/tasks/aliengo.py:22-127]()
- [RL_Environment/tasks/go1.py:22-127]()
- [RL_Environment/tasks/a1.py:22-127]()

### Reward Function

The reward function is a key component that guides the learning process. It is implemented as a JIT-compiled function for efficiency and includes:

1. **Velocity tracking rewards**
   - Linear velocity XY tracking reward: `exp(-lin_vel_error/0.25)`
   - Angular velocity Z tracking reward: `exp(-ang_vel_error/0.25)`

2. **Penalty terms**
   - Linear velocity Z (vertical): Penalizes unwanted vertical motion
   - Angular velocity XY: Penalizes unwanted roll and pitch
   - Torque usage: Encourages energy efficiency
   - Collision penalties: Penalizes knee and hip collisions

The environment resets when the robot falls, when collisions are detected, or when the maximum episode length is reached.

Sources:
- [RL_Environment/tasks/aliengo.py:357-407]()
- [RL_Environment/tasks/go1.py:357-407]()
- [RL_Environment/tasks/a1.py:357-407]()

## Parallelized Training with Isaac Gym

A key feature of the training system is the use of Isaac Gym for highly parallelized physics simulation. This drastically speeds up the data collection process by simulating multiple robot environments simultaneously.

### Environment Creation

The `_create_envs` method instantiates multiple parallel environments:

```python
def _create_envs(self, num_envs, spacing, num_per_row):
    # ... asset loading ...
    self.actor_handles = []
    self.envs = []
    self.controllers = []
    
    for i in range(self.num_envs):
        # create env instance
        env_ptr = self.gym.create_env(self.sim, env_lower, env_upper, num_per_row)
        robot_handle = self.gym.create_actor(env_ptr, robot_asset, start_pose, "robot", i, 1, 0)
        self.envs.append(env_ptr)
        self.actor_handles.append(robot_handle)
        
        if Parameters.bridge_MPC_to_RL:
            # Create MPC controllers for each environment
            robotRunner = RobotRunnerMin()
            robotRunner.init(self.robotType)
            self.controllers.append(robotRunner)
```

### MPC-RL Bridge During Training

A unique feature of this system is the integration of MPC during the training process. When the `Parameters.bridge_MPC_to_RL` flag is enabled, the RL actions don't directly control the robot's joints. Instead, they provide parameters to the MPC controller, which then calculates appropriate torques:

```python
if Parameters.bridge_MPC_to_RL:
    # Rescale actions from [-1,1] to MPC parameter range
    actions_rescale = torch.mul(self.actions, 
                              torch.tensor(Parameters.MPC_param_scale,
                              dtype=torch.float, device=self.device)).add(
                              torch.tensor(Parameters.MPC_param_const,
                              dtype=torch.float, device=self.device))
    
    # Convert to CPU for MPC processing
    actions_cpu = actions_rescale.detach().cpu().numpy().astype(DTYPE)
    # ... other state conversions ...
    
    # Run MPC for each environment
    for idx, controller in enumerate(self.controllers):
        commands = np.concatenate((commands_cpu[idx], actions_cpu[idx], [0.0]), axis=0)
        torques_cpu[idx] = controller.run(dof_state_cpu[idx*self.num_dof:(idx+1)*self.num_dof],
                                         root_states_cpu[idx],
                                         commands)
    
    # Apply the resulting torques
    torques_gpu = torch.from_numpy(torques_cpu.astype(np.float32)).to(self.device)
    self.torques = torques_gpu
    self.gym.set_dof_actuation_force_tensor(self.sim, gymtorch.unwrap_tensor(self.torques))
```

This bridge enables the hierarchical control approach where RL learns to provide optimal parameters to the MPC controller.

Sources:
- [RL_Environment/tasks/aliengo.py:145-216]()
- [RL_Environment/tasks/aliengo.py:229-263]()
- [RL_Environment/train.py:92]()

## Policy Deployment

After training, the policy is saved as a checkpoint file (`.pth`) which can be loaded by the `WeightPolicy` class to provide weights to the MPC controller during deployment.

```mermaid
flowchart TD
    TrainedPolicy["Trained Policy (.pth)"] --> LoadPolicy["WeightPolicy.__init__()"]
    StateEstimator["State Estimator"] --> ObsComputation["WeightPolicy.compute_observations()"]
    ObsComputation --> PolicyInference["WeightPolicy.step()"]
    LoadPolicy --> PolicyInference
    PolicyInference --> ActionRescale["Rescale Actions for MPC"]
    ActionRescale --> MPCController["RobotRunner.run()"]
    MPCController --> Torques["Joint Torques"]
```

The `WeightPolicy` class handles:

1. **Loading the trained model** - Loads the neural network weights from a checkpoint file
2. **Observation processing** - Converts robot state to neural network input format
3. **Policy inference** - Runs the neural network to get action outputs
4. **Action rescaling** - Converts network outputs to MPC parameters

This process creates a seamless integration between the learned policy and the MPC controller, forming a hierarchical control system.

Sources:
- [RL_Environment/WeightPolicy.py:33-88]()
- [RL_Environment/WeightPolicy.py:94-123]()

## Policy Architecture

The neural network policy architecture used in training is an actor-critic structure with:

1. **Actor Network**:
   - Hidden layers: [512, 256, 128]
   - ELU activation
   - Output: 12-dimensional action vector

2. **Critic Network**:
   - Hidden layers: [512, 256, 128]
   - ELU activation
   - Output: Value estimate (scalar)

This architecture is defined in the `LeggedCfgPPO` class and instantiated during the training process.

Sources:
- [RL_Environment/tasks/legged_config_ppo.py:5-8]()

## Conclusion

The training process in this system leverages Isaac Gym's parallelized physics simulation to efficiently train policies for quadruped robots. The unique integration of MPC during training through the MPC-RL bridge enables the hierarchical control approach, where the RL policy learns to provide optimal parameters to the MPC controller. After training, the policy is deployed through the `WeightPolicy` class, which connects it to the MPC controller for real-time robot control.

---

# Page: Robot Models

# Robot Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RL_Environment/cfg/task/A1.yaml](RL_Environment/cfg/task/A1.yaml)
- [RL_Environment/tasks/__init__.py](RL_Environment/tasks/__init__.py)
- [RL_Environment/tasks/a1.py](RL_Environment/tasks/a1.py)
- [RL_Environment/tasks/aliengo.py](RL_Environment/tasks/aliengo.py)
- [RL_Environment/tasks/go1.py](RL_Environment/tasks/go1.py)
- [assets/go1_description/meshes/calf.dae](assets/go1_description/meshes/calf.dae)
- [assets/go1_description/meshes/depthCamera.dae](assets/go1_description/meshes/depthCamera.dae)
- [assets/go1_description/meshes/hip.dae](assets/go1_description/meshes/hip.dae)
- [assets/go1_description/meshes/thigh.dae](assets/go1_description/meshes/thigh.dae)
- [assets/go1_description/meshes/thigh_mirror.dae](assets/go1_description/meshes/thigh_mirror.dae)
- [assets/go1_description/meshes/trunk.dae](assets/go1_description/meshes/trunk.dae)
- [assets/go1_description/meshes/ultraSound.dae](assets/go1_description/meshes/ultraSound.dae)

</details>



This page provides detailed information about the robot models supported by the RL-MPC Locomotion framework. It covers the implementation details, physical characteristics, and simulation setup for each supported quadruped robot model. For information about the control mechanisms used to make these robots move, see [MPC Controller](#3) and [Finite State Machine](#4).

## Supported Robot Models

The RL-MPC Locomotion framework supports multiple quadruped robot models, each implemented as a specific task class that inherits from a common base class. The supported models are:

| Robot Model | Task Class | Description |
|-------------|------------|-------------|
| Aliengo     | `Aliengo`  | Quadruped robot developed by Unitree Robotics |
| Go1         | `Go1`      | Compact quadruped robot developed by Unitree Robotics |
| A1          | `A1Task`   | Lightweight quadruped robot developed by Unitree Robotics |

These models have similar kinematics and control interfaces but differ in physical dimensions, mass properties, and default joint configurations.

Sources: [RL_Environment/tasks/__init__.py:1-12]()

## Robot Models in the System Architecture

```mermaid
graph TD
    subgraph "Robot Models"
        aliengo["`Aliengo Task`"]
        go1["`Go1 Task`"]
        a1["`A1 Task`"]
    end
    
    subgraph "Environment Framework"
        vecTask["`VecTask Base Class`"]
        isaacGym["`Isaac Gym Simulator`"]
    end
    
    subgraph "Control System"
        robotType["`RobotType Enum`"]
        robotRunner["`RobotRunner`"]
        mpc["`MPC Controller`"]
    end
    
    vecTask --> aliengo
    vecTask --> go1
    vecTask --> a1
    
    aliengo --> isaacGym
    go1 --> isaacGym
    a1 --> isaacGym
    
    aliengo -- "Uses" --> robotType
    go1 -- "Uses" --> robotType
    a1 -- "Uses" --> robotType
    
    robotType --> robotRunner
    robotRunner --> mpc
```

The diagram above illustrates how robot models fit into the overall system architecture. Each robot model is implemented as a task class that inherits from the `VecTask` base class. The models interact with the Isaac Gym simulator and connect to the control system through the `RobotType` enum and `RobotRunner` interface.

Sources: [RL_Environment/tasks/aliengo.py:22-24](), [RL_Environment/tasks/go1.py:22-24](), [RL_Environment/tasks/a1.py:22-24]()

## Robot Model Implementation

Each robot model is implemented as a distinct task class that handles:
1. Loading the robot's URDF assets
2. Setting up physical properties
3. Creating environments with the robot instance
4. Managing robot state and control

```mermaid
classDiagram
    class VecTask {
        +create_sim()
        +reset_idx()
        +pre_physics_step()
        +post_physics_step()
        +compute_observations()
        +compute_reward()
    }
    
    class RobotType {
        <<enumeration>>
        ALIENGO
        GO1
        A1
    }
    
    class Aliengo {
        -robotType: RobotType.ALIENGO
        +__init__(cfg, sim_device, graphics_device_id, headless)
        +_create_envs(num_envs, spacing, num_per_row)
        +_create_ground_plane()
    }
    
    class Go1 {
        -robotType: RobotType.GO1
        +__init__(cfg, sim_device, graphics_device_id, headless)
        +_create_envs(num_envs, spacing, num_per_row)
        +_create_ground_plane()
    }
    
    class A1Task {
        -robotType: RobotType.A1
        +__init__(cfg, sim_device, graphics_device_id, headless)
        +_create_envs(num_envs, spacing, num_per_row)
        +_create_ground_plane()
    }
    
    VecTask <|-- Aliengo
    VecTask <|-- Go1
    VecTask <|-- A1Task
    Aliengo -- RobotType
    Go1 -- RobotType
    A1Task -- RobotType
```

The RobotType enumeration in the MPC_Controller/common/Quadruped.py file defines the supported robot types, which are referenced during robot initialization to configure the appropriate controllers.

Sources: [RL_Environment/tasks/aliengo.py:10-22](), [RL_Environment/tasks/go1.py:10-22](), [RL_Environment/tasks/a1.py:10-22]()

## Robot Initialization Process

When a robot model is created, it goes through the following initialization process:

```mermaid
sequenceDiagram
    participant Task as "Robot Task Class"
    participant Gym as "Isaac Gym"
    participant Runner as "RobotRunner"
    
    Task->>Task: __init__(cfg, sim_device, graphics_device_id, headless)
    Task->>Task: create_sim()
    Task->>Task: _create_ground_plane()
    Task->>Task: _create_envs(num_envs, spacing, num_per_row)
    Task->>Gym: load_asset(asset_root, asset_file, asset_options)
    Gym-->>Task: robot_asset
    Task->>Gym: get_asset_dof_properties(robot_asset)
    Gym-->>Task: dof_props
    
    loop For each environment
        Task->>Gym: create_env(env_lower, env_upper, num_per_row)
        Gym-->>Task: env_ptr
        Task->>Gym: create_actor(env_ptr, robot_asset, pose, "robot", i, 1, 0)
        Gym-->>Task: robot_handle
        Task->>Gym: set_actor_dof_properties(env_ptr, robot_handle, dof_props)
        
        alt If bridge_MPC_to_RL is enabled
            Task->>Runner: init(robotType)
        end
    end
    
    Task->>Task: reset_idx(torch.arange(num_envs))
```

This diagram illustrates the initialization process common to all robot models, including asset loading, environment creation, and controller initialization.

Sources: [RL_Environment/tasks/aliengo.py:129-227](), [RL_Environment/tasks/go1.py:129-227](), [RL_Environment/tasks/a1.py:129-227]()

## Aliengo Robot Model

The Aliengo model represents the Aliengo quadruped robot developed by Unitree Robotics. It's a medium-sized quadruped robot with the following characteristics:

- Robot Type: `RobotType.ALIENGO`
- Asset Path: Located in assets directory
- DOF Count: 12 (3 per leg: hip, thigh, and calf joints)
- Default joint angles:
  - Hip joints: 0.0 radians
  - Thigh joints: 0.8 radians
  - Calf joints: -1.6 radians

The Aliengo task class handles the creation of Aliengo robot instances in the simulation environment. It sets up the physical properties of the robot and provides methods for controlling it.

Sources: [RL_Environment/tasks/aliengo.py:13-198]()

## Go1 Robot Model

The Go1 model represents the Go1 quadruped robot developed by Unitree Robotics. It's a compact and lightweight quadruped robot with similar kinematics to the Aliengo but different physical dimensions:

- Robot Type: `RobotType.GO1`
- Asset Path: Located in the assets directory, includes multiple mesh files:
  - Trunk: Main body structure
  - Hip: Hip joint components
  - Thigh: Upper leg components
  - Calf: Lower leg components
  - Additional components: depthCamera, ultraSound
- DOF Count: 12 (3 per leg: hip, thigh, and calf joints)
- Default joint angles: Same as Aliengo

The Go1 task class is similar to the Aliengo task class in terms of functionality but is configured for the specific physical characteristics of the Go1 robot.

Sources: [RL_Environment/tasks/go1.py:13-198](), [assets/go1_description/meshes/trunk.dae](), [assets/go1_description/meshes/thigh.dae](), [assets/go1_description/meshes/calf.dae](), [assets/go1_description/meshes/hip.dae](), [assets/go1_description/meshes/depthCamera.dae](), [assets/go1_description/meshes/ultraSound.dae]()

## A1 Robot Model

The A1 model represents the A1 quadruped robot developed by Unitree Robotics. It's a lightweight quadruped robot similar to the Go1:

- Robot Type: `RobotType.A1`
- Asset Path: Located in the assets directory
- DOF Count: 12 (3 per leg: hip, thigh, and calf joints)
- Default joint angles:
  - Hip joints: 0.0 radians
  - Thigh joints: 0.8 radians
  - Calf joints: -1.6 radians

The A1 task class handles the creation and control of A1 robot instances in the simulation environment.

Sources: [RL_Environment/tasks/a1.py:13-198](), [RL_Environment/cfg/task/A1.yaml:1-112]()

## Common Robot Components

```mermaid
graph TD
    subgraph "Robot Physical Structure"
        trunk["`trunk`"] --> hipFL["`FL_hip_joint`"]
        trunk --> hipFR["`FR_hip_joint`"]
        trunk --> hipRL["`RL_hip_joint`"]
        trunk --> hipRR["`RR_hip_joint`"]
        
        hipFL --> thighFL["`FL_thigh_joint`"]
        hipFR --> thighFR["`FR_thigh_joint`"]
        hipRL --> thighRL["`RL_thigh_joint`"]
        hipRR --> thighRR["`RR_thigh_joint`"]
        
        thighFL --> calfFL["`FL_calf_joint`"]
        thighFR --> calfFR["`FR_calf_joint`"]
        thighRL --> calfRL["`RL_calf_joint`"]
        thighRR --> calfRR["`RR_calf_joint`"]
        
        calfFL --> footFL["`FL_foot`"]
        calfFR --> footFR["`FR_foot`"]
        calfRL --> footRL["`RL_foot`"]
        calfRR --> footRR["`RR_foot`"]
    end
```

All robot models share a similar structure with the following main components:
- Trunk: Main body structure that houses electronics and serves as the mounting point for legs
- Hip joints: Connect the legs to the trunk, providing rotation around the z-axis
- Thigh joints: Connect the thigh to the hip, providing rotation around the y-axis
- Calf joints: Connect the calf to the thigh, providing rotation around the y-axis
- Feet: Contact points with the ground

The naming convention follows the pattern of {Side}_{Joint}, where:
- FL = Front Left
- FR = Front Right
- RL = Rear Left
- RR = Rear Right

Sources: [RL_Environment/cfg/task/A1.yaml:34-51]()

## Robot-Environment Interaction

The robot models interact with the environment through the following mechanisms:

1. **State Acquisition**: The task classes acquire state tensors from the simulator, including:
   - Actor root state (position, orientation, linear and angular velocities)
   - DOF state (joint positions and velocities)
   - Contact forces

2. **Control**: The task classes apply control signals to the robots through:
   - Direct torque control
   - Model Predictive Control (when bridge_MPC_to_RL is enabled)

3. **Observation and Reward Computation**: The task classes compute:
   - Observations for RL training
   - Rewards based on velocity tracking, energy efficiency, and stability

Sources: [RL_Environment/tasks/aliengo.py:227-350](), [RL_Environment/tasks/go1.py:227-350](), [RL_Environment/tasks/a1.py:227-350]()

## Extending with New Robot Models

To add a new robot model to the framework, you would need to:

1. Create a new task class that inherits from `VecTask`
2. Add the robot type to the `RobotType` enumeration
3. Implement the necessary methods for environment creation and control
4. Register the new task class in the `__init__.py` file

The implementation would follow the pattern established by the existing robot model classes, adapting the physical parameters and configurations to match the new robot's characteristics.

Sources: [RL_Environment/tasks/__init__.py:6-12]()

---

# Page: Aliengo

# Aliengo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RL_Environment/cfg/task/A1.yaml](RL_Environment/cfg/task/A1.yaml)
- [RL_Environment/cfg/task/Aliengo.yaml](RL_Environment/cfg/task/Aliengo.yaml)
- [RL_Environment/cfg/task/Go1.yaml](RL_Environment/cfg/task/Go1.yaml)
- [RL_Environment/tasks/__init__.py](RL_Environment/tasks/__init__.py)
- [RL_Environment/tasks/a1.py](RL_Environment/tasks/a1.py)
- [RL_Environment/tasks/aliengo.py](RL_Environment/tasks/aliengo.py)
- [RL_Environment/tasks/go1.py](RL_Environment/tasks/go1.py)

</details>



This page documents the Aliengo quadruped robot model implementation in the RL-MPC locomotion framework. It covers the robot's physical configuration, how it's integrated into the simulation environment, and its interaction with the reinforcement learning and model predictive control systems. For information about other robot models, see [Go1](#6.2).

## Overview

The Aliengo is a quadruped robot manufactured by Unitree Robotics. Within this framework, it's implemented as a vectorized task environment in Isaac Gym for reinforcement learning training and as a robot model for the MPC controller.

The Aliengo implementation includes:
- 12 degrees of freedom (3 joints per leg × 4 legs)
- Configurable joint limits and default positions
- Integration with the IsaacGym physics engine
- Support for both direct torque control and MPC-based control

Sources: [RL_Environment/tasks/aliengo.py:22-62](), [RL_Environment/tasks/__init__.py:1-12]()

## Robot Configuration

The Aliengo quadruped has the following physical structure:

```mermaid
graph TB
    subgraph "Aliengo Robot"
        Trunk["trunk (base)"]
        
        subgraph "Front Left Leg"
            FL_hip["FL_hip_joint"]
            FL_thigh["FL_thigh_joint"]
            FL_calf["FL_calf_joint"]
            FL_foot["FL_foot"]
        end
        
        subgraph "Front Right Leg"
            FR_hip["FR_hip_joint"]
            FR_thigh["FR_thigh_joint"]
            FR_calf["FR_calf_joint"]
            FR_foot["FR_foot"]
        end
        
        subgraph "Rear Left Leg"
            RL_hip["RL_hip_joint"]
            RL_thigh["RL_thigh_joint"]
            RL_calf["RL_calf_joint"]
            RL_foot["RL_foot"]
        end
        
        subgraph "Rear Right Leg"
            RR_hip["RR_hip_joint"]
            RR_thigh["RR_thigh_joint"]
            RR_calf["RR_calf_joint"]
            RR_foot["RR_foot"]
        end
        
        Trunk --- FL_hip
        Trunk --- FR_hip
        Trunk --- RL_hip
        Trunk --- RR_hip
        
        FL_hip --- FL_thigh
        FL_thigh --- FL_calf
        FL_calf --- FL_foot
        
        FR_hip --- FR_thigh
        FR_thigh --- FR_calf
        FR_calf --- FR_foot
        
        RL_hip --- RL_thigh
        RL_thigh --- RL_calf
        RL_calf --- RL_foot
        
        RR_hip --- RR_thigh
        RR_thigh --- RR_calf
        RR_calf --- RR_foot
    end
```

Sources: [RL_Environment/tasks/aliengo.py:173-181](), [RL_Environment/cfg/task/Aliengo.yaml:35-51]()

### Default Joint Configuration

The default joint angles for the Aliengo robot are defined in the configuration file and are used as the initial pose:

| Joint Name | Default Angle (rad) |
|------------|---------------------|
| FL_hip_joint | 0.0 |
| RL_hip_joint | 0.0 |
| FR_hip_joint | 0.0 |
| RR_hip_joint | 0.0 |
| FL_thigh_joint | 0.8 |
| RL_thigh_joint | 0.8 |
| FR_thigh_joint | 0.8 |
| RR_thigh_joint | 0.8 |
| FL_calf_joint | -1.6 |
| RL_calf_joint | -1.6 |
| FR_calf_joint | -1.6 |
| RR_calf_joint | -1.6 |

Sources: [RL_Environment/cfg/task/Aliengo.yaml:35-51]()

## Implementation in the RL Environment

The Aliengo is implemented as a vectorized task (`Aliengo` class) in the Isaac Gym simulation environment. This enables parallel simulation of multiple robot instances for efficient reinforcement learning.

```mermaid
classDiagram
    class VecTask {
        +create_sim()
        +pre_physics_step()
        +post_physics_step()
        +compute_observations()
        +compute_reward()
        +reset_idx()
    }
    
    class Aliengo {
        +__init__(cfg, sim_device, graphics_device_id, headless)
        +create_sim()
        +_create_ground_plane()
        +_create_envs(num_envs, spacing, num_per_row)
        +pre_physics_step(actions)
        +post_physics_step()
        +compute_reward(actions)
        +compute_observations()
        +reset_idx(env_ids)
        -controllers: List[RobotRunnerMin]
        -robotType: RobotType.ALIENGO
        -commands: Tensor
        -torques: Tensor
        -dof_pos: Tensor
        -dof_vel: Tensor
    }
    
    VecTask <|-- Aliengo
```

Sources: [RL_Environment/tasks/aliengo.py:22-128](), [RL_Environment/tasks/__init__.py:8]()

### Key Components

1. **Initialization**: The `Aliengo` class initializes with configuration parameters from the YAML file, setting up the simulation environment, normalization scales, reward scales, and robot state.

2. **Simulation Environment**: Creates the simulation environments, loads the robot asset, and sets up physics properties such as friction and gravity.

3. **Control Interface**: Supports both direct torque control and MPC-based control through the `pre_physics_step` method.

4. **Observation Computation**: Calculates the robot's state observations including base position, linear and angular velocities, joint positions, and joint velocities.

5. **Reward Computation**: Implements a reward function that considers:
   - Linear and angular velocity tracking
   - Torque penalties
   - Collision penalties
   - Stability measures

Sources: [RL_Environment/tasks/aliengo.py:22-349]()

## Robot-Environment Integration

The following diagram illustrates how the Aliengo robot integrates with the RL and MPC components:

```mermaid
flowchart TD
    subgraph "Aliengo Task Environment"
        AliengoTask["Aliengo Class"]
        IsaacGym["Isaac Gym Simulator"]
        RobotAsset["Aliengo Robot Asset"]
        ObsReward["Observation & Reward Computation"]
    end
    
    subgraph "Control Systems"
        MPCController["RobotRunnerMin"]
        ActionProcessor["Action Processing"]
        TorqueComputation["Torque Computation"]
    end
    
    subgraph "RL Training"
        PolicyTraining["RL Policy Training"]
        ActionGeneration["Action Generation"]
    end
    
    PolicyTraining --> ActionGeneration
    ActionGeneration --> AliengoTask
    
    AliengoTask --> ActionProcessor
    ActionProcessor --> MPCController
    MPCController --> TorqueComputation
    TorqueComputation --> AliengoTask
    
    AliengoTask <--> IsaacGym
    AliengoTask --> ObsReward
    ObsReward --> PolicyTraining
    
    RobotAsset --> IsaacGym
```

Sources: [RL_Environment/tasks/aliengo.py:227-263](), [RL_Environment/tasks/aliengo.py:300-319]()

## Interaction with MPC Controller

When the bridge between RL and MPC is enabled (`Parameters.bridge_MPC_to_RL`), the Aliengo environment uses the MPC controller to generate torques based on the actions produced by the policy:

1. Actions from the RL policy are rescaled to appropriate parameter ranges for the MPC controller.
2. For each simulated robot, a `RobotRunnerMin` controller processes these parameters.
3. The controller generates torques based on:
   - Current joint positions and velocities
   - Robot's base state (position, orientation, velocity)
   - Command velocity targets
   - Policy-generated parameters

```mermaid
sequenceDiagram
    participant RLPolicy as "RL Policy"
    participant AliengoEnv as "Aliengo Environment"
    participant MPCController as "RobotRunnerMin MPC Controller"
    participant Simulator as "Isaac Gym Simulator"
    
    RLPolicy->>AliengoEnv: actions[-1,1]
    AliengoEnv->>AliengoEnv: Rescale actions
    
    loop For each robot instance
        AliengoEnv->>MPCController: Process(dof_state, root_state, commands)
        MPCController->>AliengoEnv: Return computed torques
    end
    
    AliengoEnv->>Simulator: Apply torques to robot joints
    Simulator->>AliengoEnv: Return updated robot state
    AliengoEnv->>AliengoEnv: Compute observations & rewards
    AliengoEnv->>RLPolicy: Return observations & rewards
```

Sources: [RL_Environment/tasks/aliengo.py:227-263](), [RL_Environment/tasks/aliengo.py:12-16]()

## Observations and Rewards

### Observations

The Aliengo environment provides a 48-dimensional observation space that includes:

| Observation Component | Dimensions | Description |
|-----------------------|------------|-------------|
| Base Position | 3 | x, y, z position of the robot's trunk |
| Base Linear Velocity | 3 | Body-frame linear velocity |
| Base Angular Velocity | 3 | Body-frame angular velocity |
| Command Velocity | 3 | Target linear (x,y) and angular (yaw) velocity |
| Joint Positions | 12 | Current joint angles relative to default |
| Joint Velocities | 12 | Current joint velocities |
| Previous Actions | 12 | Most recent actions applied to the robot |

Sources: [RL_Environment/tasks/aliengo.py:66-67](), [RL_Environment/tasks/aliengo.py:410-444]()

### Rewards

The reward function balances multiple objectives to encourage effective locomotion:

| Reward Component | Purpose |
|------------------|---------|
| Linear Velocity XY | Reward for tracking the commanded linear velocity |
| Angular Velocity Z | Reward for tracking the commanded yaw velocity |
| Linear Velocity Z | Penalty for vertical movement (encourages stable height) |
| Angular Velocity XY | Penalty for roll and pitch rotation (encourages stability) |
| Torque | Penalty for high torque usage (encourages efficiency) |
| Collision | Penalty for knee collisions (encourages proper foot placement) |

Episodes are reset when collisions are detected with the trunk, knees, or hips, or when the maximum episode length is reached.

Sources: [RL_Environment/tasks/aliengo.py:357-407](), [RL_Environment/cfg/task/Aliengo.yaml:59-69]()

## Configuration Parameters

The Aliengo robot behavior can be customized through configuration parameters in the YAML file:

### Robot Initial State
- Starting position: [0.0, 0.0, 0.4] m
- Initial orientation: [0.0, 0.0, 0.0, 1.0] (quaternion)
- Zero initial velocities

### Command Velocity Ranges
- Linear x velocity: [-2.5, 2.5] m/s
- Linear y velocity: [-1.0, 1.0] m/s
- Yaw angular velocity: [-2.5, 2.5] rad/s

### Control Parameters
- Action scale: 0.5
- Stiffness: 0.0 N*m/rad (for force control mode)
- Damping: 0.0 N*m*s/rad (for force control mode)

Sources: [RL_Environment/cfg/task/Aliengo.yaml:18-33](), [RL_Environment/cfg/task/Aliengo.yaml:59-79]()

## Training Process

The Aliengo environment is specifically designed for reinforcement learning. Key aspects of the training process include:

1. **Episode Configuration**: Episodes last 20 seconds (with 0.01s simulation timestep)
2. **Random Commands**: Each episode uses randomly sampled velocity commands
3. **Reset Logic**: Episodes reset upon collisions or timeout
4. **Parallel Simulation**: Multiple environments run in parallel for efficient data collection
5. **Domain Randomization**: Initial joint positions are randomly perturbed to improve robustness

Sources: [RL_Environment/tasks/aliengo.py:321-349](), [RL_Environment/cfg/task/Aliengo.yaml:78]()

## Conclusion

The Aliengo implementation provides a comprehensive quadruped robot model for reinforcement learning and model predictive control research. It supports both direct torque control and MPC-based control, making it suitable for diverse locomotion control experiments. The environment is designed for efficient parallel training in Isaac Gym, with detailed observation and reward structures that encourage natural, efficient locomotion behaviors.

---

# Page: Go1

# Go1

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RL_Environment/cfg/task/Aliengo.yaml](RL_Environment/cfg/task/Aliengo.yaml)
- [RL_Environment/cfg/task/Go1.yaml](RL_Environment/cfg/task/Go1.yaml)
- [assets/go1_description/meshes/calf.dae](assets/go1_description/meshes/calf.dae)
- [assets/go1_description/meshes/depthCamera.dae](assets/go1_description/meshes/depthCamera.dae)
- [assets/go1_description/meshes/hip.dae](assets/go1_description/meshes/hip.dae)
- [assets/go1_description/meshes/thigh.dae](assets/go1_description/meshes/thigh.dae)
- [assets/go1_description/meshes/thigh_mirror.dae](assets/go1_description/meshes/thigh_mirror.dae)
- [assets/go1_description/meshes/trunk.dae](assets/go1_description/meshes/trunk.dae)
- [assets/go1_description/meshes/ultraSound.dae](assets/go1_description/meshes/ultraSound.dae)

</details>



This document details the Go1 quadruped robot model as implemented in the RL-MPC Locomotion repository. It covers the physical characteristics, configuration parameters, and integration within the simulation and control framework. For information about other robot models, see [Robot Models](#6) and [Aliengo](#6.1).

## Overview

The Go1 is a small-scale quadruped robot manufactured by Unitree Robotics, designed for research, education, and commercial applications. In the RL-MPC Locomotion framework, it serves as one of the supported robot platforms for testing and demonstrating quadruped locomotion control techniques that combine reinforcement learning (RL) and model predictive control (MPC).

```mermaid
graph TD
    subgraph "Go1 Robot Structure"
        Trunk["Trunk"]
        FL["Front Left Leg"]
        FR["Front Right Leg"]
        RL["Rear Left Leg"]
        RR["Rear Right Leg"]
        
        Trunk --> FL
        Trunk --> FR
        Trunk --> RL
        Trunk --> RR
        
        FL --> FL_Hip["FL_hip_joint"]
        FL --> FL_Thigh["FL_thigh_joint"]
        FL --> FL_Calf["FL_calf_joint"]
        
        FR --> FR_Hip["FR_hip_joint"]
        FR --> FR_Thigh["FR_thigh_joint"]
        FR --> FR_Calf["FR_calf_joint"]
        
        RL --> RL_Hip["RL_hip_joint"]
        RL --> RL_Thigh["RL_thigh_joint"]
        RL --> RL_Calf["RL_calf_joint"]
        
        RR --> RR_Hip["RR_hip_joint"]
        RR --> RR_Thigh["RR_thigh_joint"]
        RR --> RR_Calf["RR_calf_joint"]
    end
```

Sources: assets/go1_description/meshes/trunk.dae, assets/go1_description/meshes/hip.dae, assets/go1_description/meshes/thigh.dae, assets/go1_description/meshes/calf.dae

## Physical Characteristics

The Go1 robot is represented in the simulation using detailed mesh models for its various components:

- **Trunk**: The main body that houses the electronics and serves as the central attachment point for the legs
- **Hip**: The joint connecting the trunk to each leg, allowing for rotation around the vertical axis
- **Thigh**: The upper segment of each leg, connected to the hip
- **Calf**: The lower segment of each leg, ending with a foot that contacts the ground

Additionally, the Go1 model includes sensors such as:
- **Depth Camera**: For vision-based perception (optional)
- **Ultrasonic Sensors**: For distance measurements and obstacle detection (optional)

Each leg has 3 degrees of freedom (DoF), making a total of 12 DoF for the entire robot.

```mermaid
flowchart LR
    subgraph "Physical Components"
        T["Trunk\n(Central Body)"]
        H["Hip Joints\n(x4)"]
        TH["Thigh Links\n(x4)"]
        C["Calf Links\n(x4)"]
        F["Feet\n(x4)"]
        
        T --> H
        H --> TH
        TH --> C
        C --> F
    end
    
    subgraph "Associated Mesh Files"
        TM["trunk.dae"]
        HM["hip.dae"]
        THM["thigh.dae"]
        CM["calf.dae"]
        
        TM -.-> T
        HM -.-> H
        THM -.-> TH
        CM -.-> C
    end
```

Sources: assets/go1_description/meshes/trunk.dae, assets/go1_description/meshes/hip.dae, assets/go1_description/meshes/thigh.dae, assets/go1_description/meshes/calf.dae, assets/go1_description/meshes/depthCamera.dae, assets/go1_description/meshes/ultraSound.dae

## Configuration Parameters

The Go1 robot's configuration is defined in the YAML file, specifying parameters for simulation, control, and learning.

### Initial State Configuration

```yaml
baseInitState:
  pos: [0.0, 0.0, 0.4]  # x,y,z [m]
  rot: [0.0, 0.0, 0.0, 1.0]  # x,y,z,w [quat]
  vLinear: [0.0, 0.0, 0.0]  # x,y,z [m/s]
  vAngular: [0.0, 0.0, 0.0]  # x,y,z [rad/s]
```

### Default Joint Angles

The default joint angles establish the standing pose of the robot when no control action is applied:

```yaml
defaultJointAngles:
  FL_hip_joint: 0.0    # [rad]
  RL_hip_joint: 0.0    # [rad]
  FR_hip_joint: 0.0    # [rad]
  RR_hip_joint: 0.0    # [rad]

  FL_thigh_joint: 0.8     # [rad]
  RL_thigh_joint: 0.8     # [rad]
  FR_thigh_joint: 0.8     # [rad]
  RR_thigh_joint: 0.8     # [rad]

  FL_calf_joint: -1.6    # [rad]
  RL_calf_joint: -1.6     # [rad]
  FR_calf_joint: -1.6    # [rad]
  RR_calf_joint: -1.6     # [rad]
```

### Control Parameters

```yaml
control:
  stiffness: 0.0  # [N*m/rad]
  damping: 0.0     # [N*m*s/rad]
  actionScale: 0.5
```

Sources: RL_Environment/cfg/task/Go1.yaml

## Integration with RL-MPC Framework

The Go1 robot model is fully integrated into the RL-MPC Locomotion framework, participating in both the training and deployment phases.

```mermaid
flowchart TD
    subgraph "Go1 Integration in RL-MPC Framework"
        config["Go1.yaml\nConfiguration"]
        geom["Go1 Meshes\n(Physical Geometry)"]
        
        subgraph "Training Phase"
            RLenv["RL Environment"]
            PPO["PPO Algorithm"]
            IsaacGym["Isaac Gym\nSimulator"]
        end
        
        subgraph "Deployment Phase"
            policy["Trained Policy"]
            MPC["MPC Controller"]
            FSM["Finite State Machine"]
            leg["Leg Controller"]
        end
        
        config --> RLenv
        geom --> IsaacGym
        RLenv --> PPO
        IsaacGym --> RLenv
        PPO --> policy
        policy --> MPC
        MPC --> leg
        FSM --> MPC
        leg --> IsaacGym
    end
```

Sources: RL_Environment/cfg/task/Go1.yaml

## Simulation Parameters

The Go1 model in simulation uses these physics engine settings:

```yaml
sim:
  dt: 0.01
  substeps: 2
  up_axis: "z"
  gravity: [0.0, 0.0, -9.81]
```

The simulation environment assumes a flat ground with these properties:

```yaml
plane:
  staticFriction: 1.0  # [-]
  dynamicFriction: 1.0  # [-]
  restitution: 0.0      # [-]
```

Sources: RL_Environment/cfg/task/Go1.yaml

## RL Task Configuration

For reinforcement learning, the Go1 configuration defines rewards that shape the learning process toward stable and efficient locomotion.

### Reward Components

| Reward Component | Scale Factor | Purpose |
|------------------|-------------|---------|
| linearVelocityXYRewardScale | 1.0 | Encourages matching target horizontal velocity |
| angularVelocityZRewardScale | 0.5 | Encourages matching target turning rate |
| torqueRewardScale | -0.000025 | Penalizes excessive motor torque (energy efficiency) |
| linearVelocityZRewardScale | -4.0 | Penalizes vertical motion (encourages stable height) |
| angularVelocityXYRewardScale | -0.05 | Penalizes pitching and rolling (encourages stability) |

### Command Range

The RL training process generates random velocity commands within these ranges:

```yaml
randomCommandVelocityRanges:
  linear_x: [-2.5, 2.5]  # min max [m/s]
  linear_y: [-1.0, 1.0]  # min max [m/s]
  yaw: [-2.5, 2.5]       # min max [rad/s]
```

Sources: RL_Environment/cfg/task/Go1.yaml

## Comparison with Aliengo

The Go1 and Aliengo models share an identical configuration structure within the codebase, with the primary differences being in the physical dimensions and mesh files. Both robots feature:

- 12 degrees of freedom (3 per leg)
- Similar control parameterization
- The same reward structure for RL training
- Identical initialization procedures

The most significant differences are in the physical dimensions, mass distribution, and joint torque limits, which are encoded in the robot's mesh files and URDF description.

Sources: RL_Environment/cfg/task/Go1.yaml, RL_Environment/cfg/task/Aliengo.yaml

## Usage in the RL-MPC Locomotion Framework

The Go1 robot model is used in the hierarchical control framework as follows:

1. **RL Environment**: The robot model is loaded into Isaac Gym for training
2. **Policy Learning**: A neural network policy is trained to generate optimal MPC weights
3. **MPC Controller**: The trained policy provides weights to the convex MPC controller
4. **Execution**: The MPC controller generates optimal contact forces for locomotion
5. **Leg Controller**: Translates desired forces into joint torques

```mermaid
sequenceDiagram
    participant Config as "Go1.yaml"
    participant IsaacGym as "Isaac Gym"
    participant RLEnv as "RL Environment"
    participant NNPolicy as "Neural Network Policy"
    participant MPC as "MPC Controller"
    participant FSM as "Finite State Machine"
    participant LegCtrl as "Leg Controller"
    
    Config->>IsaacGym: Load robot definition
    IsaacGym->>RLEnv: Provide simulation
    RLEnv->>NNPolicy: Train policy
    
    loop Execution Cycle
        NNPolicy->>MPC: Provide weights
        FSM->>MPC: Set state
        MPC->>LegCtrl: Desired foot positions/forces
        LegCtrl->>IsaacGym: Apply joint torques
        IsaacGym->>RLEnv: Update robot state
    end
```

Sources: RL_Environment/cfg/task/Go1.yaml

## Conclusion

The Go1 robot model is a fully integrated quadruped platform within the RL-MPC Locomotion framework. Its configuration provides a comprehensive representation for simulation, learning, and control. The model captures the essential physical characteristics and dynamics of the real Go1 robot, enabling realistic simulation and effective controller development.

---

# Page: Simulation

# Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MPC_Controller/robot_runner/RobotRunnerFSM.py](MPC_Controller/robot_runner/RobotRunnerFSM.py)
- [MPC_Controller/robot_runner/RobotRunnerMin.py](MPC_Controller/robot_runner/RobotRunnerMin.py)
- [MPC_Controller/robot_runner/RobotRunnerPolicy.py](MPC_Controller/robot_runner/RobotRunnerPolicy.py)
- [RL_Environment/sim_utils.py](RL_Environment/sim_utils.py)
- [images/Isaac.png](images/Isaac.png)
- [test/MPC_terrain_show.py](test/MPC_terrain_show.py)
- [test/simulator_test.py](test/simulator_test.py)

</details>



This page documents the simulation environment used in the RL-MPC Locomotion framework. The simulation system provides a physics-based virtual environment for testing and training the quadruped robots. It allows for rapid prototyping, development, and evaluation of control algorithms without requiring physical hardware.

For information about the reinforcement learning environment built on top of this simulation, see [Reinforcement Learning](#5). For details about robot models used in simulation, see [Robot Models](#6).

## Overview

The RL-MPC Locomotion project uses NVIDIA's Isaac Gym as its primary simulation environment. Isaac Gym is a GPU-accelerated physics simulation platform that enables fast parallel simulation, making it particularly suitable for reinforcement learning applications.

```mermaid
flowchart TD
    subgraph "Simulation Layer"
        IsaacGym["Isaac Gym"]
        SimUtils["sim_utils.py utility functions"]
        Viewer["Simulation Viewer"]
        Physics["Physics Engine"]
    end
    
    subgraph "Control Layer"
        RobotRunner["RobotRunner Classes"]
        FSM["Finite State Machine"]
        MPC["MPC Controller"]
        LegController["Leg Controller"]
    end
    
    subgraph "State Layer"
        StateEstimator["State Estimator"]
    end
    
    IsaacGym --> |"Provides physics\nand visualization"| Physics
    IsaacGym --> Viewer
    SimUtils --> |"Configures"| IsaacGym
    
    Physics --> |"Joint states\nBody states"| StateEstimator
    StateEstimator --> |"Robot pose\nvelocity"| MPC
    MPC --> |"Desired foot\npositions/forces"| LegController
    LegController --> |"Joint torques"| Physics
    
    RobotRunner --> |"Manages"| FSM
    FSM --> |"State transitions"| MPC
```

Sources: [RL_Environment/sim_utils.py:15-44](), [test/simulator_test.py:16-24]()

## Simulation Setup

### Physics Configuration

The simulation environment is configured with specific physics parameters to accurately model the quadruped robot dynamics. These parameters control aspects like the simulation timestep, gravity, solver iterations, and contact parameters.

```mermaid
flowchart TD
    subgraph "Simulation Configuration"
        SimParams["SimParams"]
        PhysX["PhysX Parameters"]
    end
    
    SimParams --> |"Sets"| CommonParams["Common Parameters:
    - dt (control timestep)
    - substeps (physics steps)
    - gravity
    - up_axis"]
    
    SimParams --> |"Sets"| PhysX
    
    PhysX --> SolverSettings["Solver Settings:
    - solver_type: TGS
    - num_position_iterations: 6
    - num_velocity_iterations: 1"]
    
    PhysX --> ContactSettings["Contact Settings:
    - contact_offset: 0.02
    - rest_offset: 0.0
    - bounce_threshold_velocity: 0.2
    - max_depenetration_velocity: 100.0"]
    
    PhysX --> GpuSettings["GPU Settings:
    - use_gpu: True"]
```

Sources: [RL_Environment/sim_utils.py:16-43]()

### Environment Creation

The simulation environment setup involves several key steps:

1. Acquiring the Isaac Gym instance
2. Creating a simulation with configured physics parameters
3. Adding ground or terrain
4. Loading robot assets
5. Creating environments with robot instances
6. Setting up a viewer for visualization

The following diagram illustrates the typical environment creation process:

```mermaid
sequenceDiagram
    participant Main as "Main Script"
    participant SimUtils as "RL_Environment/sim_utils.py"
    participant Isaac as "Isaac Gym"
    
    Main->>Isaac: acquire_gym()
    Main->>SimUtils: acquire_sim(gym, dt)
    SimUtils->>Isaac: create_sim(...)
    
    Main->>SimUtils: add_ground(gym, sim)
    SimUtils->>Isaac: add_ground(sim, plane_params)
    
    opt Add terrain
        Main->>SimUtils: add_terrain(gym, sim, terrain_type)
        SimUtils->>Isaac: add_triangle_mesh(...)
    end
    
    Main->>SimUtils: create_envs(gym, sim, robot, num_envs, ...)
    SimUtils->>SimUtils: load_asset(gym, sim, robot, fix_base_link)
    SimUtils->>Isaac: load_urdf(sim, ASSET_ROOT, asset_file, ...)
    
    loop For each environment
        SimUtils->>Isaac: create_env(sim, ...)
        SimUtils->>Isaac: create_actor(env, asset, pose, ...)
    end
    
    Main->>SimUtils: add_viewer(gym, sim, env, cam_pos)
    SimUtils->>Isaac: create_viewer(sim, cam_props)
```

Sources: [RL_Environment/sim_utils.py:16-134](), [test/simulator_test.py:21-36]()

## Robot Models and Assets

The simulation supports various quadruped robot models, including Aliengo, A1, and Go1. These models are loaded from URDF files with specific asset options to ensure accurate physical simulation.

| Robot Model | URDF Path | Description |
|-------------|-----------|-------------|
| Aliengo | `assets/aliengo_description/urdf/aliengo.urdf` | Unitree Aliengo quadruped robot |
| A1 | `assets/a1_description/urdf/a1.urdf` | Unitree A1 quadruped robot |
| Go1 | `assets/go1_description/urdf/go1.urdf` | Unitree Go1 quadruped robot |

The asset loading process configures several important properties for simulation:

```mermaid
flowchart TD
    subgraph "Asset Loading"
        LoadAsset["load_asset()"]
        AssetOptions["gymapi.AssetOptions()"]
    end
    
    LoadAsset --> |"Creates"| AssetOptions
    
    AssetOptions --> Mechanics["Mechanical Options:
    - fix_base_link: false/true
    - angular_damping: 0.0
    - linear_damping: 0.0
    - armature: 0.01"]
    
    AssetOptions --> VisualOptions["Visual Options:
    - use_mesh_materials: true
    - flip_visual_attachments: true"]
    
    LoadAsset --> |"Loads URDF with options"| URDFLoader["gym.load_urdf()"]
    
    URDFLoader --> |"Returns"| Asset["Robot Asset"]
```

Sources: [RL_Environment/sim_utils.py:45-71](), [test/MPC_terrain_show.py:30-36]()

## Terrain Generation

The simulation environment supports various terrain types to test robot locomotion capabilities. Terrain generation functions create heightfields that are converted to triangle meshes for simulation.

```mermaid
flowchart LR
    subgraph "Terrain Options"
        Flat["Flat Ground"]
        Slope["Slope Terrain"]
        Stairs["Stairs Terrain"]
        Pyramid["Pyramid Stairs"]
        Random["Random Terrain"]
    end
    
    subgraph "Generation Process"
        HeightField["Create HeightField"]
        Mesh["Convert to Triangle Mesh"]
        Add["Add to Simulation"]
    end
    
    Flat --> |"add_ground()"| Add
    Slope --> |"add_terrain()"| HeightField
    Stairs --> |"add_terrain()"| HeightField
    Pyramid --> |"add_terrain()"| HeightField
    Random --> |"add_random_uniform_terrain()"| HeightField
    
    HeightField --> |"convert_heightfield_to_trimesh()"| Mesh
    Mesh --> |"gym.add_triangle_mesh()"| Add
```

Sources: [RL_Environment/sim_utils.py:136-240](), [test/MPC_terrain_show.py:22-24]()

## Simulation Loop

The core of the simulation is the simulation loop, which steps the physics engine, handles robot control, and updates the visualization. The typical simulation loop follows this structure:

```mermaid
flowchart TD
    SimLoop["Simulation Loop"]
    
    SimLoop --> StepPhysics["gym.simulate(sim)
gym.fetch_results(sim, True)"]
    
    StepPhysics --> GetRobotState["Get Robot State:
- dof_states
- body_states"]
    
    GetRobotState --> RunController["Run Robot Controller:
controller.run(dof_states, body_states, commands)"]
    
    RunController --> ApplyControl["Apply Control:
gym.apply_actor_dof_efforts(env, actor, torques)"]
    
    ApplyControl --> UpdateGraphics["Update Graphics:
1. gym.step_graphics(sim)
2. gym.draw_viewer(viewer, sim, True)
3. gym.sync_frame_time(sim)"]
    
    UpdateGraphics --> |"Loop"| SimLoop
```

Sources: [test/simulator_test.py:46-83](), [test/MPC_terrain_show.py:96-132]()

## Integration with Control System

The simulation environment integrates with the control system through the RobotRunner classes, which manage the control flow and interface between the simulation and controllers.

```mermaid
flowchart TB
    subgraph "Simulation"
        IsaacGym["Isaac Gym"]
        EnvState["Environment State"]
    end
    
    subgraph "Robot Runner Interface"
        RobotRunnerFSM["RobotRunnerFSM"]
        RobotRunnerMin["RobotRunnerMin"]
        RobotRunnerPolicy["RobotRunnerPolicy"]
    end
    
    subgraph "Control Components"
        FSM["Control FSM"]
        MPC["Convex MPC Locomotion"]
        StateEst["State Estimator"]
        LegCtrl["Leg Controller"]
    end
    
    IsaacGym --> |"DOF States"| EnvState
    IsaacGym --> |"Body States"| EnvState
    
    EnvState --> |"Robot State"| RobotRunnerFSM
    EnvState --> |"Robot State"| RobotRunnerMin
    EnvState --> |"Robot State"| RobotRunnerPolicy
    
    RobotRunnerFSM --> |"Initialize"| FSM
    RobotRunnerFSM --> |"Update"| StateEst
    RobotRunnerFSM --> |"Command"| LegCtrl
    
    RobotRunnerMin --> |"Initialize"| MPC
    RobotRunnerMin --> |"Update"| StateEst
    RobotRunnerMin --> |"Command"| LegCtrl
    
    RobotRunnerPolicy --> |"Uses"| FSM
    RobotRunnerPolicy --> |"Uses policy to\ngenerate weights"| MPC
    
    LegCtrl --> |"Joint Torques"| IsaacGym
```

Sources: [MPC_Controller/robot_runner/RobotRunnerFSM.py:7-71](), [MPC_Controller/robot_runner/RobotRunnerMin.py:9-76](), [MPC_Controller/robot_runner/RobotRunnerPolicy.py:15-97]()

## Testing Framework

The simulation environment provides a framework for testing different robot controllers and behaviors. The testing framework includes:

1. Basic robot testing in a flat environment
2. Testing on varied terrains
3. Testing with different control modes and gaits

The following diagram shows the structure of a typical test script using the simulation:

```mermaid
sequenceDiagram
    participant Test as "Test Script"
    participant Sim as "Simulation Environment"
    participant Runner as "Robot Runner"
    participant UI as "User Interface (optional)"
    
    Test->>Sim: Setup (create environments, terrains)
    Test->>Runner: Initialize controller
    
    opt Setup User Input
        Test->>UI: Initialize gamepad
    end
    
    loop Simulation Loop
        Sim->>Sim: Step physics
        
        opt User Input
            UI->>Test: Get commands
        end
        
        Test->>Sim: Get robot state
        Test->>Runner: Run controller with state and commands
        Runner-->>Test: Return joint torques
        Test->>Sim: Apply torques to robot
        
        Sim->>Sim: Update graphics and viewer
    end
    
    Test->>Sim: Cleanup simulation
    
    opt Cleanup UI
        Test->>UI: Stop gamepad
    end
```

Sources: [test/simulator_test.py:46-86](), [test/MPC_terrain_show.py:96-137]()

## Example: Basic Simulation Setup

Here's a simplified example showing the key steps to set up and run a basic simulation:

1. Acquire the Isaac Gym instance and create a simulation
2. Add a ground plane
3. Create environments with robot models
4. Configure the robot joints
5. Run the simulation loop

This structure can be seen in [test/simulator_test.py:21-83]().

## Example: Multi-Robot Terrain Test

For more complex testing, the framework supports multiple robots on various terrains:

1. Set up different terrain types (slope, stairs)
2. Create multiple environments with different robot models
3. Initialize controllers for each robot
4. Run the simulation with user commands (optional)

This pattern is implemented in [test/MPC_terrain_show.py:20-137]().

## Visualization

The simulation provides visualization capabilities through the Isaac Gym viewer. The viewer allows real-time observation of the robot's behavior and can be configured with different camera positions and properties.

![Isaac Gym Visualization](images/Isaac.png)

Sources: [RL_Environment/sim_utils.py:127-134](), [test/simulator_test.py:36]()

---

# Page: Isaac Gym Integration

# Isaac Gym Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MPC_Controller/robot_runner/RobotRunnerFSM.py](MPC_Controller/robot_runner/RobotRunnerFSM.py)
- [MPC_Controller/robot_runner/RobotRunnerMin.py](MPC_Controller/robot_runner/RobotRunnerMin.py)
- [MPC_Controller/robot_runner/RobotRunnerPolicy.py](MPC_Controller/robot_runner/RobotRunnerPolicy.py)
- [RL_Environment/cfg/task/A1.yaml](RL_Environment/cfg/task/A1.yaml)
- [RL_Environment/sim_utils.py](RL_Environment/sim_utils.py)
- [RL_Environment/tasks/__init__.py](RL_Environment/tasks/__init__.py)
- [RL_Environment/tasks/a1.py](RL_Environment/tasks/a1.py)
- [RL_Environment/tasks/aliengo.py](RL_Environment/tasks/aliengo.py)
- [RL_Environment/tasks/go1.py](RL_Environment/tasks/go1.py)
- [test/MPC_terrain_show.py](test/MPC_terrain_show.py)
- [test/simulator_test.py](test/simulator_test.py)

</details>



This page documents the integration of NVIDIA's Isaac Gym physics simulation framework within the RL-MPC locomotion system. Isaac Gym provides the simulation environment where quadruped robots are trained using reinforcement learning and tested with the MPC controller.

## Overview

The RL-MPC locomotion system uses Isaac Gym as its underlying physics engine to simulate quadruped robots and their interaction with various terrains. Isaac Gym enables GPU-accelerated parallel simulation of multiple robot instances, making it particularly suitable for RL training. This integration handles physics simulation, terrain generation, robot state management, and visualization.

```mermaid
flowchart TD
    subgraph "Isaac Gym Environment"
        Gym["gymapi Interface"]
        Sim["Physics Simulation"]
        Viewer["Simulation Viewer"]
        Assets["Robot Assets"]
    end

    subgraph "Robot Control"
        FSM["Control FSM"]
        MPC["Convex MPC Controller"]
        Runner["Robot Runner"]
    end

    subgraph "RL Training"
        Task["Robot Task"]
        Policy["RL Policy"]
    end

    Gym --> Sim
    Sim --> Viewer
    Assets --> Sim
    Sim --> |"State/Sensor Data"| Task
    Sim --> |"State/Sensor Data"| Runner
    Task --> |"Observations/Rewards"| Policy
    Policy --> |"Actions/MPC Weights"| Runner
    Runner --> |"Commands"| FSM
    FSM --> MPC
    MPC --> |"Joint Torques"| Sim
```

Sources: [RL_Environment/sim_utils.py:16-43](), [test/simulator_test.py:21-36](), [RL_Environment/tasks/aliengo.py:128-226]()

## Simulation Setup

Isaac Gym integration begins with simulator acquisition and configuration. The physics engine parameters are set to optimize quadruped locomotion simulation with appropriate contact handling and solver iterations.

```python
# Main simulation acquisition and setup
gym = gymapi.acquire_gym()
sim = acquire_sim(gym, dt)  # Configure physics parameters
add_ground(gym, sim)        # Add ground plane or terrain
```

The `acquire_sim` function configures essential physics parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| dt | 0.01 | Control timestep |
| substeps | 2 | Physics simulation substeps per control step |
| solver_type | TGS | PhysX solver type (TGS for better convergence) |
| contact_offset | 0.02 | Distance at which contacts are generated |
| rest_offset | 0.0 | Resting distance between objects |
| use_gpu | True | Enable GPU-accelerated physics |

Sources: [RL_Environment/sim_utils.py:16-43](), [test/simulator_test.py:21-22]()

## Robot Asset Loading

The system supports multiple quadruped robot models through URDF files. Assets are loaded with specific configurations to ensure proper physical properties and visual rendering.

```mermaid
flowchart LR
    subgraph "Robot Type Enum"
        RobotType["RobotType"]
        ALIENGO["ALIENGO"]
        A1["A1"]
        GO1["GO1"]
    end

    subgraph "Asset Files"
        aliengo_urdf["aliengo.urdf"]
        a1_urdf["a1.urdf"]
        go1_urdf["go1.urdf"]
    end

    subgraph "Asset Loading"
        load_asset["load_asset()"]
    end

    RobotType --> load_asset
    ALIENGO --> aliengo_urdf
    A1 --> a1_urdf
    GO1 --> go1_urdf
    aliengo_urdf --> load_asset
    a1_urdf --> load_asset
    go1_urdf --> load_asset
    load_asset --> |"Creates"| RobotAsset["Robot Asset in Simulation"]
```

The asset loading process configures important robot properties:

```python
asset_options = gymapi.AssetOptions()
asset_options.fix_base_link = fix_base_link
asset_options.use_mesh_materials = True
asset_options.flip_visual_attachments = True
asset_options.angular_damping = 0.0
asset_options.linear_damping = 0.0
asset_options.armature = 0.01  # Added to inertia tensors for stability
```

Sources: [RL_Environment/sim_utils.py:45-71](), [RL_Environment/tasks/aliengo.py:145-165]()

## Environment Creation

The simulation can contain multiple parallel environments, each with its own robot instance. This is particularly important for RL training which benefits from parallel simulation.

```python
# Create multiple environments
envs, actors = create_envs(gym, sim, robot, num_envs, envs_per_row, env_spacing)
```

Inside the creation process:
1. Robot assets are loaded based on the specified robot type
2. Each environment is created with proper spacing
3. Robot actors are placed in starting positions
4. Joint properties (drive mode, stiffness, damping) are configured

Sources: [RL_Environment/sim_utils.py:74-104](), [test/simulator_test.py:26-31]()

## Terrain Generation

The system supports various terrain types for testing robot locomotion capabilities:

```mermaid
flowchart TD
    subgraph "Terrain Generation"
        add_ground["add_ground()"]
        add_terrain["add_terrain()"]
        add_random_uniform["add_random_uniform_terrain()"]
        add_uneven["add_uneven_terrains()"]
    end

    subgraph "Terrain Types"
        flat["Flat Ground"]
        slope["Sloped Terrain"]
        stairs["Stairs"]
        pyramid["Pyramid Stairs"]
        random["Random Heightfield"]
    end

    add_ground --> flat
    add_terrain --> |"type=slope"| slope
    add_terrain --> |"type=stair"| stairs
    add_terrain --> |"type=pyramid"| pyramid
    add_random_uniform --> random
    add_uneven --> |"Combines Multiple"| mixed["Mixed Terrain"]
```

Terrains are implemented as:
- Simple ground planes (for basic locomotion)
- Heightfield-based terrains converted to triangle meshes
- Procedurally generated random terrains

Sources: [RL_Environment/sim_utils.py:136-144](), [RL_Environment/sim_utils.py:146-240](), [test/MPC_terrain_show.py:22-24]()

## Simulation Loop

The simulation loop integrates physics stepping, controller updates, and visualization:

```mermaid
sequenceDiagram
    participant Sim as Isaac Gym Simulator
    participant Controller as Robot Controller
    participant Viewer as Visualization Viewer
    
    loop Simulation Loop
        Controller->>Sim: Apply joint torques
        Sim->>Sim: simulate(sim)
        Sim->>Sim: fetch_results(sim)
        Sim->>Controller: Get robot state
        Controller->>Controller: Compute control commands
        Sim->>Viewer: step_graphics(sim)
        Sim->>Viewer: draw_viewer(viewer, sim)
        Sim->>Sim: sync_frame_time(sim)
    end
```

The key steps in the simulation loop:
1. Apply control inputs (joint torques) to the robot
2. Step physics simulation forward
3. Retrieve updated state information
4. Update graphics and render the scene
5. Synchronize with real-time if needed

Sources: [test/simulator_test.py:46-83](), [test/MPC_terrain_show.py:96-132]()

## RL Environment Integration

For reinforcement learning, Isaac Gym is integrated through a `VecTask` implementation that handles creating vectorized environments for parallel training.

```mermaid
classDiagram
    class VecTask {
        +create_sim()
        +step(actions)
        +reset()
        +post_physics_step()
        +pre_physics_step(actions)
    }
    
    class RobotTask {
        +compute_observations()
        +compute_reward()
        +reset_idx(env_ids)
        +create_sim()
        +_create_ground_plane()
        +_create_envs()
    }
    
    VecTask <|-- RobotTask
    
    RobotTask <|-- Aliengo
    RobotTask <|-- Go1
    RobotTask <|-- A1Task
```

The robot task classes handle:
1. Creating robot-specific environments
2. Computing observations from robot state
3. Defining reward functions for learning
4. Managing episode resets
5. Bridging between RL policy actions and MPC controller

Sources: [RL_Environment/tasks/aliengo.py:22-444](), [RL_Environment/tasks/__init__.py:1-12](), [RL_Environment/tasks/go1.py:22-444]()

## State and Tensor Management

Isaac Gym's tensor API allows efficient access to simulation data through GPU tensors:

```python
# Acquire tensor handles
actor_root_state = gym.acquire_actor_root_state_tensor(sim)
dof_state_tensor = gym.acquire_dof_state_tensor(sim)
net_contact_forces = gym.acquire_net_contact_force_tensor(sim)

# Wrap tensors for easy access
root_states = gymtorch.wrap_tensor(actor_root_state)
dof_state = gymtorch.wrap_tensor(dof_state_tensor)
contact_forces = gymtorch.wrap_tensor(net_contact_forces)
```

These tensors provide efficient access to:
- Robot root position and orientation
- Joint positions and velocities
- Contact forces
- Rigid body states

Sources: [RL_Environment/tasks/aliengo.py:88-106](), [RL_Environment/tasks/go1.py:88-106]()

## MPC Controller Integration

The MPC controller integration with Isaac Gym occurs through the robot runner classes:

```mermaid
flowchart TD
    subgraph "Isaac Gym"
        sim["Simulator"]
        tensors["State Tensors"]
    end
    
    subgraph "Robot Runner"
        RobotRunnerFSM["RobotRunnerFSM"]
        RobotRunnerMin["RobotRunnerMin"]
        RobotRunnerPolicy["RobotRunnerPolicy"]
    end
    
    subgraph "Controllers"
        FSM["Control FSM"]
        MPC["ConvexMPCLocomotion"]
        WeightPolicy["Weight Policy"]
        legController["Leg Controller"]
    end
    
    sim --> |"DOF States"| tensors
    sim --> |"Body States"| tensors
    tensors --> RobotRunnerFSM
    tensors --> RobotRunnerMin
    tensors --> RobotRunnerPolicy
    
    RobotRunnerFSM --> FSM
    RobotRunnerMin --> MPC
    RobotRunnerPolicy --> WeightPolicy
    
    FSM --> legController
    MPC --> legController
    WeightPolicy --> MPC
    
    legController --> |"Joint Torques"| sim
```

The controllers receive state information from the simulation and return joint torques that are applied to the robot model in the next simulation step.

Sources: [MPC_Controller/robot_runner/RobotRunnerFSM.py:1-71](), [MPC_Controller/robot_runner/RobotRunnerMin.py:1-76](), [MPC_Controller/robot_runner/RobotRunnerPolicy.py:1-97]()

## Bridging RL and MPC

In training mode, the system can bridge RL policies to MPC controllers using the `bridge_MPC_to_RL` parameter:

```python
if Parameters.bridge_MPC_to_RL:
    # Rescale actions from RL policy
    actions_rescale = torch.mul(actions, Parameters.MPC_param_scale).add(Parameters.MPC_param_const)
    
    # Convert to CPU for MPC processing
    actions_cpu = actions_rescale.detach().cpu().numpy().astype(DTYPE)
    
    # Run MPC controller with policy-provided weights
    for idx, controller in enumerate(controllers):
        commands = np.concatenate((commands_cpu[idx], actions_cpu[idx], [0.0]), axis=0)
        torques_cpu[idx] = controller.run(dof_state_cpu[idx*num_dof:(idx+1)*num_dof],
                                         root_states_cpu[idx],
                                         commands)
                                         
    # Apply resulting torques back to simulation
    torques_gpu = torch.from_numpy(torques_cpu.astype(np.float32)).to(device)
    gym.set_dof_actuation_force_tensor(sim, gymtorch.unwrap_tensor(torques_gpu))
```

This bridging mechanism allows the RL policy to learn MPC controller weights rather than directly controlling the robot.

Sources: [RL_Environment/tasks/aliengo.py:229-263](), [RL_Environment/tasks/go1.py:229-263]()

## Visualization

Isaac Gym provides visualization capabilities through its viewer API:

```python
# Create viewer
cam_pos = gymapi.Vec3(1, 1, 1)  # Camera position
viewer = add_viewer(gym, sim, envs[0], cam_pos)

# In simulation loop
gym.step_graphics(sim)
gym.draw_viewer(viewer, sim, True)
gym.sync_frame_time(sim)  # For real-time visualization
```

The viewer allows:
- Real-time visualization of the simulation
- Camera positioning and control
- Synchronization with simulation time

Sources: [test/simulator_test.py:34-36](), [test/simulator_test.py:76-83]()

## Usage Examples

### Basic Simulation Test

```python
# Initialize Isaac Gym
gym = gymapi.acquire_gym()
sim = acquire_sim(gym, dt)
add_ground(gym, sim)

# Create environments with robots
envs, actors = create_envs(gym, sim, robot, num_envs, envs_per_row, env_spacing)

# Setup viewer
viewer = add_viewer(gym, sim, envs[0], cam_pos)

# Simulation loop
while not gym.query_viewer_has_closed(viewer):
    # Step physics
    gym.simulate(sim)
    gym.fetch_results(sim, True)
    
    # Set joint positions (simple PD control)
    targets = np.array([0, 0.8, -1.6, 0, 0.8, -1.6, 0, 0.8, -1.6, 0, 0.8, -1.6])
    gym.set_actor_dof_position_targets(envs[0], actors[0], targets)
    
    # Update graphics
    gym.step_graphics(sim)
    gym.draw_viewer(viewer, sim, True)
    gym.sync_frame_time(sim)
```

Sources: [test/simulator_test.py:20-83]()

### MPC Controller with Terrains

```python
# Initialize with multiple terrains
gym = gymapi.acquire_gym()
sim = acquire_sim(gym, dt)
add_ground(gym, sim)
add_terrain(gym, sim, "slope")
add_terrain(gym, sim, "stair", 3.95, True)

# Create environments with different robot types
robots = [RobotType.ALIENGO, RobotType.A1, RobotType.GO1]
controllers = []

# Setup controllers for each robot
for robot, idx in zip(robots, range(num_envs)):
    robotRunner = RobotRunnerFSM()
    robotRunner.init(robot)
    controllers.append(robotRunner)

# Simulation loop
while not gym.query_viewer_has_closed(viewer):
    gym.simulate(sim)
    gym.fetch_results(sim, True)
    
    # Run controllers
    for idx, (env, actor, controller) in enumerate(zip(envs, actors, controllers)):
        dof_states = gym.get_actor_dof_states(env, actor, gymapi.STATE_ALL)
        body_idx = gym.find_actor_rigid_body_index(env, actor, controller._quadruped._bodyName)
        body_states = gym.get_actor_rigid_body_states(env, actor, gymapi.STATE_ALL)[body_idx]
        legTorques = controller.run(dof_states, body_states, commands)
        gym.apply_actor_dof_efforts(env, actor, legTorques)
```

Sources: [test/MPC_terrain_show.py:18-133]()

## Conclusion

The Isaac Gym integration in the RL-MPC locomotion system provides a powerful and efficient simulation environment for training and testing quadruped robot controllers. It handles physics simulation, state management, and visualization while providing interfaces for both reinforcement learning and model predictive control components.

For information about the RL training process that uses this simulation environment, see [Reinforcement Learning](#5).

For details about the robot models supported in the simulation, see [Robot Models](#6).

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MPC_Controller/common/LegController.py](MPC_Controller/common/LegController.py)
- [MPC_Controller/robot_runner/RobotRunnerFSM.py](MPC_Controller/robot_runner/RobotRunnerFSM.py)
- [MPC_Controller/robot_runner/RobotRunnerMin.py](MPC_Controller/robot_runner/RobotRunnerMin.py)
- [MPC_Controller/robot_runner/RobotRunnerPolicy.py](MPC_Controller/robot_runner/RobotRunnerPolicy.py)
- [README.md](README.md)
- [RL_Environment/sim_utils.py](RL_Environment/sim_utils.py)
- [RL_MPC_Locomotion.py](RL_MPC_Locomotion.py)
- [test/MPC_terrain_show.py](test/MPC_terrain_show.py)
- [test/simulator_test.py](test/simulator_test.py)

</details>



The RL-MPC Locomotion project provides a comprehensive testing framework for validating and evaluating the hierarchical control system that combines Reinforcement Learning with Model Predictive Control. This framework enables testing different robot models, controller types, and terrain scenarios, making it suitable for both development testing and performance evaluation.

## Simulation Environment Setup

The testing framework is built on NVIDIA's Isaac Gym physics simulation environment, which provides the foundation for testing the control algorithms in a physically accurate virtual environment before deployment on real robots.

```mermaid
flowchart TD
    A["acquire_sim()"] --> B["add_ground()"]
    B --> |"Optional"| C["add_terrain()"]
    C --> D["create_envs()"]
    D --> E["add_viewer()"]
    E --> F["Setup Controllers"]
    F --> G["Simulation Loop"]
```

Sources: [RL_Environment/sim_utils.py:16-43](), [RL_MPC_Locomotion.py:31-50]()

### Simulation Parameters Configuration

The testing framework provides utilities to configure the simulation with specific parameters:

```mermaid
flowchart LR
    subgraph "Simulation Parameters"
        dt["Time Step"]
        substeps["Physics Substeps"]
        gravity["Gravity"]
        contactParams["Contact Parameters"]
        solverParams["Solver Parameters"]
    end

    subgraph "Environment Setup"
        ground["Ground Plane"]
        terrain["Terrain Types"]
        robots["Robot Models"]
    end

    dt --> acquire["acquire_sim()"]
    substeps --> acquire
    gravity --> acquire
    contactParams --> acquire
    solverParams --> acquire

    acquire --> sim["Simulation Instance"]
    ground --> sim
    terrain --> sim
    robots --> sim
```

Sources: [RL_Environment/sim_utils.py:16-43](), [RL_Environment/sim_utils.py:136-145]()

The testing framework allows configuration of:
- Physics time step and substeps
- Gravity settings
- Contact and collision parameters
- Solver types and iteration parameters
- GPU acceleration settings

## Test Types and Components

The testing framework consists of several test types, each designed to validate different aspects of the system.

### Basic Simulator Test

This test provides a simple way to verify that the simulation environment is set up correctly and that the basic robot model and joint control work as expected.

```mermaid
graph TD
    A["Setup Simulation"] --> B["Create Single Robot Environment"]
    B --> C["Configure Joint Position Control Mode"]
    C --> D["Set Standing Pose Targets"]
    D --> E["Run Simulation Loop"]
```

Sources: [test/simulator_test.py:19-86]()

### Terrain Visualization Test

This test creates complex environments with slopes and stairs to test the controller's ability to handle different terrains.

```mermaid
graph TD
    A["Setup Simulation"] --> B["Add Terrain (slope, stairs)"]
    B --> C["Create Multiple Robot Types"]
    C --> D["Set Up Controllers"]
    D --> E["Run Simulation Loop with Gamepad Input"]
```

Sources: [test/MPC_terrain_show.py:17-137]()

### Main System Test

The most comprehensive test, allowing testing of the entire system with different configurations:

```mermaid
graph TD
    A["Parse Command Line Arguments"] --> B["Setup Simulation Environment"]
    B --> C["Create Robot Environments"]
    C --> D["Initialize Controllers Based on Mode"]
    D --> E["Run Simulation Loop"]
    
    subgraph "Controller Types"
        F["FSM Controller"]
        G["Minimum Controller"]
        H["Policy Controller"]
    end
    
    D --> F
    D --> G
    D --> H
    
    E --> I["Process Gamepad Commands"]
    I --> J["Update Robot State"]
    J --> K["Run Controller Step"]
    K --> L["Apply Joint Torques"]
    L --> E
```

Sources: [RL_MPC_Locomotion.py:31-80](), [RL_MPC_Locomotion.py:96-102]()

## Running Tests

### Command Line Interface

The main test script provides a flexible command-line interface with several options:

| Option | Description | Default | Choices |
|--------|-------------|---------|---------|
| `--robot` | Robot type | Aliengo | Aliengo, Go1, A1 |
| `--mode` | Controller type | Fsm | Fsm, Min, Policy |
| `--num-envs` | Number of robot environments | 1 | - |
| `--render-fps` | Rendering FPS | 30 | - |
| `--disable-gamepad` | Disable gamepad control | False | - |
| `--checkpoint` | Path to policy checkpoint | None | - |

Sources: [RL_MPC_Locomotion.py:13-20]()

### Example Test Commands

```bash
# Test MPC controller with finite state machine on Aliengo
python RL_MPC_Locomotion.py --robot=Aliengo

# Test minimal controller on Go1
python RL_MPC_Locomotion.py --robot=Go1 --mode=Min

# Test trained policy on Aliengo with a specific checkpoint
python RL_MPC_Locomotion.py --robot=Aliengo --mode=Policy --checkpoint=path/to/checkpoint

# Run terrain visualization test
python test/MPC_terrain_show.py
```

Sources: [README.md:44-79]()

## Controller Integration

The testing framework allows testing different controller types through a unified interface:

```mermaid
classDiagram
    class RobotRunnerFSM {
        +init(robotType)
        +run(dof_states, body_states, commands)
        -_controlFSM
        -_stateEstimator
        -_legController
        -_desiredStateCommand
    }
    
    class RobotRunnerMin {
        +init(robotType)
        +run(dof_states, body_states, commands)
        -_cMPC
        -_stateEstimator
        -_legController
        -_desiredStateCommand
    }
    
    class RobotRunnerPolicy {
        +init(robotType)
        +run(dof_states, body_states, commands)
        -_controlFSM
        -_stateEstimator
        -_legController
        -_desiredStateCommand
        -_weightPolicy
    }
    
    RobotRunnerFSM --> ControlFSM
    RobotRunnerFSM --> StateEstimator
    RobotRunnerFSM --> LegController
    
    RobotRunnerMin --> ConvexMPCLocomotion
    RobotRunnerMin --> StateEstimator
    RobotRunnerMin --> LegController
    
    RobotRunnerPolicy --> WeightPolicy
    RobotRunnerPolicy --> ControlFSM
    RobotRunnerPolicy --> StateEstimator
    RobotRunnerPolicy --> LegController
```

Sources: [MPC_Controller/robot_runner/RobotRunnerFSM.py:7-71](), [MPC_Controller/robot_runner/RobotRunnerMin.py:9-76](), [MPC_Controller/robot_runner/RobotRunnerPolicy.py:15-97]()

## Visualization and Debugging

### Gamepad Control Interface

Tests can be controlled using a gamepad with these mapped controls:
- `LB`: Switch gait types between Trot, Walk, and Bound
- `RB`: Switch FSM states between Locomotion and Recovery Stand
- Left stick: Forward/backward and lateral velocity
- Right stick: Rotational velocity

Sources: [RL_MPC_Locomotion.py:24-28](), [README.md:53-56]()

### Rendering and Visual Debugging

The framework provides options for visualizing the test environment:

```mermaid
flowchart LR
    A["Simulation Loop"] --> B["Step Physics"]
    B --> C["Fetch Results"]
    C --> D{{"Render Count Check"}}
    D -->|"Time to render"| E["Step Graphics"]
    E --> F["Draw Viewer"]
    F --> G["Sync Frame Time"]
    G --> A
    D -->|"Skip render"| A
```

Sources: [RL_MPC_Locomotion.py:77-92](), [RL_MPC_Locomotion.py:113-122]()

Additional debug visualizations can be enabled:
- Ground normal vector visualization
- Customizable render FPS
- Camera positioning and view targeting

Sources: [RL_MPC_Locomotion.py:107-112]()

## Terrain Testing Capabilities

The framework supports testing robot locomotion on various terrain types:

| Terrain Type | Description | Function |
|--------------|-------------|----------|
| Flat Ground | Basic flat surface | `add_ground()` |
| Slope | Inclined surface | `add_terrain("slope")` |
| Stairs | Stepped terrain | `add_terrain("stair")` |
| Pyramid | Pyramid-shaped stairs | `add_terrain("pyramid")` |
| Random Uniform | Randomly generated terrain | `add_random_uniform_terrain()` |

Sources: [RL_Environment/sim_utils.py:146-240]()

## Integration with Robot Models

The testing framework supports multiple robot models:

```mermaid
graph TD
    A["RobotType Enum"] --> B["Aliengo"]
    A --> C["Go1"]
    A --> D["A1"]
    
    B --> E["load_asset()"]
    C --> E
    D --> E
    
    E --> F["create_envs()"]
    F --> G["Simulation"]
```

Sources: [RL_Environment/sim_utils.py:45-71](), [RL_Environment/sim_utils.py:74-104]()

The framework automatically loads the appropriate URDF file for each robot model and configures the robot's physical properties, joint limits, and initial state.

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MPC_Controller/common/LegController.py](MPC_Controller/common/LegController.py)
- [README.md](README.md)
- [RL_Environment/__init__.py](RL_Environment/__init__.py)
- [RL_Environment/gamepad_reader.py](RL_Environment/gamepad_reader.py)
- [RL_MPC_Locomotion.py](RL_MPC_Locomotion.py)

</details>



This page documents the various interfaces available for controlling robots in the RL-MPC Locomotion framework. It focuses on how users can interact with the simulated quadruped robots, primarily through gamepad controls and command-line parameters. For information about implementing custom controllers, see [System Architecture](#2).

## Command-line Interface

The RL-MPC Locomotion system provides a command-line interface that allows users to configure the simulation parameters and control options.

```mermaid
flowchart LR
    subgraph "Command Line Arguments"
        Robot["--robot"]
        Mode["--mode"]
        NumEnvs["--num-envs"]
        RenderFPS["--render-fps"]
        DisableGamepad["--disable-gamepad"]
        Checkpoint["--checkpoint"]
    end

    subgraph "Robot Types"
        Aliengo["Aliengo"]
        Go1["Go1"]
        A1["A1"]
    end

    subgraph "Controller Types"
        FSM["Fsm"]
        Min["Min"]
        Policy["Policy"]
    end

    Robot --> Aliengo & Go1 & A1
    Mode --> FSM & Min & Policy
    NumEnvs --> Simulation["Number of robots"]
    RenderFPS --> RenderSpeed["Rendering speed"]
    DisableGamepad --> GamepadOption["Manual control"]
    Checkpoint --> CheckpointFile["Policy weights file"]
```

Sources: [RL_MPC_Locomotion.py:12-21](), [README.md:44-53]()

### Main Command-line Options

| Argument | Description | Default | Choices |
|----------|-------------|---------|---------|
| `--robot` | Robot type to simulate | Aliengo | Aliengo, Go1, A1 |
| `--mode` | Controller type | Fsm | Fsm, Min, Policy |
| `--num-envs` | Number of robot environments | 1 | Any integer |
| `--render-fps` | Rendering speed | 30 | Any integer |
| `--disable-gamepad` | Disable gamepad control | False | Flag |
| `--checkpoint` | Path to policy checkpoint file | None | Any valid path |

Basic usage example:
```bash
python RL_MPC_Locomotion.py --robot=Aliengo --mode=Fsm
```

To run with a trained policy:
```bash
python RL_MPC_Locomotion.py --robot=Aliengo --mode=Policy --checkpoint=path/to/checkpoint
```

Sources: [RL_MPC_Locomotion.py:12-21](), [README.md:44-53]()

## Gamepad Control Interface

The primary method for interactively controlling robots is through an Xbox-like gamepad. The system uses the `inputs` library to process gamepad events and translate them into robot commands.

```mermaid
flowchart TD
    subgraph "Gamepad Components"
        LeftJoystick["Left Joystick"]
        RightJoystick["Right Joystick"]
        LB["Left Bumper (LB)"]
        RB["Right Bumper (RB)"]
        LeftJoystickPress["Left Joystick Press"]
    end

    subgraph "Robot Commands"
        LinearVelocity["Linear Velocity (vx, vy)"]
        AngularVelocity["Angular Velocity (wz)"]
        GaitType["Gait Type"]
        FSMState["FSM State"]
        EStop["Emergency Stop"]
        EStopRelease["E-Stop Release"]
    end

    LeftJoystick --> |"Forward/Backward"| LinearVelocity
    RightJoystick --> |"Left/Right"| AngularVelocity
    LB --> |"Click to cycle"| GaitType
    RB --> |"Click to cycle"| FSMState
    LB & RB --> |"Press both"| EStop
    LeftJoystickPress --> |"Press when in E-Stop"| EStopRelease
```

Sources: [RL_Environment/gamepad_reader.py:19-133](), [README.md:53-56]()

### Gamepad Control Mapping

| Control | Action | Effect |
|---------|--------|--------|
| Left Joystick (Y-axis) | Forward/Backward | Controls robot's forward/backward velocity |
| Right Joystick (X-axis) | Left/Right | Controls robot's rotational velocity |
| LB Button | Click | Cycles through gait types (Trot, Walk, Bound) |
| RB Button | Click | Toggles between FSM states (Locomotion, Recovery Stand) |
| LB + RB | Press both | Triggers emergency stop |
| Left Joystick (Press) | Press when in E-Stop | Releases emergency stop |

Sources: [RL_Environment/gamepad_reader.py:20-26](), [README.md:53-56]()

### Gamepad Implementation

The gamepad functionality is implemented in the `Gamepad` class, which runs a separate thread to continuously poll for gamepad events. It translates raw joystick inputs into scaled velocity commands based on configurable parameters.

```mermaid
classDiagram
    class Gamepad {
        +vx: float
        +vy: float
        +wz: float
        -_vel_scale_x: float
        -_vel_scale_y: float
        -_vel_scale_rot: float
        -_estop_flagged: bool
        +__init__(vel_scale_x, vel_scale_y, vel_scale_rot, max_acc)
        +read_loop()
        +update_command(event)
        +get_command()
        +get_gait()
        +get_mode()
        +stop()
    }

    class GamepadReader["RL_Environment.gamepad_reader"] {
        +Gamepad
        +_interpolate()
    }

    class RobotRunner {
        +run()
    }

    Gamepad --o GamepadReader: contained in
    Gamepad --> RobotRunner: provides commands to
```

Sources: [RL_Environment/gamepad_reader.py:19-135](), [RL_MPC_Locomotion.py:24-28]()

## Command Flow Architecture

The following diagram illustrates how user commands flow through the system from input devices to robot actions:

```mermaid
flowchart TD
    subgraph "User Input"
        GamepadInput["Gamepad Input"]
        CommandLine["Command Line Arguments"]
    end

    subgraph "Input Processing"
        GamepadReader["Gamepad Reader\n(gamepad_reader.py)"]
        ArgumentParser["Argument Parser"]
    end

    subgraph "Controller Selection"
        ControllerType["Controller Type\n(FSM/Min/Policy)"]
    end

    subgraph "Robot Control"
        RobotRunner["RobotRunner"]
        FSM["Control FSM"]
        MPC["MPC Controller"]
        LegController["Leg Controller"]
    end

    subgraph "Robot Simulation"
        IsaacGym["Isaac Gym Simulator"]
    end

    GamepadInput --> GamepadReader
    CommandLine --> ArgumentParser
    ArgumentParser --> ControllerType
    GamepadReader --> |"lin_speed, ang_speed, e_stop"| RobotRunner
    ControllerType --> |"Instantiates"| RobotRunner
    RobotRunner --> |"Manages"| FSM
    FSM --> |"State: Locomotion"| MPC
    MPC --> |"Desired foot positions/forces"| LegController
    LegController --> |"Joint torques"| IsaacGym
```

Sources: [RL_MPC_Locomotion.py:30-102](), [RL_Environment/gamepad_reader.py:115-122]()

## Gamepad to Robot Command Processing

When using a gamepad to control the robot, inputs are processed through several stages before being converted to actual robot movements:

```mermaid
sequenceDiagram
    participant Gamepad as "Gamepad"
    participant GamepadReader as "GamepadReader"
    participant MainLoop as "Main Loop"
    participant Controller as "Robot Controller"
    participant LegController as "Leg Controller"
    participant Simulator as "Isaac Gym"

    Gamepad->>GamepadReader: Raw input events
    GamepadReader->>GamepadReader: update_command()
    GamepadReader->>GamepadReader: Scale and process inputs
    MainLoop->>GamepadReader: get_command()
    GamepadReader->>MainLoop: lin_speed, ang_speed, e_stop
    MainLoop->>GamepadReader: get_gait()
    GamepadReader->>MainLoop: Current gait type
    MainLoop->>GamepadReader: get_mode()
    GamepadReader->>MainLoop: Current FSM mode
    MainLoop->>Controller: commands, Parameters.cmpc_gait, Parameters.control_mode
    Controller->>LegController: Desired foot positions/forces
    LegController->>Simulator: Joint torques
    Simulator->>MainLoop: Updated body and DOF states
```

Sources: [RL_MPC_Locomotion.py:86-104](), [RL_Environment/gamepad_reader.py:86-122]()

### Emergency Stop Feature

The gamepad interface includes an emergency stop feature that immediately halts robot movement when activated:

1. When both LB and RB buttons are pressed simultaneously, the system enters E-Stop mode
2. The robot transitions to RECOVERY_STAND state
3. All velocity commands are zeroed
4. The E-Stop can be released by pressing the left joystick button

This safety feature provides users with a quick way to stop the robot in case of unexpected behavior.

Sources: [RL_Environment/gamepad_reader.py:102-114](), [RL_MPC_Locomotion.py:103-105]()

## Programmatic Interface

For users who want to control the robot programmatically rather than with a gamepad, the system provides interfaces to inject commands directly.

### Disabling Gamepad Control

To run the system without gamepad input:

```bash
python RL_MPC_Locomotion.py --robot=Aliengo --disable-gamepad
```

When gamepad is disabled, you can programmatically inject commands by modifying `commands` array in the simulation loop:

```python
commands = np.array([forward_velocity, lateral_velocity, angular_velocity], dtype=DTYPE)
```

Sources: [RL_MPC_Locomotion.py:87-93]()

### Using Trained Policy Control

To use a trained neural network policy to control the robot:

```bash
python RL_MPC_Locomotion.py --robot=Aliengo --mode=Policy --checkpoint=path/to/checkpoint
```

This will load the trained policy from the checkpoint file and use it to generate weight parameters for the MPC controller.

Sources: [RL_MPC_Locomotion.py:68-69](), [README.md:73-78]()

## Implementation Notes

- The `Gamepad` class uses a separate thread to continuously poll for gamepad events, which allows for responsive controls without blocking the main simulation loop
- Velocity commands are scaled based on configurable parameters to allow for easy tuning of control sensitivity
- The system uses an event-based control model where gamepad events trigger command updates
- Safety features like emergency stop are integrated directly into the gamepad interface

Sources: [RL_Environment/gamepad_reader.py:27-69](), [RL_Environment/gamepad_reader.py:109-113]()

---

# Page: Gamepad Control

# Gamepad Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MPC_Controller/robot_runner/RobotRunnerFSM.py](MPC_Controller/robot_runner/RobotRunnerFSM.py)
- [MPC_Controller/robot_runner/RobotRunnerMin.py](MPC_Controller/robot_runner/RobotRunnerMin.py)
- [MPC_Controller/robot_runner/RobotRunnerPolicy.py](MPC_Controller/robot_runner/RobotRunnerPolicy.py)
- [RL_Environment/__init__.py](RL_Environment/__init__.py)
- [RL_Environment/gamepad_reader.py](RL_Environment/gamepad_reader.py)
- [RL_Environment/sim_utils.py](RL_Environment/sim_utils.py)
- [test/MPC_terrain_show.py](test/MPC_terrain_show.py)
- [test/simulator_test.py](test/simulator_test.py)

</details>



## Introduction

The Gamepad Control module enables users to operate quadruped robots in the Isaac Gym simulation environment using standard game controllers. This interface provides an intuitive way to control robot movement, switch between gaits, change control modes, and trigger emergency stops.

Sources: [RL_Environment/gamepad_reader.py:10-146]()

## Setup and Configuration

The system automatically detects connected gamepads using the `inputs` library. If no gamepad is detected when initializing the `Gamepad` class, an `UnpluggedError` exception is raised.

To use gamepad control in your simulation:

```python
from RL_Environment import gamepad_reader

# Initialize gamepad with custom velocity scaling
gamepad = gamepad_reader.Gamepad(
    vel_scale_x=2,      # Maximum forward/backward speed
    vel_scale_y=1.5,    # Maximum left/right speed
    vel_scale_rot=3     # Maximum rotation speed
)

# When finished
gamepad.stop()  # Stop the gamepad reading thread
```

Sources: [RL_Environment/gamepad_reader.py:19-63](), [test/MPC_terrain_show.py:86-90]()

## Control Mapping

The gamepad provides a comprehensive control scheme that maps physical inputs to robot commands.

```mermaid
flowchart LR
    subgraph "Gamepad Inputs"
        LJS["Left Joystick"]
        RJS["Right Joystick"]
        LB["Left Bumper (LB)"]
        RB["Right Bumper (RB)"]
        LJP["Left Joystick Press"]
    end

    subgraph "Robot Commands"
        FBM["Forward/Backward Movement"]
        LRM["Left/Right Movement"]
        ROT["Rotation"]
        GAIT["Gait Selection"]
        MODE["Control Mode"]
        ESTOP["Emergency Stop"]
    end

    LJS -- "Forward/Backward (Y-axis)" --> FBM
    LJS -- "Left/Right (X-axis)" --> ROT
    RJS -- "Left/Right (X-axis)" --> LRM
    LB -- "Release" --> GAIT
    RB -- "Release" --> MODE
    LB -- "Both pressed\nsimultaneously" --> ESTOP
    RB -- "Both pressed\nsimultaneously" --> ESTOP
    LJP -- "Press when E-stopped" --> RELEASE["Release E-stop"]
```

Sources: [RL_Environment/gamepad_reader.py:64-114]()

### Control Functions

The `Gamepad` class continuously reads controller events in a separate thread and updates internal state variables. The main functions used to retrieve commands are:

| Function | Description | Return Value |
|----------|-------------|--------------|
| `get_command()` | Get the current movement command | `(v_x, v_y, 0), w_z, e_stop_flagged` |
| `get_gait()` | Get the current selected gait type | `GaitType` enum value |
| `get_mode()` | Get the current control mode | `FSM_StateName` enum value |
| `fake_event()` | Simulate a gamepad event | None |
| `stop()` | Stop the input reading thread | None |

Sources: [RL_Environment/gamepad_reader.py:115-136]()

## Integration with Robot Control System

Gamepad control integrates directly with the robot control system through the various `RobotRunner` classes. The commands from the gamepad are processed through the following path:

```mermaid
sequenceDiagram
    participant GP as "Gamepad"
    participant RC as "Robot Controller"
    participant DSC as "DesiredStateCommand"
    participant FSM as "Control FSM"
    participant MPC as "MPC Controller"
    participant LC as "LegController"
    participant Robot as "Robot (Isaac Gym)"
    
    GP->>RC: "get_command() → lin_speed, ang_speed, e_stop"
    GP->>RC: "get_gait() → gait_type"
    GP->>RC: "get_mode() → control_mode"
    
    RC->>DSC: "updateCommand(commands)"
    RC->>LC: "updateData(dof_states)"
    RC->>LC: "zeroCommand()"
    
    RC->>FSM: "runFSM()"
    FSM->>MPC: "run()" 
    
    MPC->>LC: "updateCommand()"
    LC->>Robot: "Apply Joint Torques"
```

Sources: [test/MPC_terrain_show.py:97-132](), [MPC_Controller/robot_runner/RobotRunnerFSM.py:46-70]()

## Implementation Details

### Gamepad Class

The `Gamepad` class is responsible for:

1. Initializing and connecting to a gamepad device
2. Starting a separate thread to read gamepad inputs
3. Translating raw input values to scaled robot commands
4. Managing state transitions and special commands

```mermaid
classDiagram
    class Gamepad {
        +float vel_scale_x
        +float vel_scale_y
        +float vel_scale_rot
        +float vx
        +float vy
        +float wz
        +bool is_running
        +read_loop()
        +update_command(event)
        +get_command()
        +get_gait()
        +get_mode()
        +fake_event(ev_type, code, value)
        +stop()
    }
```

Sources: [RL_Environment/gamepad_reader.py:19-136]()

### Command Processing

When running a simulation with gamepad control, the system:

1. Reads commands from the gamepad with `get_command()`
2. Updates the system parameters with `get_gait()` and `get_mode()`
3. Passes the movement commands to the robot controller
4. Handles emergency stop conditions if triggered

Sources: [test/MPC_terrain_show.py:97-132]()

## Usage Example

The following code snippet demonstrates how to use gamepad control in a simulation:

```python
# Initialize simulation
gym = gymapi.acquire_gym()
sim = acquire_sim(gym, dt)
add_ground(gym, sim)

# Setup robot and environment
envs, actors = create_envs(gym, sim, robot, num_envs, envs_per_row, env_spacing)
viewer = add_viewer(gym, sim, envs[0], cam_pos)

# Initialize controller and gamepad
robotRunner = RobotRunnerFSM()
robotRunner.init(robot)
gamepad = gamepad_reader.Gamepad(vel_scale_x=2, vel_scale_y=1.5, vel_scale_rot=3)

# Simulation loop
while not gym.query_viewer_has_closed(viewer):
    # Step physics
    gym.simulate(sim)
    gym.fetch_results(sim, True)
    
    # Get commands from gamepad
    commands = np.zeros(3, dtype=DTYPE)
    lin_speed, ang_speed, e_stop = gamepad.get_command()
    Parameters.cmpc_gait = gamepad.get_gait()
    Parameters.control_mode = gamepad.get_mode()
    
    if not e_stop:
        commands = np.array([lin_speed[0], lin_speed[1], ang_speed], dtype=DTYPE)
    
    # Run controller with commands
    dof_states = gym.get_actor_dof_states(env, actor, gymapi.STATE_ALL)
    body_states = gym.get_actor_rigid_body_states(env, actor, gymapi.STATE_ALL)[body_idx]
    legTorques = robotRunner.run(dof_states, body_states, commands)
    
    # Apply torques to robot
    gym.apply_actor_dof_efforts(env, actor, legTorques)
    
    # Update viewer
    gym.step_graphics(sim)
    gym.draw_viewer(viewer, sim, True)
    gym.sync_frame_time(sim)

# Cleanup
gamepad.stop()
gym.destroy_viewer(viewer)
gym.destroy_sim(sim)
```

Sources: [test/MPC_terrain_show.py:17-137]()

## Advanced Features

### Emergency Stop

The emergency stop (E-stop) is triggered by pressing both the left and right bumpers simultaneously. This immediately:

1. Sets `e_stop_flagged` to `True`
2. Zeroes all velocity commands
3. Switches the control mode to `RECOVERY_STAND`

To release the E-stop, press the left joystick button.

Sources: [RL_Environment/gamepad_reader.py:103-114]()

### Gait Switching

The gamepad interface allows cycling through different gaits by releasing the left bumper (LB) button. The available gaits are defined in `GaitType` enum from the `MPC_Controller.utils` module.

### Control Mode Switching

Releasing the right bumper (RB) button cycles through the available control modes, defined in the `FSM_StateName` enum. The primary modes are:

- `RECOVERY_STAND`: The robot assumes a standing position
- `LOCOMOTION`: The robot is ready to walk using MPC control

### Safety Features

If the robot enters an unsafe state during locomotion (indicated by the `Parameters.locomotionUnsafe` flag), the system will automatically trigger a fake right bumper release event, which cycles the control mode:

```python
if Parameters.locomotionUnsafe:
    gamepad.fake_event(ev_type='Key', code='BTN_TR', value=0)
    Parameters.locomotionUnsafe = False
```

Sources: [test/MPC_terrain_show.py:119-121]()

## Integration with Policy-Based Control

For applications using reinforcement learning policies to control the robot, the `RobotRunnerPolicy` class can be used instead of `RobotRunnerFSM`. This class processes gamepad commands similarly but also incorporates weights from a trained policy to influence the MPC controller:

```mermaid
flowchart TD
    subgraph "Input"
        GP["Gamepad"]
        NN["Neural Network Policy"]
    end
    
    subgraph "Control System"
        RRP["RobotRunnerPolicy"]
        WP["WeightPolicy"]
        DSC["DesiredStateCommand"]
        CFSM["ControlFSM"]
        MPC["ConvexMPCLocomotion"]
    end
    
    GP -- "Commands\n(linear/angular velocity)" --> RRP
    NN -- "Policy weights" --> WP
    WP -- "MPC weights" --> DSC
    
    RRP -- "Run control" --> CFSM
    DSC -- "Commands + weights" --> CFSM
    CFSM -- "Current state" --> MPC
    
    MPC -- "Generate torques" --> Robot["Robot (Isaac Gym)"]
```

Sources: [MPC_Controller/robot_runner/RobotRunnerPolicy.py:15-97]()

When using policy-based control, the gamepad still controls the desired velocities, but the trained policy influences how the MPC controller achieves these velocities by adjusting the optimization weights.