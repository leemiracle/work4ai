# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [gym_pybullet_drones/__init__.py](gym_pybullet_drones/__init__.py)
- [gym_pybullet_drones/envs/__init__.py](gym_pybullet_drones/envs/__init__.py)

</details>



`gym-pybullet-drones` is a minimalist, modular Python framework for the simulation and control of quadcopters. It leverages the **PyBullet** physics engine and is designed to interface seamlessly with **Gymnasium** for reinforcement learning (RL) and **Stable-Baselines3** for training agents [README.md:8-10](). 

The repository provides a unified platform for researchers to develop classical control laws, train multi-agent RL policies, and validate flight code through Software-In-The-Loop (SITL) integration with industry-standard firmware like **Betaflight** and **Crazyflie** [README.md:10-10]().

## Key Capabilities

The framework is built to support a variety of robotics research tasks:

*   **Multi-Drone Simulation**: Support for simulating multiple quadcopters (e.g., `CF2X`, `CF2P`, `RACE` models) simultaneously in a shared environment [README.md:63-65]().
*   **Reinforcement Learning**: Built-in environments for single and multi-agent tasks, such as hovering, compatible with `stable-baselines3` [README.md:54-66]().
*   **Classical Control**: Implementations of PID and adaptive controllers (MRAC) for trajectory tracking [README.md:38-45]().
*   **Aerodynamic Modeling**: Realistic physics including ground effect, drag, and downwash [README.md:47-52]().
*   **SITL Integration**: Direct communication with Betaflight and Crazyflie firmware for high-fidelity control validation [README.md:78-89]().

### System Context Diagram

The following diagram illustrates how the `gym-pybullet-drones` library bridges the gap between physics simulation, control algorithms, and external firmware.

```mermaid
graph TD
    subgraph "Simulation_Core"
        A["BaseAviary"] --> B["PyBullet_Engine"]
        A --> C["URDF_Assets_(cf2x.urdf,_etc.)"]
    end

    subgraph "Control_&_RL"
        D["Gymnasium_Environments"] -- "Actions" --> A
        A -- "Observations" --> D
        E["DSLPIDControl"] -- "RPMs" --> A
        F["Stable-Baselines3_(PPO)"] -- "Policy" --> D
    end

    subgraph "SITL_Backends"
        G["Betaflight_SITL"] <--> H["BetaAviary_(UDP)"]
        I["Crazyflie_Firmware"] <--> J["CFAviary_(pycffirmware)"]
    end

    H --> A
    J --> A
```
Sources: [README.md:8-10](), [README.md:54-66](), [README.md:78-89](), [gym_pybullet_drones/envs/__init__.py:1-5]()

## Major Subsystems

The codebase is organized into several functional layers that interact to provide a complete simulation loop.

| Subsystem | Primary Role | Key Entities |
| :--- | :--- | :--- |
| **Environments** | Wraps PyBullet and Gymnasium interfaces. | `CtrlAviary`, `HoverAviary`, `BetaAviary` |
| **Control** | Implements flight control logic (PID, MRAC). | `DSLPIDControl`, `MRAC`, `CTBRControl` |
| **SITL** | Interfaces with external flight controllers. | `clone_bfs.sh`, `BetaAviary` |
| **Utilities** | Logging, visualization, and math helpers. | `Logger`, `sync`, `enums.py` |

### Code Entity Mapping

This diagram maps the high-level system concepts to the specific classes and files within the repository.

```mermaid
graph LR
    subgraph "gym_pybullet_drones/"
        subgraph "envs/"
            BA["BaseAviary"]
            RLA["BaseRLAviary"]
            HA["HoverAviary"]
        end
        
        subgraph "control/"
            PID["DSLPIDControl"]
        end

        subgraph "utils/"
            LOG["Logger"]
        end
    end

    BA -- "Inherited_by" --> RLA
    RLA -- "Inherited_by" --> HA
    HA -- "Used_in" --> EXL["examples/learn.py"]
    PID -- "Used_in" --> EXP["examples/pid.py"]
    BA -- "Data_Source" --> LOG
```
Sources: [gym_pybullet_drones/__init__.py:1-21](), [gym_pybullet_drones/envs/__init__.py:1-5](), [README.md:38-66]()

## Child Pages

For detailed technical documentation, please refer to the following child pages:

*   **[Getting Started](#1.1)**: Installation guide, dependency management via `pip`, and running your first simulation script [README.md:18-34]().
*   **[Repository Layout](#1.2)**: A comprehensive map of the directory structure and the relationships between the `envs/`, `control/`, `assets/`, and `examples/` packages.

## Citation

If you use this framework in your research, please cite the original IROS 2021 paper:

```bibtex
@INPROCEEDINGS{panerati2021learning,
      title={Learning to Fly---a Gym Environment with PyBullet Physics for Reinforcement Learning of Multi-agent Quadcopter Control}, 
      author={Jacopo Panerati and Hehui Zheng and SiQi Zhou and James Xu and Amanda Prorok and Angela P. Schoellig},
      booktitle={2021 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS)},
      year={2021},
      volume={},
      number={},
      pages={7512-7519},
      doi={10.1109/IROS51168.2021.9635857}
}
```
Sources: [README.md:95-106](), [CITATION.cff:1-29]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [tests/test_examples.py](tests/test_examples.py)

</details>



This page provides technical instructions for installing `gym-pybullet-drones`, an overview of its dependency stack, and the steps required to execute the initial simulation examples. The project is a minimalist refactoring designed for compatibility with modern reinforcement learning (RL) and robotics firmware stacks [README.md:10-10]().

## Installation and Environment Setup

The repository supports Intel x64/Ubuntu 24.04 and Apple Silicon/macOS 26 [README.md:20-20](). It utilizes `conda` for environment management and `pip` for editable package installation.

### Manual Installation Steps
1. **Clone the repository**:
   ```sh
   git clone https://github.com/learnsyslab/gym-pybullet-drones.git
   cd gym-pybullet-drones/
   ```
2. **Create Conda Environment**:
   Initialize a Python 3.12 environment [README.md:26-27]().
   ```sh
   conda create -n drones python=3.12
   conda activate drones
   ```
3. **Install Dependencies**:
   Install the package in editable mode (`-e`). On Ubuntu, `build-essential` is required to install `gcc` for building `pybullet` [README.md:29-31](). On macOS, a specific `CFLAGS` flag is recommended for `pybullet` installation [README.md:30-30]().
   ```sh
   pip3 install -e .
   ```

### Dependency Stack
The project configuration is managed via `pyproject.toml`, using the **Poetry** build system [pyproject.toml:1-30]().

| Dependency | Version | Purpose |
| :--- | :--- | :--- |
| `pybullet` | `^3.2.7` | Physics engine for rigid body dynamics and collision detection [pyproject.toml:22-22](). |
| `gymnasium` | `^1.3` | Standard API for RL environments [pyproject.toml:23-23](). |
| `stable-baselines3`| `^2.9` | Implementation of RL algorithms like PPO [pyproject.toml:24-24](). |
| `numpy` | `^2.5` | Numerical computation and state vector management [pyproject.toml:18-18](). |
| `scipy` | `^1.18` | Scientific computing (used in control and physics) [pyproject.toml:19-19](). |
| `control` | `^0.10.2` | Control systems library for classical PID/MRAC logic [pyproject.toml:25-25](). |
| `torch` | `^2.13` | Deep learning backend for RL [pyproject.toml:17-17](). |

**Sources:** [README.md:18-34](), [pyproject.toml:13-27]()

## Package Structure and Registration

The core logic resides in the `gym_pybullet_drones` directory [pyproject.toml:9-11](). The environment lifecycle is integrated into the `gymnasium` ecosystem.

### Environment Registration Data Flow
The following diagram illustrates how the `gymnasium` registry maps environment IDs to specific class implementations within the `envs` subpackage.

**Environment Registry Mapping**
```mermaid
graph TD
    subgraph "Gymnasium Registry Space"
        REG["gymnasium.envs.registration.register"]
    end

    subgraph "Code Entity Space: gym_pybullet_drones/envs/"
        CA["CtrlAviary"]
        VA["VelocityAviary"]
        HA["HoverAviary"]
        MHA["MultiHoverAviary"]
    end

    REG -->|id: 'ctrl-aviary-v0'| CA
    REG -->|id: 'velocity-aviary-v0'| VA
    REG -->|id: 'hover-aviary-v0'| HA
    REG -->|id: 'multihover-aviary-v0'| MHA
```

**Sources:** [pyproject.toml:9-11](), [README.md:59-64]()

## Running First Examples

The repository includes several entry-point scripts in the `examples/` directory to verify the installation and observe different control modalities. These scripts are also used for automated testing [tests/test_examples.py:1-15]().

### Classical Control (PID)
To run a multi-drone simulation using a nested PID controller for position and velocity tracking [README.md:38-43]():
```sh
cd gym_pybullet_drones/examples/
python3 pid.py
python3 pid_velocity.py
```

### Reinforcement Learning (PPO)
The project uses `stable-baselines3` to train policies. The `learn.py` script targets a hover task where the drone must maintain an altitude of $z = 1.0$ (single-agent) or $z = 1.2/0.7$ (multi-agent) [README.md:54-65]().
```sh
# Single agent training
python learn.py 
# Playback trained model
LATEST_MODEL=$(ls -t results | head -n 1) && python play.py --model_path "results/${LATEST_MODEL}/best_model.zip"

# Multi-agent training (2 drones)
python learn.py --multiagent true
```

### Simulation Components and Entities
This diagram maps the high-level simulation concepts to the specific files and classes that implement them.

**System Architecture Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        PHYS["Physics Simulation"]
        RL["RL Training"]
        CTRL["Flight Control"]
        SITL["Software-In-The-Loop"]
    end

    subgraph "Code Entity Space"
        PYB["pybullet (External)"]
        SB3["stable-baselines3 (External)"]
        DSLPID["DSLPIDControl (control/DSLPIDControl.py)"]
        B_AVIARY["BetaAviary (envs/BetaAviary.py)"]
        BASE_AVIARY["BaseAviary (envs/BaseAviary.py)"]
    end

    PHYS --- BASE_AVIARY
    BASE_AVIARY --- PYB
    RL --- SB3
    CTRL --- DSLPID
    SITL --- B_AVIARY
```

**Sources:** [README.md:36-89](), [tests/test_examples.py:1-15]()

## Build System Configuration

The project uses `poetry-core` as the build backend [pyproject.toml:28-30](). The configuration defines the package inclusion and metadata required for distribution.

*   **Package Name**: `gym-pybullet-drones` [pyproject.toml:2-2]()
*   **Version**: `2.2.0` [pyproject.toml:3-3]()
*   **Included Packages**: The `gym_pybullet_drones` directory is the primary source package [pyproject.toml:9-11]().
*   **Python Requirement**: `^3.12` [pyproject.toml:14-14]()

**Sources:** [pyproject.toml:1-30]()

---

# Page: Repository Layout

# Repository Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gym_pybullet_drones/__init__.py](gym_pybullet_drones/__init__.py)
- [gym_pybullet_drones/control/__init__.py](gym_pybullet_drones/control/__init__.py)
- [gym_pybullet_drones/envs/__init__.py](gym_pybullet_drones/envs/__init__.py)
- [gym_pybullet_drones/examples/__init__.py](gym_pybullet_drones/examples/__init__.py)
- [gym_pybullet_drones/utils/__init__.py](gym_pybullet_drones/utils/__init__.py)

</details>



This page provides a technical map of the `gym-pybullet-drones` repository. The project is organized as a modular Python package where the core simulation logic, control algorithms, and reinforcement learning environments are strictly decoupled to allow for high extensibility.

## Directory Structure Overview

The repository is structured as a standard Python package with several specialized sub-packages. The core logic resides within the `gym_pybullet_drones/` directory.

### Repository Map
| Directory | Role | Key Components |
| :--- | :--- | :--- |
| `assets/` | Physical definitions | URDF files, 3D meshes (`.dae`), and aerodynamic properties. |
| `control/` | Flight Control | PID, MRAC, and Geometric controllers. |
| `envs/` | Simulation Envs | Base physics wrappers and Gymnasium-compatible environments. |
| `examples/` | Demonstrations | Scripts for RL training, PID tracking, and SITL. |
| `utils/` | Helpers | Logging, Enums, and real-time synchronization. |
| `tests/` | Quality Assurance | Integration tests for the build and example scripts. |

---

## Core Package: `envs/`

The `envs/` directory is the heart of the repository. It contains the PyBullet physics wrappers and defines the Gymnasium interfaces used for both classical control and reinforcement learning.

### Implementation and Data Flow
The environments follow a hierarchical inheritance structure. `BaseAviary` (and its subclasses) manages the PyBullet server connection, drone spawning, and the physics step loop. The environments are registered with Gymnasium in the top-level `__init__.py` to allow for standard `gymnasium.make()` calls [gym_pybullet_drones/__init__.py:1-21]().

**Key Entities:**
*   `CtrlAviary`: Used for classical control applications where full state access is required [gym_pybullet_drones/envs/CtrlAviary.py]().
*   `HoverAviary` & `MultiHoverAviary`: Specialized environments for single and multi-agent reinforcement learning tasks [gym_pybullet_drones/envs/HoverAviary.py](), [gym_pybullet_drones/envs/MultiHoverAviary.py]().
*   `VelocityAviary`: An environment designed for velocity-target control [gym_pybullet_drones/envs/VelocityAviary.py]().
*   `BetaAviary`: Supports Software-In-The-Loop (SITL) with Betaflight [gym_pybullet_drones/envs/BetaAviary.py]().

### Logic Association: Environment Registration
This diagram illustrates how the code entities in `envs/` are exposed to the user via the Gymnasium registry.

**Environment Registration Mapping**
```mermaid
graph TD
    subgraph "Gymnasium Registry Space"
        REG["gymnasium.envs.registration.register"]
        ID1["'ctrl-aviary-v0'"]
        ID2["'hover-aviary-v0'"]
        ID3["'velocity-aviary-v0'"]
        ID4["'multihover-aviary-v0'"]
    end

    subgraph "Code Entity Space (envs/)"
        CA["class CtrlAviary"]
        HA["class HoverAviary"]
        VA["class VelocityAviary"]
        MA["class MultiHoverAviary"]
        BA["class BetaAviary"]
    end

    REG -->|maps to| CA
    REG -->|maps to| HA
    REG -->|maps to| VA
    REG -->|maps to| MA
    
    ID1 -.-> CA
    ID2 -.-> HA
    ID3 -.-> VA
    ID4 -.-> MA
    
    style REG stroke-dasharray: 5 5
```
**Sources:** [gym_pybullet_drones/__init__.py:1-21](), [gym_pybullet_drones/envs/__init__.py:1-5]()

---

## Flight Control: `control/`

The `control/` directory contains the implementation of flight controllers that translate high-level targets (positions, velocities, or trajectories) into low-level motor commands (RPMs or PWM).

*   **`BaseControl`**: An abstract base class defining the interface for all controllers [gym_pybullet_drones/control/BaseControl.py]().
*   **`DSLPIDControl`**: A nested PID loop (Position -> Attitude -> Rate) specifically tuned for the Crazyflie 2.x models [gym_pybullet_drones/control/DSLPIDControl.py]().
*   **`MRAC`**: A Model Reference Adaptive Controller that adjusts gains online to compensate for model uncertainties [gym_pybullet_drones/examples/mrac.py]().

---

## Utilities and Assets: `utils/` & `assets/`

These directories provide the supporting infrastructure for the simulation.

### `utils/` Package
*   **`enums.py`**: Defines strictly typed enumerations for `DroneModel`, `Physics` (e.g., `PYB_DW` for downwash), and `ActionType` [gym_pybullet_drones/utils/enums.py]().
*   **`Logger`**: A high-performance utility that uses pre-allocated NumPy buffers to record drone states and control signals for post-simulation analysis [gym_pybullet_drones/utils/Logger.py]().
*   **`utils.py`**: Contains the `sync()` function, which throttles the simulation loop to match real-world wall-clock time [gym_pybullet_drones/utils/utils.py]().

### `assets/` Directory
Contains the `URDF` (Unified Robot Description Format) files that PyBullet loads. These files are not just visual; they contain custom XML tags for aerodynamic coefficients (drag, ground effect, downwash) used by the physics engine. It also includes the `clone_bfs.sh` script for Betaflight SITL setup [README.md:81-83]().

---

## Examples and Testing: `examples/` & `tests/`

### `examples/`
This directory serves as the primary documentation-by-example. 
*   **`pid.py`**: Demonstrates multi-drone flight using `DSLPIDControl` [README.md:42]().
*   **`learn.py`**: Entry point for training RL agents using Stable Baselines3 [README.md:60-64]().
*   **`beta.py`**: Example for Betaflight SITL integration [README.md:87]().

### `tests/`
The test suite ensures repository integrity. `test_build.py` validates the installation and environment registration, while `test_examples.py` performs smoke tests on the example scripts to ensure no regressions in the simulation loop or physics calculations [README.md:70-76]().

### System Interconnection: Simulation Lifecycle
The following diagram shows the data flow between the top-level packages during a single simulation step.

**Simulation Step Data Flow**
```mermaid
sequenceDiagram
    participant S as "Script (examples/)"
    participant E as "Environment (envs/)"
    participant C as "Controller (control/)"
    participant U as "Utilities (utils/)"

    S->>E: step(action)
    E->>E: _physics(rpm, i)
    Note over E: Uses constants from assets/*.urdf
    E->>S: observation, reward, terminated, truncated, info
    S->>C: computeControlFromState(control_state)
    C-->>S: next_action (RPMs)
    S->>U: Logger.log(drone_id, state, ...)
    S->>U: sync(i, start_time, timestep)
```
**Sources:** [gym_pybullet_drones/__init__.py:1-21](), [gym_pybullet_drones/envs/__init__.py:1-5](), [README.md:41-65]()

---

# Page: Core Simulation Architecture

# Core Simulation Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_pybullet_drones/__init__.py](gym_pybullet_drones/__init__.py)
- [gym_pybullet_drones/envs/BaseAviary.py](gym_pybullet_drones/envs/BaseAviary.py)
- [gym_pybullet_drones/envs/__init__.py](gym_pybullet_drones/envs/__init__.py)

</details>



The core simulation architecture of `gym-pybullet-drones` is built upon a hierarchical wrapping of the **PyBullet** physics engine within the **Gymnasium** interface. It provides a multi-drone environment where physics updates, aerodynamic models, and control loops are synchronized to facilitate both classical control research and Reinforcement Learning (RL).

### Simulation Hierarchy

The architecture is organized into three primary layers: the physics wrapper, the control/task interface, and the specialized firmware integration.

| Layer | Primary Class | Purpose |
| :--- | :--- | :--- |
| **Physics Wrapper** | `BaseAviary` | Handles PyBullet connection, URDF loading, and low-level physics stepping. |
| **Control Interface** | `CtrlAviary` | Provides a standard interface for multi-drone control using raw RPMs. |
| **RL Layer** | `BaseRLAviary` | Adapts the simulation for RL with specific observation and action spaces. |
| **SITL Layer** | `BetaAviary` / `CFAviary` | Integrates external flight controller firmware (Betaflight/Crazyflie). |

### Class Inheritance and Relationships

The following diagram illustrates how the core classes relate to each other and how they map to the underlying PyBullet engine.

**Aviary Class Hierarchy and Engine Mapping**
```mermaid
classDiagram
    class Gymnasium_Env["gymnasium.Env"] {
        <<interface>>
    }
    class BaseAviary["BaseAviary"] {
        -int CLIENT
        -int NUM_DRONES
        -Physics PHYSICS
        +_parseURDFParameters()
        +_updateAndStoreDroneState()
    }
    class CtrlAviary["CtrlAviary"] {
        +_actionSpace()
        +_observationSpace()
    }
    class BaseRLAviary["BaseRLAviary"] {
        -ActionType ACTION_TYPE
        -ObservationType OBS_TYPE
    }
    
    Gymnasium_Env <|-- BaseAviary : [gym_pybullet_drones/envs/BaseAviary.py:18]()
    BaseAviary <|-- CtrlAviary : [gym_pybullet_drones/envs/CtrlAviary.py:7]()
    BaseAviary <|-- BaseRLAviary
    
    BaseAviary --> PyBullet : "p.connect() / p.stepSimulation()"
    BaseAviary --> URDF : "self._parseURDFParameters()"
```
**Sources:** [gym_pybullet_drones/envs/BaseAviary.py:18-113](), [gym_pybullet_drones/envs/CtrlAviary.py:7-70]()

---

### Physics Step Lifecycle

The simulation operates on two distinct frequencies: the **PyBullet frequency** (`pyb_freq`) and the **Control frequency** (`ctrl_freq`). This allows the physics engine to run at a higher resolution than the controller, improving numerical stability [gym_pybullet_drones/envs/BaseAviary.py:77-83]().

1.  **Action Pre-processing**: The environment receives an action (e.g., RPMs or high-level commands) and converts it into motor speeds.
2.  **Physics Sub-stepping**: For every control step, the environment performs `PYB_STEPS_PER_CTRL` iterations of the physics engine [gym_pybullet_drones/envs/BaseAviary.py:79-81]().
3.  **Aerodynamics**: During each sub-step, if specific physics modes are enabled (e.g., `Physics.PYB_DW` for downwash), custom forces are applied to the PyBullet bodies.
4.  **State Update**: The state vector (XYZ, Quaternion, RPY, Velocity, Angular Velocity, and RPMs) is updated and returned as an observation.

**Step Execution Flow**
```mermaid
sequenceDiagram
    participant U as "User/Agent"
    participant E as "BaseAviary::step()"
    participant P as "PyBullet::stepSimulation()"

    U->>E: step(action)
    E->>E: _preprocessAction(action)
    loop "PYB_STEPS_PER_CTRL"
        E->>E: _applyForces()
        E->>P: p.stepSimulation()
    end
    E->>E: _computeObs()
    E->>E: _computeReward()
    E-->>U: obs, reward, terminated, truncated, info
```
**Sources:** [gym_pybullet_drones/envs/BaseAviary.py:73-83](), [gym_pybullet_drones/envs/BaseAviary.py:189-218]()

---

### Key Components

#### BaseAviary: Physics Engine Wrapper
`BaseAviary` is the foundational class that abstracts the PyBullet engine. It handles the initialization of the simulation client, the loading of drone URDFs, and the management of multi-drone states [gym_pybullet_drones/envs/BaseAviary.py:25-147]().
For details, see [BaseAviary: Physics Engine Wrapper](#2.1).

#### RL Environment Layer
Building on `BaseAviary`, the RL layer introduces `BaseRLAviary` to handle the complexities of Reinforcement Learning, such as normalizing action spaces (RPM, PID, or Velocity) and defining observation types (Kinematic or Vision-based).
For details, see [RL Environment Layer: BaseRLAviary and Task Environments](#2.2).

#### Drone Models and Assets
The simulation supports various drone configurations (CF2X, CF2P, RACE) defined via URDF files. These files contain not only the visual and collision meshes but also custom `<properties>` tags for aerodynamic coefficients [gym_pybullet_drones/envs/BaseAviary.py:94-113]().
For details, see [Drone Models and URDF Assets](#2.3).

#### Multi-Drone Support
The architecture is natively multi-agent. The `NUM_DRONES` parameter determines the shape of observation and action buffers, allowing for the simulation of swarms and the calculation of adjacency matrices for local communication [gym_pybullet_drones/envs/BaseAviary.py:47-50](). Concrete environments like `MultiHoverAviary` leverage this for multi-agent tasks [gym_pybullet_drones/envs/MultiHoverAviary.py:12-25]().

**Sources:** [gym_pybullet_drones/envs/BaseAviary.py:25-72](), [gym_pybullet_drones/envs/MultiHoverAviary.py:12-25](), [gym_pybullet_drones/__init__.py:3-21]()

---

# Page: BaseAviary: Physics Engine Wrapper

# BaseAviary: Physics Engine Wrapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_pybullet_drones/assets/cf2.dae](gym_pybullet_drones/assets/cf2.dae)
- [gym_pybullet_drones/assets/cf2p.urdf](gym_pybullet_drones/assets/cf2p.urdf)
- [gym_pybullet_drones/assets/cf2x.urdf](gym_pybullet_drones/assets/cf2x.urdf)
- [gym_pybullet_drones/envs/BaseAviary.py](gym_pybullet_drones/envs/BaseAviary.py)
- [gym_pybullet_drones/envs/CtrlAviary.py](gym_pybullet_drones/envs/CtrlAviary.py)
- [gym_pybullet_drones/envs/VelocityAviary.py](gym_pybullet_drones/envs/VelocityAviary.py)

</details>



The `BaseAviary` class serves as the fundamental interface between the Python environment and the PyBullet physics engine. It handles the loading of drone assets, configuration of physical properties, management of multi-drone states, and the implementation of various aerodynamic models.

## Class Hierarchy and Purpose

`BaseAviary` inherits from `gym.Env` [gym_pybullet_drones/envs/BaseAviary.py:18-19]() and provides the boilerplate for simulation stepping, state retrieval, and rendering. `CtrlAviary` is a specialized subclass designed for control applications, defining specific observation and action spaces based on raw RPM commands [gym_pybullet_drones/envs/CtrlAviary.py:7-12](). `VelocityAviary` further extends this by integrating `DSLPIDControl` to allow high-level velocity commands as actions [gym_pybullet_drones/envs/VelocityAviary.py:9-10]().

### Initialization and URDF Parsing
During `__init__`, the environment parses the URDF file associated with the selected `DroneModel` [gym_pybullet_drones/envs/BaseAviary.py:94-96](). Unlike standard URDFs, these files contain a custom `<properties>` tag used to define aerodynamic coefficients [gym_pybullet_drones/assets/cf2x.urdf:5-5]().

The function `_parseURDFParameters()` extracts these values to populate simulation constants:
*   **Mass (M) and Inertia (J):** Standard rigid body properties [gym_pybullet_drones/envs/BaseAviary.py:97-101]().
*   **Thrust (KF) and Torque (KM) Coefficients:** Used to convert RPM to forces and moments [gym_pybullet_drones/envs/BaseAviary.py:102-103]().
*   **Aerodynamic Coefficients:** Ground effect, drag, and downwash constants [gym_pybullet_drones/envs/BaseAviary.py:108-113]().

**Sources:** [gym_pybullet_drones/envs/BaseAviary.py:25-113](), [gym_pybullet_drones/envs/CtrlAviary.py:7-70](), [gym_pybullet_drones/assets/cf2x.urdf:1-5](), [gym_pybullet_drones/envs/VelocityAviary.py:14-78]()

## Physics Engine Lifecycle

The simulation operates on two distinct frequencies: `PYB_FREQ` (internal PyBullet physics) and `CTRL_FREQ` (the environment step frequency) [gym_pybullet_drones/envs/BaseAviary.py:77-78](). The ratio between these, `PYB_STEPS_PER_CTRL`, determines how many physics sub-steps occur per environment `step()` [gym_pybullet_drones/envs/BaseAviary.py:81-81]().

### The Step and Reset Cycle

#### Environment Step Logic
The `step()` function follows a rigorous sequence to ensure physics and aerodynamics are applied correctly before state retrieval.

| Step | Function / Entity | Description |
| :--- | :--- | :--- |
| 1 | `_preprocessAction()` | Clips and validates input RPMs or converts high-level commands [gym_pybullet_drones/envs/CtrlAviary.py:121-140](), [gym_pybullet_drones/envs/VelocityAviary.py:129-170](). |
| 2 | Sub-step Loop | Iterates `PYB_STEPS_PER_CTRL` times [gym_pybullet_drones/envs/BaseAviary.py:192-192](). |
| 3 | Aerodynamics | Applies forces based on the selected `Physics` mode [gym_pybullet_drones/envs/BaseAviary.py:194-204](). |
| 4 | `p.stepSimulation()` | Advances the PyBullet world [gym_pybullet_drones/envs/BaseAviary.py:206-206](). |
| 5 | State Update | Updates internal state buffers [gym_pybullet_drones/envs/BaseAviary.py:209-209](). |

#### Simulation Reset
The `reset()` method re-initializes the PyBullet world, re-loads URDFs, and places drones at their `initial_xyzs` and `initial_rpys` [gym_pybullet_drones/envs/BaseAviary.py:154-180]().

**Sources:** [gym_pybullet_drones/envs/BaseAviary.py:154-220](), [gym_pybullet_drones/envs/CtrlAviary.py:121-140](), [gym_pybullet_drones/envs/VelocityAviary.py:129-170]()

## Physics Modes and Aerodynamics

The `Physics` enum determines which forces are applied to the drone during the simulation sub-steps [gym_pybullet_drones/envs/BaseAviary.py:91-91]().

### Aerodynamic Sub-models
1.  **PYB (Base):** Only standard PyBullet rigid body dynamics and gravity.
2.  **DYN (Explicit):** Uses an explicit analytical model for dynamics, bypassing the PyBullet solver for thrust/torque forces.
3.  **PYB_GND (Ground Effect):** Simulates the increase in lift when flying near a surface using the `GND_EFF_COEFF` [gym_pybullet_drones/envs/BaseAviary.py:108-108]().
4.  **PYB_DRAG (Drag):** Applies parasitic drag forces based on the drone's velocity and `DRAG_COEFF` [gym_pybullet_drones/envs/BaseAviary.py:110-110]().
5.  **PYB_DW (Downwash):** Simulates the aerodynamic interference caused by one drone flying above another using `DW_COEFF` parameters [gym_pybullet_drones/envs/BaseAviary.py:111-113]().

### Data Flow: Action to Simulation State
The following diagram illustrates how raw actions move through the physics wrapper to update the environment state.

**Logic Flow: Action to State Update**
```mermaid
graph TD
    "Action_Input" --> "preprocessAction()[CtrlAviary.py:121]"
    "preprocessAction()[CtrlAviary.py:121]" -- "Clipped_RPMs" --> "step()[BaseAviary.py:186]"
    subgraph "Physics_Substep_Loop"
        "step()[BaseAviary.py:186]" -- "Physics_Enum" --> "apply_Forces"
        "apply_Forces" -- "Ground_Effect" --> "PYB_GND[BaseAviary.py:444]"
        "apply_Forces" -- "Drag" --> "PYB_DRAG[BaseAviary.py:471]"
        "apply_Forces" -- "Downwash" --> "PYB_DW[BaseAviary.py:494]"
        "PYB_GND[BaseAviary.py:444]" --> "p.stepSimulation()"
        "PYB_DRAG[BaseAviary.py:471]" --> "p.stepSimulation()"
        "PYB_DW[BaseAviary.py:494]" --> "p.stepSimulation()"
    end
    "p.stepSimulation()" --> "getDroneStateVector()[BaseAviary.py:560]"
    "getDroneStateVector()[BaseAviary.py:560]" -- "20_Element_Vector" --> "computeObs()[CtrlAviary.py:106]"
```

**Sources:** [gym_pybullet_drones/envs/BaseAviary.py:440-550](), [gym_pybullet_drones/envs/CtrlAviary.py:106-117](), [gym_pybullet_drones/envs/BaseAviary.py:186-220]()

## State Management and Vision

### Multi-Drone State Vector
The environment maintains a state vector for each drone, retrieved via `_getDroneStateVector(nth_drone)`. This vector contains 20 elements:
*   **Pos (3):** X, Y, Z in world coordinates [gym_pybullet_drones/envs/CtrlAviary.py:99-101]().
*   **Quat (4):** Orientation quaternion [gym_pybullet_drones/envs/CtrlAviary.py:99-101]().
*   **RPY (3):** Roll, pitch, yaw angles [gym_pybullet_drones/envs/CtrlAviary.py:99-101]().
*   **Lin_Vel (3):** Linear velocity [gym_pybullet_drones/envs/CtrlAviary.py:99-101]().
*   **Ang_Vel (3):** Angular velocity [gym_pybullet_drones/envs/CtrlAviary.py:99-101]().
*   **Last_Action (4):** The RPMs applied in the previous step [gym_pybullet_drones/envs/CtrlAviary.py:99-101]().

### Vision System
If `vision_attributes` is enabled, the environment allocates buffers for RGB, Depth, and Segmentation images [gym_pybullet_drones/envs/BaseAviary.py:133-140]().
*   **Resolution:** Defaults to 64x48 pixels [gym_pybullet_drones/envs/BaseAviary.py:135-135]().
*   **Capture Frequency:** Determined by `IMG_FRAME_PER_SEC` [gym_pybullet_drones/envs/BaseAviary.py:136-137]().
*   **Rendering:** Uses `p.getCameraImage()` to simulate onboard cameras for each drone [gym_pybullet_drones/envs/BaseAviary.py:793-814]().

**Sources:** [gym_pybullet_drones/envs/BaseAviary.py:129-146](), [gym_pybullet_drones/envs/BaseAviary.py:560-600](), [gym_pybullet_drones/envs/CtrlAviary.py:90-117]()

## Implementation Summary

**Entity Mapping: Code to Simulation Concepts**
```mermaid
graph LR
    subgraph "PyBullet_Interface"
        "p.loadURDF()" -- "Loads" --> "DRONE_MODEL[BaseAviary.py:88]"
        "p.applyExternalForce()" -- "Implements" --> "Physics_Models[BaseAviary.py:91]"
    end
    subgraph "BaseAviary_Core"
        "BaseAviary[BaseAviary.py:18]" -- "manages" --> "NUM_DRONES[BaseAviary.py:85]"
        "BaseAviary[BaseAviary.py:18]" -- "calls" --> "_parseURDFParameters()"
        "_parseURDFParameters()" -- "reads" --> "properties_tag[cf2x.urdf:5]"
    end
    subgraph "Gym_Interface"
        "CtrlAviary[CtrlAviary.py:7]" -- "defines" --> "_observationSpace()[CtrlAviary.py:90]"
        "VelocityAviary[VelocityAviary.py:9]" -- "defines" --> "_actionSpace()[VelocityAviary.py:82]"
    end
```

**Sources:** [gym_pybullet_drones/envs/BaseAviary.py:18-113](), [gym_pybullet_drones/envs/CtrlAviary.py:7-102](), [gym_pybullet_drones/envs/VelocityAviary.py:9-110](), [gym_pybullet_drones/assets/cf2x.urdf:1-5]()

---

# Page: RL Environment Layer: BaseRLAviary and Task Environments

# RL Environment Layer: BaseRLAviary and Task Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_pybullet_drones/__init__.py](gym_pybullet_drones/__init__.py)
- [gym_pybullet_drones/envs/BaseRLAviary.py](gym_pybullet_drones/envs/BaseRLAviary.py)
- [gym_pybullet_drones/envs/CtrlAviary.py](gym_pybullet_drones/envs/CtrlAviary.py)
- [gym_pybullet_drones/envs/HoverAviary.py](gym_pybullet_drones/envs/HoverAviary.py)
- [gym_pybullet_drones/envs/MultiHoverAviary.py](gym_pybullet_drones/envs/MultiHoverAviary.py)
- [gym_pybullet_drones/envs/VelocityAviary.py](gym_pybullet_drones/envs/VelocityAviary.py)
- [gym_pybullet_drones/envs/__init__.py](gym_pybullet_drones/envs/__init__.py)

</details>



The RL environment layer provides a standardized interface for Reinforcement Learning (RL) using the Gymnasium API. It extends the core simulation logic of `BaseAviary` to handle action preprocessing, observation shaping, reward computation, and episode termination logic.

## BaseRLAviary: The RL Foundation

`BaseRLAviary` is the abstract superclass for all RL-specific environments [gym_pybullet_drones/envs/BaseRLAviary.py:11-12](). It manages action buffering, integrates high-level controllers (PID/Velocity), and defines the structure for observations and actions based on `ActionType` and `ObservationType` enums.

### Action and Observation Spaces
The action space is defined as a `spaces.Box` with values clipped between -1 and 1 [gym_pybullet_drones/envs/BaseRLAviary.py:150-156](). The internal size of this box depends on the `ActionType`:
*   **RPM**: 4 values (PWM/RPM for each motor) [gym_pybullet_drones/envs/BaseRLAviary.py:141-142]().
*   **VEL**: 4 values (X, Y, Z velocity components and a magnitude factor) [gym_pybullet_drones/envs/BaseRLAviary.py:141-142]().
*   **PID**: 3 values (Target X, Y, Z positions) [gym_pybullet_drones/envs/BaseRLAviary.py:143-144]().
*   **ONE_D_RPM / ONE_D_PID**: 1 value (Vertical axis control) [gym_pybullet_drones/envs/BaseRLAviary.py:145-146]().

The observation space typically defaults to `ObservationType.KIN` (Kinematic), which provides a 20-element state vector per drone including position, quaternion, Euler angles, linear/angular velocities, and current motor RPMs [gym_pybullet_drones/envs/BaseRLAviary.py:189-191]().

### Action Buffering and Preprocessing
`BaseRLAviary` maintains an `action_buffer` using a `collections.deque` to store the last 0.5 seconds of actions [gym_pybullet_drones/envs/BaseRLAviary.py:65-67]().

The `_preprocessAction` method converts RL agent outputs (normalized -1 to 1) into physical motor RPMs:
*   **RPM Type**: Maps -1...1 to 0...`MAX_RPM` [gym_pybullet_drones/envs/BaseRLAviary.py:349]().
*   **VEL Type**: Uses an internal `DSLPIDControl` instance to calculate necessary RPMs to achieve the commanded velocity vector [gym_pybullet_drones/envs/BaseRLAviary.py:349]().

**Sources:** [gym_pybullet_drones/envs/BaseRLAviary.py:11-349](), [gym_pybullet_drones/utils/enums.py:1-40]()

### Action Processing Flow
The following diagram illustrates how a normalized RL action is transformed into PyBullet motor commands.

**Action Preprocessing Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["RL Agent Policy"]
        B["High-level Command"]
        C["Motor Control"]
    end

    subgraph "Code Entity Space"
        direction TB
        A -->|"action [-1, 1]"| PRE["BaseRLAviary._preprocessAction()"]
        PRE -->|"ActionType.VEL"| PID["DSLPIDControl.computeControl()"]
        PRE -->|"ActionType.RPM"| MAP["Direct Mapping to MAX_RPM"]
        PID --> OUT["RPM Vector [4]"]
        MAP --> OUT
        OUT -->|"p.setJointMotorControlMultiDof"| PHYS["BaseAviary._physics()"]
    end
```
**Sources:** [gym_pybullet_drones/envs/BaseRLAviary.py:349](), [gym_pybullet_drones/control/DSLPIDControl.py:1-50]()

---

## Concrete Task Environments

### HoverAviary (Single-Agent)
`HoverAviary` implements a classic hovering task where a single drone must maintain a position at `[0, 0, 1]` [gym_pybullet_drones/envs/HoverAviary.py:51-54]().

*   **Reward Function**: Based on the negative 4th power of the Euclidean distance to the target: `max(0, 2 - dist**4)` [gym_pybullet_drones/envs/HoverAviary.py:77-79]().
*   **Termination**: Occurs if the drone is within 0.0001m of the target [gym_pybullet_drones/envs/HoverAviary.py:92-94]().
*   **Truncation**: Occurs if the drone exceeds a boundary (1.5m in X/Y, 2.0m in Z), tilts more than ~23 degrees (`0.4` radians), or the 8-second time limit is reached [gym_pybullet_drones/envs/HoverAviary.py:109-115]().

**Sources:** [gym_pybullet_drones/envs/HoverAviary.py:6-118]()

### MultiHoverAviary (Multi-Agent)
`MultiHoverAviary` extends the hover task to multiple drones, often used for leader-follower or formation flight RL [gym_pybullet_drones/envs/MultiHoverAviary.py:6-7](). Each drone $i$ is assigned a unique target height `1/(i+1)` above its starting position [gym_pybullet_drones/envs/MultiHoverAviary.py:71-72]().

**Sources:** [gym_pybullet_drones/envs/MultiHoverAviary.py:11-130]()

### VelocityAviary
`VelocityAviary` is designed for high-level planning where the RL agent commands velocity vectors rather than raw motor speeds [gym_pybullet_drones/envs/VelocityAviary.py:9-10]().
*   **Control Loop**: It uses `DSLPIDControl` to translate the 4D action vector (X, Y, Z velocity + magnitude) into motor RPMs [gym_pybullet_drones/envs/VelocityAviary.py:158-164]().
*   **Speed Limit**: Enforces a maximum target speed based on `MAX_SPEED_KMH` [gym_pybullet_drones/envs/VelocityAviary.py:78]().

**Sources:** [gym_pybullet_drones/envs/VelocityAviary.py:9-164]()

---

## Gymnasium Registration

The environments are registered with Gymnasium in the package root, allowing them to be instantiated via `gymnasium.make()`.

| Task | Gym ID | Class |
| :--- | :--- | :--- |
| Single-Agent Hover | `hover-aviary-v0` | `HoverAviary` |
| Multi-Agent Hover | `multihover-aviary-v0` | `MultiHoverAviary` |
| Velocity Control | `velocity-aviary-v0` | `VelocityAviary` |
| Low-level Control | `ctrl-aviary-v0` | `CtrlAviary` |

**Sources:** [gym_pybullet_drones/__init__.py:3-21](), [gym_pybullet_drones/envs/__init__.py:1-5]()

---

## Environment Lifecycle and Data Flow

The following diagram maps the logical RL loop to the specific class methods in the `gym-pybullet-drones` architecture.

**RL Environment Loop Mapping**
```mermaid
sequenceDiagram
    participant Agent as RL Agent (e.g. SB3 PPO)
    participant Env as Task Environment (HoverAviary)
    participant BaseRL as BaseRLAviary
    participant PyB as PyBullet (BaseAviary)

    Agent->>Env: step(action)
    Env->>BaseRL: _preprocessAction(action)
    BaseRL-->>BaseRL: Buffer Action (action_buffer)
    BaseRL->>PyB: _physics(rpm)
    PyB-->>PyB: p.stepSimulation()
    BaseRL->>Env: _computeObs()
    Env->>Env: _computeReward()
    Env->>Env: _computeTerminated() / _computeTruncated()
    Env-->>Agent: obs, reward, terminated, truncated, info
```

**Sources:** [gym_pybullet_drones/envs/BaseRLAviary.py:349](), [gym_pybullet_drones/envs/HoverAviary.py:68-117](), [gym_pybullet_drones/envs/BaseAviary.py:1-100]()

---

# Page: Drone Models and URDF Assets

# Drone Models and URDF Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_pybullet_drones/assets/architrave.urdf](gym_pybullet_drones/assets/architrave.urdf)
- [gym_pybullet_drones/assets/box.urdf](gym_pybullet_drones/assets/box.urdf)
- [gym_pybullet_drones/assets/cf2.dae](gym_pybullet_drones/assets/cf2.dae)
- [gym_pybullet_drones/assets/cf2p.urdf](gym_pybullet_drones/assets/cf2p.urdf)
- [gym_pybullet_drones/assets/cf2x.urdf](gym_pybullet_drones/assets/cf2x.urdf)
- [gym_pybullet_drones/assets/racer.urdf](gym_pybullet_drones/assets/racer.urdf)
- [gym_pybullet_drones/examples/debug.py](gym_pybullet_drones/examples/debug.py)
- [gym_pybullet_drones/utils/enums.py](gym_pybullet_drones/utils/enums.py)

</details>



This page documents the physical and aerodynamic modeling of the drones and obstacles supported in `gym-pybullet-drones`. The simulation relies on Unified Robot Description Format (URDF) files to define kinematics, dynamics, and visual properties, supplemented by a custom XML extension for quadrotor-specific aerodynamic constants.

## Supported Drone Models

The simulation environment supports three primary drone configurations, defined in the `DroneModel` enumeration [gym_pybullet_drones/utils/enums.py:3-9](). Each model corresponds to a specific URDF file located in the `assets/` directory.

| DroneModel Enum | URDF File | Description |
| :--- | :--- | :--- |
| `CF2X` | `cf2x.urdf` | Bitcraze Crazyflie 2.0 in the **X** configuration. |
| `CF2P` | `cf2p.urdf` | Bitcraze Crazyflie 2.0 in the **+** (Plus) configuration. |
| `RACE` | `racer.urdf` | A larger, high-performance racing drone in the X configuration. |

### Model-to-File Mapping
The following diagram illustrates how the `DroneModel` enum identifies the physical assets and their internal URDF structure.

**Drone Model Asset Mapping**
```mermaid
graph TD
    subgraph "Enum Space (enums.py)"
        CF2X["DroneModel.CF2X"]
        CF2P["DroneModel.CF2P"]
        RACE["DroneModel.RACE"]
    end

    subgraph "Asset Files (assets/)"
        URDF_X["cf2x.urdf"]
        URDF_P["cf2p.urdf"]
        URDF_R["racer.urdf"]
        MESH["cf2.dae"]
    end

    CF2X --> URDF_X
    CF2P --> URDF_P
    RACE --> URDF_R

    URDF_X -.-> MESH
    URDF_P -.-> MESH
    URDF_R -.-> MESH
```
Sources: [gym_pybullet_drones/utils/enums.py:3-9](), [gym_pybullet_drones/assets/cf2x.urdf:1-5](), [gym_pybullet_drones/assets/cf2p.urdf:1-5](), [gym_pybullet_drones/assets/racer.urdf:1-5]()

---

## URDF Structure and Custom Properties

While standard URDFs define links and joints, `gym-pybullet-drones` uses a custom `<properties>` tag [gym_pybullet_drones/assets/cf2x.urdf:5]() to store aerodynamic coefficients. These values are parsed by the simulation engine to compute forces and moments when advanced physics modes (e.g., `PYB_GND`, `PYB_DRAG`, `PYB_DW`) are active.

### Aerodynamic Constants
The `<properties>` tag includes the following attributes:

*   `arm`: The distance from the center of mass to the motor axis (meters).
*   `kf`: The thrust coefficient ($F = kf \cdot \omega^2$).
*   `km`: The torque coefficient ($M = km \cdot \omega^2$).
*   `thrust2weight`: The ratio of maximum thrust to total weight.
*   `gnd_eff_coeff`: Coefficient for ground effect modeling.
*   `prop_radius`: Radius of the propellers (meters).
*   `drag_coeff_xy` / `drag_coeff_z`: Coefficients for parasitic drag in the horizontal and vertical planes.
*   `dw_coeff_1/2/3`: Constants used for the downwash model.

### Comparison of Model Properties

| Property | `cf2x.urdf` [5]() | `cf2p.urdf` [5]() | `racer.urdf` [5]() |
| :--- | :--- | :--- | :--- |
| **Mass** | 0.027 kg | 0.027 kg | 0.830 kg |
| **Arm Length** | 0.0397 m | 0.0397 m | 0.109 m |
| **kf** | 3.16e-10 | 3.16e-10 | 8.47e-9 |
| **km** | 7.94e-12 | 7.94e-12 | 2.13e-11 |
| **Max Speed** | 30 km/h | 30 km/h | 200 km/h |

### Link and Joint Configuration
Each drone URDF defines a `base_link` containing the inertial, visual, and collision properties [gym_pybullet_drones/assets/cf2x.urdf:7-38](). The propellers are defined as child links (`prop0_link` through `prop3_link`) connected via fixed joints to the base [gym_pybullet_drones/assets/cf2x.urdf:40-86]().

*   **CF2X**: Motors are positioned at $(\pm 0.028, \pm 0.028)$ to form the X shape [gym_pybullet_drones/assets/cf2x.urdf:42-78]().
*   **CF2P**: Motors are positioned on the axes $(0.0397, 0), (0, 0.0397), (-0.0397, 0), (0, -0.0397)$ to form the + shape [gym_pybullet_drones/assets/cf2p.urdf:42-82]().

Sources: [gym_pybullet_drones/assets/cf2x.urdf:5-86](), [gym_pybullet_drones/assets/cf2p.urdf:5-82](), [gym_pybullet_drones/assets/racer.urdf:5-13]()

---

## Visual Assets and Meshes

The 3D representation of the drones uses the COLLADA (`.dae`) format.

*   **cf2.dae**: A high-detail mesh of the Bitcraze Crazyflie 2.0 [gym_pybullet_drones/assets/cf2.dae:1-12](). 
*   **Scaling**: The `racer.urdf` reuses the `cf2.dae` mesh but applies a `scale="3 3 3"` to approximate the larger size of a racing quadrotor [gym_pybullet_drones/assets/racer.urdf:18]().
*   **Rotation**: The visual origin is often rotated (e.g., `rpy="0 0 55"`) within the URDF to align the mesh's internal orientation with the URDF's coordinate system [gym_pybullet_drones/assets/cf2x.urdf:22]().

Sources: [gym_pybullet_drones/assets/cf2.dae:1-12](), [gym_pybullet_drones/assets/cf2x.urdf:22-25](), [gym_pybullet_drones/assets/racer.urdf:18]()

---

## Obstacles and Environment Assets

In addition to drones, the repository includes URDFs for environment objects used in examples and debugging.

### Architrave
The `architrave.urdf` defines a simple horizontal beam used for obstacle avoidance tasks.
*   **Geometry**: A box of size `0.8 x 0.05 x 0.05` meters [gym_pybullet_drones/assets/architrave.urdf:16]().
*   **Mass**: 0.3 kg [gym_pybullet_drones/assets/architrave.urdf:9]().

### Box
The `box.urdf` is a primitive object used for debugging and collision testing.
*   **Geometry**: A box of size `0.05 x 0.05 x 0.1` meters [gym_pybullet_drones/assets/box.urdf:12]().
*   **Usage**: Demonstrated in `debug.py` where two boxes (`ROBOT_1`, `ROBOT_2`) are loaded to test external force and torque application [gym_pybullet_drones/examples/debug.py:19-20]().

### Internal Asset Relationships
The following diagram shows how the simulation environments load these assets during initialization.

**Simulation Asset Initialization**
```mermaid
graph LR
    subgraph "Simulation Engine"
        BA["BaseAviary"]
    end

    subgraph "URDF Assets"
        D_URDF["Drone URDFs (cf2x, cf2p, racer)"]
        O_URDF["Obstacle URDFs (architrave, box)"]
    end

    subgraph "PyBullet"
        LOAD["p.loadURDF()"]
    end

    BA -- "Iterates through num_drones" --> D_URDF
    BA -- "Optional Environment Setup" --> O_URDF
    D_URDF --> LOAD
    O_URDF --> LOAD
    LOAD -- "Returns" --> ID["Unique Object ID"]
```

Sources: [gym_pybullet_drones/assets/architrave.urdf:1-32](), [gym_pybullet_drones/assets/box.urdf:1-16](), [gym_pybullet_drones/examples/debug.py:19-20]()

---

# Page: Flight Control

# Flight Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_pybullet_drones/control/BaseControl.py](gym_pybullet_drones/control/BaseControl.py)
- [gym_pybullet_drones/control/__init__.py](gym_pybullet_drones/control/__init__.py)

</details>



The flight control subsystem provides the logic necessary to translate high-level setpoints (position, velocity, orientation) into low-level actuator commands (motor RPMs). It is designed to be modular, allowing users to swap between classical PID controllers, geometric controllers, and adaptive control schemes.

## BaseControl Architecture

All controllers in the repository inherit from the `BaseControl` abstract class [gym_pybullet_drones/control/BaseControl.py:8-14](). This base class handles the extraction of physical parameters from URDF files, such as mass, gravity, and thrust/torque coefficients ($k_f, k_m$) [gym_pybullet_drones/control/BaseControl.py:32-40]().

### Integration with Simulation
Controllers typically interface with the simulation via the `computeControlFromState` method [gym_pybullet_drones/control/BaseControl.py:55-93](). This method accepts the standard 20-element state vector returned by the environment and maps it to the internal `computeControl` implementation by unpacking the state into position, quaternion, velocity, and angular velocity [gym_pybullet_drones/control/BaseControl.py:84-93]().

### Control Loop Diagram
The following diagram illustrates how the `BaseControl` interface bridges the environment state to specific controller implementations.

**Controller Inheritance and Data Flow**
```mermaid
graph TD
    subgraph "Environment Space"
        Env["BaseAviary.step()"] -- "obs['state'] (20,)" --> State["State Vector"]
    end

    subgraph "Code Entity: BaseControl"
        State --> BCFS["computeControlFromState()"]
        BCFS -- "Unpack State" --> CC["computeControl() <br/> (Abstract Interface)"]
    end

    subgraph "Implementation Space"
        CC --> DSL["DSLPIDControl"]
        CC --> CTBR["CTBRControl"]
        CC --> MRAC["MRAC"]
    end

    DSL -- "Return" --> RPM["Motor RPMs"]
    CTBR -- "Return" --> RPM
    MRAC -- "Return" --> RPM

    RPM --> Env
```
**Sources:** [gym_pybullet_drones/control/BaseControl.py:8-134](), [gym_pybullet_drones/control/BaseControl.py:55-93]()

---

## Controller Implementations

### DSLPIDControl: Nested PID Control
The `DSLPIDControl` is the default controller for Crazyflie models (`CF2X`, `CF2P`). It implements a nested loop architecture that uses a rotation matrix error approach for attitude control. It includes a mixer to convert thrust and torques into motor RPMs using model-specific constants like `KF` and `KM` [gym_pybullet_drones/control/BaseControl.py:37-40]().

For details, see [DSLPIDControl: Nested PID Controller](#3.1).

### CTBRControl: Geometric Controller for SITL
The `CTBRControl` (Constant Thrust Body Rate) is primarily used in Software-In-The-Loop (SITL) scenarios involving the `BetaAviary`. It focuses on generating body rates and thrust commands that can be mapped to RC channels for external firmware consumption.

For details, see [CTBRControl: Geometric Controller for SITL](#3.2).

### MRAC: Model Reference Adaptive Controller
The `MRAC` implementation provides an adaptive control strategy that adjusts its gains online to match a reference model's behavior. It utilizes Lyapunov-based adaptive gain update laws to handle model uncertainties.

For details, see [MRAC: Model Reference Adaptive Controller](#3.3).

---

## Summary of Controller Features

| Feature | DSLPIDControl | CTBRControl | MRAC |
| :--- | :--- | :--- | :--- |
| **Primary Target** | CF2X / CF2P | Betaflight SITL | Adaptive Research |
| **Output Type** | RPM | Body Rates / Thrust | RPM |
| **Gains** | Fixed PID | PD | Adaptive (Lyapunov-based) |
| **Interface** | `computeControl` | `computeControl` | `computeControl` |

**Control System Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Target["Target Setpoint"]
        Physics["Drone Dynamics"]
        ControlLogic["Control Algorithm"]
    end

    subgraph "Code Entity Space"
        Target --> SP["target_pos / target_rpy"]
        Physics --> URDF["_getURDFParameter()"]
        ControlLogic --> CC["computeControl()"]
        
        URDF -- "kf / km / m" --> BC["BaseControl.__init__"]
        SP & BC --> CC
    end
```
**Sources:** [gym_pybullet_drones/control/BaseControl.py:18-41](), [gym_pybullet_drones/control/BaseControl.py:97-134](), [gym_pybullet_drones/control/BaseControl.py:171-188]()

---

# Page: DSLPIDControl: Nested PID Controller

# DSLPIDControl: Nested PID Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_pybullet_drones/control/BaseControl.py](gym_pybullet_drones/control/BaseControl.py)
- [gym_pybullet_drones/control/DSLPIDControl.py](gym_pybullet_drones/control/DSLPIDControl.py)
- [gym_pybullet_drones/envs/CtrlAviary.py](gym_pybullet_drones/envs/CtrlAviary.py)
- [gym_pybullet_drones/envs/VelocityAviary.py](gym_pybullet_drones/envs/VelocityAviary.py)

</details>



The `DSLPIDControl` class implements a nested Proportional-Integral-Derivative (PID) control architecture specifically tuned for the Crazyflie 2.x series. It follows a cascaded structure where an outer position control loop generates reference attitudes for an inner attitude control loop. This implementation is based on work from the Dynamic Systems Lab (DSL) at the University of Toronto Institute for Aerospace Studies (UTIAS) [gym_pybullet_drones/control/DSLPIDControl.py:9-20]().

### BaseControl Interface

`DSLPIDControl` inherits from the `BaseControl` abstract class, which defines the standard interface for all controllers in the environment [gym_pybullet_drones/control/DSLPIDControl.py:9-9]().

*   **Initialization**: `BaseControl` parses URDF parameters (mass `m`, thrust coefficient `kf`, and torque coefficient `km`) to calculate gravitational force and motor constants [gym_pybullet_drones/control/BaseControl.py:18-41]().
*   **Interface Method**: `computeControlFromState()` allows the controller to ingest the standard 20-element state vector from `BaseAviary` and map it to the specific arguments required by the PID loops [gym_pybullet_drones/control/BaseControl.py:55-93]().
*   **Reset**: The `reset()` method clears control counters and error integrals to prevent carry-over between simulation runs [gym_pybullet_drones/control/BaseControl.py:45-51]().

**Sources:**
* [gym_pybullet_drones/control/BaseControl.py:8-135]()
* [gym_pybullet_drones/control/DSLPIDControl.py:9-38]()

### Controller Architecture and Data Flow

The controller operates by nesting two distinct PID loops. The outer loop (`_dslPIDPositionControl`) calculates the required thrust and target orientation to reach a spatial waypoint. The inner loop (`_dslPIDAttitudeControl`) then calculates the torques required to achieve that orientation and mixes them with the thrust to produce motor RPMs.

#### Controller Entity Mapping
The following diagram maps the logical control flow to the specific methods and variables within the `DSLPIDControl` class.

```mermaid
graph TD
    subgraph "DSLPIDControl.computeControl()"
        STATE["State Input (cur_pos, cur_quat, cur_vel)"] --> POS_LOOP["_dslPIDPositionControl()"]
        TARGET["Targets (target_pos, target_vel)"] --> POS_LOOP
        
        POS_LOOP --> THRUST["thrust"]
        POS_LOOP --> T_RPY["computed_target_rpy"]
        
        THRUST --> ATT_LOOP["_dslPIDAttitudeControl()"]
        T_RPY --> ATT_LOOP
        
        ATT_LOOP --> MIXER["MIXER_MATRIX"]
        MIXER --> PWM["PWM Conversion"]
        PWM --> RPM["RPM Output"]
    end
```
**Sources:**
* [gym_pybullet_drones/control/DSLPIDControl.py:87-153]()
* [gym_pybullet_drones/control/DSLPIDControl.py:157-165]() (implied structure)

---

### Nested Control Loops

#### 1. Position Control (Outer Loop)
The position controller calculates a desired acceleration vector based on position and velocity errors.
*   **Error Calculation**: It computes `pos_e` (position error) and `vel_e` (velocity error) [gym_pybullet_drones/control/DSLPIDControl.py:138-145]().
*   **Integral Windup Prevention**: The integral of the position error (`self.integral_pos_e`) is updated and clipped to prevent windup [gym_pybullet_drones/control/DSLPIDControl.py:81-81]().
*   **Thrust Calculation**: The vertical component of the calculated acceleration is mapped to a total thrust value, which is then normalized against the drone's mass and gravity constants [gym_pybullet_drones/control/BaseControl.py:35-36]().
*   **Target RPY**: The horizontal components of the desired acceleration are used to solve for the target Roll and Pitch angles required to tilt the drone's thrust vector toward the target [gym_pybullet_drones/control/DSLPIDControl.py:138-145]().

#### 2. Attitude Control (Inner Loop)
The attitude controller uses a rotation matrix approach rather than simple Euler angle subtraction to avoid singularities and gimbal lock issues.
*   **Rotation Error**: It converts the current quaternion and target RPY into rotation matrices. The error is calculated using the rotation matrix approach to determine required torques.
*   **Torque Generation**: Proportional, Integral, and Derivative gains (`P_COEFF_TOR`, `I_COEFF_TOR`, `D_COEFF_TOR`) are applied to the rotation error to generate desired body torques [gym_pybullet_drones/control/DSLPIDControl.py:45-47]().

**Sources:**
* [gym_pybullet_drones/control/DSLPIDControl.py:146-151]()
* [gym_pybullet_drones/control/DSLPIDControl.py:42-47]()

---

### Mixer Matrix and RPM Conversion

Once the total thrust and body torques (Roll, Pitch, Yaw) are calculated, they must be distributed across the four motors. This is handled by the `MIXER_MATRIX`.

#### Configuration Support
The controller supports two physical layouts defined in `DroneModel`:
*   **CF2X (X-Configuration)**: Motors are aligned at 45-degree offsets from the body axes [gym_pybullet_drones/control/DSLPIDControl.py:52-58]().
*   **CF2P (Plus-Configuration)**: Motors are aligned directly along the longitudinal and lateral axes [gym_pybullet_drones/control/DSLPIDControl.py:59-65]().

#### PWM-to-RPM Logic
The Crazyflie firmware uses 16-bit PWM values (0-65535). The simulation maps these to physical RPMs using a linear model:
1.  **Mixing**: The mixer matrix distributes thrust and torques to the four motor channels.
2.  **Clamping**: PWM values are clamped between `MIN_PWM` (20,000) and `MAX_PWM` (65,535) [gym_pybullet_drones/control/DSLPIDControl.py:50-51]().
3.  **Conversion**: RPM is derived using `PWM2RPM_SCALE` (0.2685) and `PWM2RPM_CONST` (4070.3) [gym_pybullet_drones/control/DSLPIDControl.py:48-49]().

```mermaid
classDiagram
    class DSLPIDControl {
        +P_COEFF_FOR: array
        +P_COEFF_TOR: array
        +MIXER_MATRIX: array
        +PWM2RPM_SCALE: float
        +computeControl()
        +_dslPIDPositionControl()
        +_dslPIDAttitudeControl()
    }
    class BaseControl {
        +DRONE_MODEL: DroneModel
        +KF: float
        +KM: float
        +computeControlFromState()
    }
    BaseControl <|-- DSLPIDControl
```

**Sources:**
* [gym_pybullet_drones/control/DSLPIDControl.py:42-65]()
* [gym_pybullet_drones/control/BaseControl.py:8-41]()

### Key Constants and Coefficients

| Category | Parameter | Value / Description |
| :--- | :--- | :--- |
| **Position Gains** | `P_COEFF_FOR` | `[.4, .4, 1.25]` (X, Y, Z) [gym_pybullet_drones/control/DSLPIDControl.py:42]() |
| **Attitude Gains** | `P_COEFF_TOR` | `[70000, 70000, 60000]` (R, P, Y) [gym_pybullet_drones/control/DSLPIDControl.py:45]() |
| **PWM Limits** | `MIN_PWM` / `MAX_PWM` | `20000` / `65535` [gym_pybullet_drones/control/DSLPIDControl.py:50-51]() |
| **Scale** | `PWM2RPM_SCALE` | `0.2685` [gym_pybullet_drones/control/DSLPIDControl.py:48]() |
| **Offset** | `PWM2RPM_CONST` | `4070.3` [gym_pybullet_drones/control/DSLPIDControl.py:49]() |

**Sources:**
* [gym_pybullet_drones/control/DSLPIDControl.py:42-51]()

---

# Page: CTBRControl: Geometric Controller for SITL

# CTBRControl: Geometric Controller for SITL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_pybullet_drones/control/BaseControl.py](gym_pybullet_drones/control/BaseControl.py)
- [gym_pybullet_drones/control/CTBRControl.py](gym_pybullet_drones/control/CTBRControl.py)
- [gym_pybullet_drones/examples/beta.py](gym_pybullet_drones/examples/beta.py)

</details>



The `CTBRControl` (Constant Thrust Body Rate) class implements a geometric controller designed specifically for Software-In-The-Loop (SITL) simulations, such as those involving the `BetaAviary` environment [gym_pybullet_drones/control/CTBRControl.py:13](). Unlike the nested PID controllers used for low-level RPM control (e.g., `DSLPIDControl`), `CTBRControl` outputs a normalized collective thrust and three-axis body rates [gym_pybullet_drones/control/CTBRControl.py:168](). These outputs are typically converted into RC channel commands compatible with external flight control firmware like Betaflight.

### Controller Logic and Position Control

The `CTBRControl` class uses a PD (Proportional-Derivative) control law for position tracking combined with gravity compensation to calculate a desired acceleration vector [gym_pybullet_drones/control/CTBRControl.py:149-155](). This acceleration is projected onto the drone's current Z-body axis to determine the required thrust [gym_pybullet_drones/control/CTBRControl.py:156]().

The orientation control is handled geometrically:
1.  **Target Attitude**: A target rotation matrix is constructed by aligning the drone's Z-axis with the desired acceleration vector [gym_pybullet_drones/control/CTBRControl.py:158-161]().
2.  **Error Computation**: The orientation error is calculated as a quaternion representing the rotation from the current quaternion (`cur_quat`) to the target quaternion (`tar_att`) [gym_pybullet_drones/control/CTBRControl.py:163]().
3.  **Body Rates**: The output body rates are proportional to the vector part of the error quaternion, scaled by the `K_RATES` gain [gym_pybullet_drones/control/CTBRControl.py:164-166]().

#### CTBR Control Data Flow
The following diagram illustrates how the controller processes state information to generate body rate commands.

| System Component | Code Entity |
| :--- | :--- |
| Controller Class | `CTBRControl` [gym_pybullet_drones/control/CTBRControl.py:13]() |
| Control Interface | `computeControlFromState` [gym_pybullet_drones/control/CTBRControl.py:61]() |
| Logic Implementation | `computeControl` [gym_pybullet_drones/control/CTBRControl.py:103]() |

**CTBRControl Logic Flow**
```mermaid
graph TD
    subgraph Input ["Input State & Targets"]
        State["state (20,)"]
        T_Pos["target_pos"]
        T_Vel["target_vel"]
    end

    subgraph Logic ["CTBRControl.computeControl"]
        PD["PD Position Control & Gravity Comp"]
        Acc["tar_acc"]
        Geom["Geometric Attitude Mapping"]
        QErr["q_error (Quaternion Error)"]
    end

    subgraph Output ["Control Output"]
        Thrust["norm_thrust"]
        Rates["body_rates (roll, pitch, yaw)"]
    end

    State --> PD
    T_Pos --> PD
    T_Vel --> PD
    PD --> Acc
    Acc --> Geom
    Geom --> QErr
    QErr --> Rates
    Acc --> Thrust
```
Sources: [gym_pybullet_drones/control/CTBRControl.py:61-168](), [gym_pybullet_drones/control/BaseControl.py:55-93]()

### Integration with BetaAviary SITL

The `BetaAviary` environment utilizes `CTBRControl` to drive the SITL firmware. In the `beta.py` example, the controller is initialized and called within the simulation loop to generate actions for each drone [gym_pybullet_drones/examples/beta.py:79](), [gym_pybullet_drones/examples/beta.py:132-136]().

#### RC Channel Conversion (`ctbr2beta`)
Because Betaflight expects RC stick inputs rather than raw physical units, the environment maps the outputs from `computeControl` to the standard 1000-2000 PWM range used in RC protocols.
- **Throttle**: Normalized thrust is scaled to the 1000-2000 range.
- **Roll/Pitch/Yaw**: Body rates are centered around 1500 (neutral) and scaled according to the firmware's expected sensitivity.

#### SITL Control Architecture
This diagram shows the relationship between the `CTBRControl` logic and the simulation environment as implemented in the `beta.py` example script.

**SITL Control Loop Sequence**
```mermaid
sequenceDiagram
    participant E as "beta.py (Main Loop)"
    participant B as "BetaAviary"
    participant C as "CTBRControl"
    participant S as "Betaflight SITL (UDP)"

    E->>B: step(action)
    B->>S: sendto(fdm_packet) [State]
    S-->>B: recvfrom(pwm_packet) [Motor PWMs]
    B-->>E: return obs (state)
    
    E->>C: computeControlFromState(obs, target)
    C-->>E: return norm_thrust, body_rates
    Note over E: Update action buffer for next step
```
Sources: [gym_pybullet_drones/examples/beta.py:123-139](), [gym_pybullet_drones/control/CTBRControl.py:61-100]()

### Implementation Details

#### Constants and Parameters
The controller extracts physical properties directly from the drone's URDF file to ensure consistency with the simulation [gym_pybullet_drones/control/CTBRControl.py:37-45](). Note that `CTBRControl` re-implements some of the logic found in `BaseControl` but maintains a similar structure for parameter initialization [gym_pybullet_drones/control/BaseControl.py:18-41]().

| Parameter | Description | Source |
| :--- | :--- | :--- |
| `GRAVITY` | Total weight (Mass * g) | [gym_pybullet_drones/control/CTBRControl.py:40]() |
| `KF` | Thrust coefficient | [gym_pybullet_drones/control/CTBRControl.py:42]() |
| `KM` | Torque coefficient | [gym_pybullet_drones/control/CTBRControl.py:44]() |
| `K_P` | Position gains `[3., 3., 8.]` | [gym_pybullet_drones/control/CTBRControl.py:150]() |
| `K_D` | Velocity gains `[2.5, 2.5, 5.]` | [gym_pybullet_drones/control/CTBRControl.py:151]() |
| `K_RATES` | Attitude rate gains `[5., 5., 1.]` | [gym_pybullet_drones/control/CTBRControl.py:152]() |

#### Input State Formatting
In `computeControlFromState`, the controller rearranges the input `state` vector (20 elements) to extract position, velocity, and angular velocity. Notably, it reorders the quaternion from the `BaseAviary` format to the `[w, x, y, z]` format expected by the `transforms3d` library [gym_pybullet_drones/control/CTBRControl.py:91-94]().

Sources: [gym_pybullet_drones/control/CTBRControl.py:13-169](), [gym_pybullet_drones/examples/beta.py:66-139]()

---

# Page: MRAC: Model Reference Adaptive Controller

# MRAC: Model Reference Adaptive Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_pybullet_drones/control/BaseControl.py](gym_pybullet_drones/control/BaseControl.py)
- [gym_pybullet_drones/control/MRACControl.py](gym_pybullet_drones/control/MRACControl.py)
- [gym_pybullet_drones/examples/mrac.py](gym_pybullet_drones/examples/mrac.py)

</details>



The Model Reference Adaptive Controller (MRAC) is an adaptive control implementation designed to handle parameter uncertainties in quadrotor flight. Unlike static PID controllers, MRAC utilizes a reference model to define desired performance and dynamically updates its control gains ($K_x$, $K_r$) using Lyapunov-based adaptation laws to minimize the error between the actual drone state and the reference model state.

### Implementation Overview

The MRAC implementation is contained within the `MRACControl` class, which inherits from `BaseControl` [gym_pybullet_drones/control/MRACControl.py:12-19](). It is specifically compatible with `DroneModel.CF2X`, `DroneModel.CF2P`, and `DroneModel.RACE` [gym_pybullet_drones/control/MRACControl.py:20-22]().

#### System Components Relationship
The following diagram illustrates how the `MRACControl` class interacts with the simulation environment and the reference model components.

**MRAC Control Loop and Data Flow**
```mermaid
graph TD
    subgraph "Reference Model"
        RefModel["Xm (State Reference)"]
        Am["Am (System Matrix)"]
        Bm["Bm (Input Matrix)"]
    end

    subgraph "Adaptive Mechanism"
        UpdateLaws["Lyapunov Update Laws"]
        Kx["Kx (State Gain)"]
        Kr["Kr (Reference Gain)"]
    end

    subgraph "Control Calculation"
        ComputeControl["MRACControl.computeControl()"]
        Mixer["MIXER_MATRIX"]
    end

    Env["CtrlAviary (Simulation)"] -- "cur_pos, cur_quat, cur_vel" --> ComputeControl
    ComputeControl -- "Error (e = X_actual - Xm)" --> UpdateLaws
    UpdateLaws -- "Kx_dot, Kr_dot" --> Kx
    UpdateLaws -- "Kx_dot, Kr_dot" --> Kr
    Kx -- "Gain Feedback" --> ComputeControl
    Kr -- "Gain Feedback" --> ComputeControl
    RefModel -- "Xm" --> ComputeControl
    ComputeControl -- "rpm" --> Env
    ComputeControl -- "Update Xm" --> RefModel
```
Sources: [gym_pybullet_drones/control/MRACControl.py:52-155](), [gym_pybullet_drones/examples/mrac.py:82-90]()

---

### State-Space Model and Initialization

The controller operates on a 12-dimensional state vector $x = [x, y, z, \phi, \theta, \psi, \dot{x}, \dot{y}, \dot{z}, p, q, r]^T$ [gym_pybullet_drones/control/MRACControl.py:57-59](). 

#### Linearized Model
The system matrices $A$ and $B$ are constructed in `_compute_K()`:
- **Matrix A**: Represents the quadrotor dynamics linearized around a hover state, incorporating gravity $g$ and orientation $\psi$ [gym_pybullet_drones/control/MRACControl.py:69-74]().
- **Matrix B**: Maps control inputs (thrust and torques) to state derivatives, utilizing mass and inertia ($I_{xx}, I_{yy}, I_{zz}$) [gym_pybullet_drones/control/MRACControl.py:76-85]().

#### Initialization and Pole Placement
1.  **Pole Placement**: The controller initializes the baseline feedback gain $K$ using `control.place()` to target 12 poles linearly spaced between -1 and -12 [gym_pybullet_drones/control/MRACControl.py:91-92]().
2.  **Reference Gain**: The reference gain `Kr_ref_gain` is initialized using the pseudo-inverse of $B$ and the closed-loop matrix [gym_pybullet_drones/control/MRACControl.py:93]().
3.  **Lyapunov Equation**: The matrix $P$ is solved via `solve_lyapunov` for the equation $A_m^T P + P A_m = -Q$, where $Q$ is an identity matrix scaled by 600 [gym_pybullet_drones/control/MRACControl.py:86-97]().

Sources: [gym_pybullet_drones/control/MRACControl.py:56-104]()

---

### Adaptive Update Laws

The core of the MRAC is the online adaptation of gains $K_x$ and $K_r$. This ensures the drone tracks the reference model even if the physical parameters (like mass or inertia) differ from the model.

| Component | Code Entity | Description |
| :--- | :--- | :--- |
| **State Error** | `e = X_actual - self.Xm` | Difference between drone state and reference model [gym_pybullet_drones/control/MRACControl.py:132](). |
| **Adaptation Rates** | `Gamma_x`, `Gamma_r` | Learning rates for the gain updates, set to $5 \times 10^{-3}$ [gym_pybullet_drones/control/MRACControl.py:99-100](). |
| **Gain Derivatives** | `Kx_dot`, `Kr_dot` | Computed using the error $e$, Lyapunov matrix $P$, and input matrix $B_m$ [gym_pybullet_drones/control/MRACControl.py:133-134](). |
| **Integration** | `self.Kx += Kx_dot * dt` | Gains are updated every control timestep via Euler integration [gym_pybullet_drones/control/MRACControl.py:136-137](). |

Sources: [gym_pybullet_drones/control/MRACControl.py:99-138]()

---

### Control Signal Computation

The `computeControl()` method generates motor RPMs from the adaptive gains [gym_pybullet_drones/control/MRACControl.py:109-118]().

1.  **Reference Input**: The target state $r$ (position, RPY, velocities, rates) is transformed into a reference input $r_t$ using the reference gain [gym_pybullet_drones/control/MRACControl.py:127-128]().
2.  **Adaptive Control Law**: The control signal $u$ is calculated as $u = K_x^T X_{actual} + K_r^T r_t$ [gym_pybullet_drones/control/MRACControl.py:131]().
3.  **Mixing**: The resulting thrust and torques are passed through the `MIXER_MATRIX` to determine PWM values [gym_pybullet_drones/control/MRACControl.py:139-145]().
4.  **RPM Conversion**: PWM values are scaled to RPM using the constants `PWM2RPM_SCALE` (0.2685) and `PWM2RPM_CONST` (4070.3) [gym_pybullet_drones/control/MRACControl.py:30-31, 147]().

**Entity Mapping: Control Logic to Code**
```mermaid
graph LR
    subgraph "MRACControl.py"
        direction TB
        Init["__init__"]
        CompK["_compute_K"]
        CompCtrl["computeControl"]
    end

    subgraph "Physics & Constraints"
        Mixer["MIXER_MATRIX"]
        PWM["PWM2RPM_SCALE/CONST"]
        Limits["MIN/MAX_PWM"]
    end

    Init --> CompK
    CompK -- "Solve P" --> CompCtrl
    CompCtrl -- "Apply Mixer" --> Mixer
    Mixer --> PWM
    PWM --> Limits
```
Sources: [gym_pybullet_drones/control/MRACControl.py:18-51](), [gym_pybullet_drones/control/MRACControl.py:109-155]()

---

### Example Usage: mrac.py

The script `examples/mrac.py` demonstrates the controller by hovering a single drone at $z=1.0$ [gym_pybullet_drones/examples/mrac.py:47-50]().

- **Environment**: Uses `CtrlAviary` with a control frequency of 120Hz and simulation frequency of 240Hz [gym_pybullet_drones/examples/mrac.py:22-23, 50-62]().
- **Controller Setup**: Instantiates the `MRACControl` class for each drone in the simulation [gym_pybullet_drones/examples/mrac.py:75-76]().
- **Simulation Loop**: 
    1.  Retrieves state observation from `env.step()` [gym_pybullet_drones/examples/mrac.py:83]().
    2.  Calls `ctrl.computeControlFromState()` (which wraps `computeControl`) to get RPMs [gym_pybullet_drones/examples/mrac.py:86-90]().
    3.  Logs results to a `Logger` instance and synchronizes with real-time if GUI is enabled [gym_pybullet_drones/examples/mrac.py:93-103]().
    4.  Saves the log as a CSV file named "mrac" upon completion [gym_pybullet_drones/examples/mrac.py:108]().

Sources: [gym_pybullet_drones/examples/mrac.py:1-115]()

---

# Page: SITL Integration

# SITL Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_pybullet_drones/assets/clone_bfs.sh](gym_pybullet_drones/assets/clone_bfs.sh)
- [gym_pybullet_drones/envs/BetaAviary.py](gym_pybullet_drones/envs/BetaAviary.py)

</details>



Software-In-The-Loop (SITL) integration in `gym-pybullet-drones` allows the simulation to interface with real-world flight control firmware. Instead of using the simplified Python-based PID controllers, the physics engine (PyBullet) provides sensor data to the firmware and receives motor commands (RPMs or PWM) in return.

This architecture enables developers to validate flight code, tune parameters, and test mission logic in a high-fidelity virtual environment before deploying to physical hardware.

## Supported Firmware Stacks

The repository supports two primary firmware backends, each catering to different hardware platforms and communication protocols.

### 1. Betaflight SITL
This integration allows the simulation to run the actual C-based Betaflight firmware as an external executable. It is primarily used for high-performance FPV racing drone simulations.

*   **Communication:** Uses UDP sockets to exchange Flight Dynamics Model (FDM) packets [gym_pybullet_drones/envs/BetaAviary.py:105-111]().
*   **Environment:** Implemented in the `BetaAviary` class [gym_pybullet_drones/envs/BetaAviary.py:19-21]().
*   **Setup:** Requires a dedicated script `clone_bfs.sh` to clone, patch, and compile the firmware for SITL use [gym_pybullet_drones/assets/clone_bfs.sh:1-3]().
*   **Control:** Utilizes a specialized `CTBRControl` (Constant Thrust Body Rate) to bridge Python commands to Betaflight RC channels.

For detailed setup and protocol information, see [Betaflight SITL](#4.1).

### 2. Crazyflie Firmware SITL
This integration leverages `pycffirmware`, which provides Python bindings for the official Bitcraze Crazyflie firmware. It is ideal for research involving nano-quadcopters.

*   **Communication:** Direct Python function calls through C-extensions, allowing for tighter integration and cross-platform support.
*   **Environment:** Implemented in the `CFAviary` class.
*   **Firmware Lifecycle:** Simulates the internal Crazyflie state, including sensor fusion and the high-level commander.
*   **Features:** Supports both the standard PID and the Mellinger controller.

For implementation details and API usage, see [Crazyflie Firmware SITL](#4.2).

## System Architecture

The following diagram illustrates how the Python simulation environment bridges the "Natural Language Space" (user commands) to the "Code Entity Space" (firmware and physics).

### SITL Communication Flow

```mermaid
graph TD
    subgraph "Python_Environment_Space"
        A["beta.py / cf.py (Example Scripts)"] -- "Commands" --> B["BetaAviary / CFAviary"]
        B -- "Step Physics" --> C["BaseAviary (PyBullet)"]
    end

    subgraph "Firmware_Space_SITL"
        D["betaflight_SITL.elf (External Process)"]
        E["pycffirmware (Python C-Bindings)"]
    end

    B -- "UDP Sockets (9002, 9003, 9004)" <--> D
    B -- "C-API Calls" <--> E

    C -- "obs (State Vector)" --> B
    D -- "PWM_RAW (9002)" --> B
    E -- "Motor Power" --> B
    B -- "self.beta_action" --> C
```
**Sources:** [gym_pybullet_drones/envs/BetaAviary.py:15-17](), [gym_pybullet_drones/envs/BetaAviary.py:87-95](), [gym_pybullet_drones/envs/BetaAviary.py:118-120](), [gym_pybullet_drones/assets/clone_bfs.sh:53-61]().

## Comparison of SITL Backends

| Feature | Betaflight SITL | Crazyflie SITL |
| :--- | :--- | :--- |
| **Interface** | UDP Sockets (SITL protocol) | Python Bindings (`pycffirmware`) |
| **Operating System** | Linux (requires `gnome-terminal` or ELF support) | Multiplatform |
| **Instance Management** | Multiple processes (via port offsets) [gym_pybullet_drones/envs/BetaAviary.py:110-111]() | Single process (bindings) |
| **Configuration** | `eeprom.bin` [gym_pybullet_drones/assets/clone_bfs.sh:74-76]() | Firmware structures (C-types) |
| **Primary Controller** | `CTBRControl` | High-level Commander / PID |

## Data Flow Mapping

The integration maps simulation state to firmware inputs and firmware outputs to PyBullet forces.

```mermaid
graph LR
    subgraph "PyBullet_State"
        POS["p (Position)"]
        VEL["v (Velocity)"]
        ANG["w_body (Angular Velocity)"]
    end

    subgraph "Firmware_Entities"
        SENS["fdm_packet (struct.pack)"]
        RC["rc_packet (RC Channels)"]
        CTRL["PWM_Output (Motor RPMs)"]
    end

    POS --> SENS
    VEL --> SENS
    ANG --> SENS
    SENS -- "UDP_9003" --> D["Betaflight_SITL"]
    RC -- "UDP_9004" --> D
    D -- "UDP_9002" --> CTRL
    CTRL -- "self.beta_action" --> PHYS["BaseAviary.step()"]
```
**Sources:** [gym_pybullet_drones/envs/BetaAviary.py:125-143](), [gym_pybullet_drones/envs/BetaAviary.py:154-164](), [gym_pybullet_drones/envs/BetaAviary.py:181-190]().

## Getting Started with SITL

To run the SITL examples, specific dependencies must be met:

1.  **Betaflight:** Run `clone_bfs.sh` to generate the `.elf` executables and copy the `eeprom.bin` configuration. This script patches the Betaflight source to remove real-time delays for simulation compatibility [gym_pybullet_drones/assets/clone_bfs.sh:25-35]().
2.  **Crazyflie:** Ensure the `pycffirmware` package is available in your Python environment.

For step-by-step execution instructions, refer to the child pages:
*   [Betaflight SITL](#4.1)
*   [Crazyflie Firmware SITL](#4.2)

**Sources:** [gym_pybullet_drones/envs/BetaAviary.py:87-95](), [gym_pybullet_drones/assets/clone_bfs.sh:1-77]().

---

# Page: Betaflight SITL

# Betaflight SITL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_pybullet_drones/assets/beta-presets-bak.txt](gym_pybullet_drones/assets/beta-presets-bak.txt)
- [gym_pybullet_drones/assets/beta-traj.csv](gym_pybullet_drones/assets/beta-traj.csv)
- [gym_pybullet_drones/assets/clone_bfs.sh](gym_pybullet_drones/assets/clone_bfs.sh)
- [gym_pybullet_drones/assets/eeprom.bin](gym_pybullet_drones/assets/eeprom.bin)
- [gym_pybullet_drones/envs/BetaAviary.py](gym_pybullet_drones/envs/BetaAviary.py)
- [gym_pybullet_drones/examples/beta.py](gym_pybullet_drones/examples/beta.py)

</details>



The Betaflight Software-In-The-Loop (SITL) integration allows `gym-pybullet-drones` to interface directly with the Betaflight flight control firmware. This enables high-fidelity simulation where the physics engine (PyBullet) provides sensor data to the firmware, and the firmware returns motor commands to the simulation, allowing users to test actual flight code in a controlled environment `[gym_pybullet_drones/envs/BetaAviary.py:19-20]()`.

## System Setup and Initialization

The SITL integration requires a specific build of the Betaflight firmware tailored for the simulator environment. This is handled by a dedicated shell script.

### `clone_bfs.sh` Setup Script
The script `[gym_pybullet_drones/assets/clone_bfs.sh:1-77]()` automates the process of preparing the SITL environment:
1. **Cloning**: It clones the Betaflight repository and checks out a specific stable commit (`cafe727`) `[gym_pybullet_drones/assets/clone_bfs.sh:22-30]()`.
2. **Patching**: It modifies `src/main/main.c` to comment out `delayMicroseconds_real(50)`, which allows the SITL process to run at maximum speed without artificial delays `[gym_pybullet_drones/assets/clone_bfs.sh:32]()`. It also applies patches to `vtx_table.c` and `sitl.c` to ensure compatibility with the SITL build `[gym_pybullet_drones/assets/clone_bfs.sh:33-34]()`.
3. **Port Mapping**: For multi-drone support, it iterates through the desired number of drones and assigns unique UDP ports for PWM, State, and RC communication by modifying `src/main/target/SITL/sitl.c` `[gym_pybullet_drones/assets/clone_bfs.sh:53-61]()`.
4. **EEPROM Configuration**: It copies a pre-configured `eeprom.bin` into each drone's folder to ensure the firmware starts with correct defaults (e.g., motor protocols and PID settings) `[gym_pybullet_drones/assets/clone_bfs.sh:72-77]()`.

### Port Architecture
Each drone instance `i` is assigned a block of ports based on a base offset:
| Function | Base Port | Drone `i` Port |
| :--- | :--- | :--- |
| PWM (In to Sim) | 9002 | `9002 + 10*i` |
| State (Out from Sim) | 9003 | `9003 + 10*i` |
| RC (Out from Sim) | 9004 | `9004 + 10*i` |

Sources: `[gym_pybullet_drones/assets/clone_bfs.sh:41-61]()`, `[gym_pybullet_drones/envs/BetaAviary.py:15-17]()`

## BetaAviary Environment

The `BetaAviary` class extends `BaseAviary` to manage the lifecycle of Betaflight SITL processes and the UDP socket communication `[gym_pybullet_drones/envs/BetaAviary.py:19-20]()`.

### Initialization and Process Management
Upon initialization, `BetaAviary` automatically spawns a `betaflight_SITL.elf` executable for each drone using `subprocess.Popen` `[gym_pybullet_drones/envs/BetaAviary.py:87-95]()`. It then initializes two UDP sockets per drone: one for sending state/RC data and one for receiving PWM motor commands `[gym_pybullet_drones/envs/BetaAviary.py:103-111]()`.

### Data Flow and Packet Formats
The environment synchronization occurs within the `step()` method `[gym_pybullet_drones/envs/BetaAviary.py:117-175]()`.

#### 1. FDM State Packet (Python -> Betaflight)
The simulation sends a Flight Dynamics Model (FDM) packet containing IMU and state data. Note that while the simulation uses ENU, Betaflight expects NED coordinates `[gym_pybullet_drones/envs/BetaAviary.py:124-143]()`.
* **Format**: `@dddddddddddddddddd` (18 doubles) `[gym_pybullet_drones/envs/BetaAviary.py:132]()`.
* **Key Content**: Timestamp, angular velocity (converted to body frame), orientation quaternion, and pressure `[gym_pybullet_drones/envs/BetaAviary.py:134-141]()`.

#### 2. RC Packet (Python -> Betaflight)
Simulates a radio controller input to command the firmware `[gym_pybullet_drones/envs/BetaAviary.py:154-167]()`.
* **Format**: `@dHHHHHHHHHHHHHHHH` (1 double, 16 unsigned shorts) `[gym_pybullet_drones/envs/BetaAviary.py:156-157]()`.
* **Channels**: Roll, Pitch, Throttle, Yaw (mapped to 1000-2000 range), and AUX channels for arming `[gym_pybullet_drones/envs/BetaAviary.py:159-162]()`.

#### 3. PWM Packet (Betaflight -> Python)
The environment receives the calculated motor outputs from Betaflight `[gym_pybullet_drones/envs/BetaAviary.py:171-172]()`. These are used to update the `beta_action` applied to the PyBullet physics engine `[gym_pybullet_drones/envs/BetaAviary.py:118]()`.

### Coordinate and Control Conversion
* **ENU to NED**: Angular velocities are adjusted (`w_body[0], -w_body[1], -w_body[2]`) to match the NED convention used by flight firmwares `[gym_pybullet_drones/envs/BetaAviary.py:135-136]()`.
* **ctbr2beta**: A helper method (internal to `BetaAviary`) converts normalized thrust and body rates from a high-level controller into the 1000-2000 RC channel values expected by Betaflight `[gym_pybullet_drones/envs/BetaAviary.py:152]()`.

### Betaflight SITL Architecture Diagram
This diagram illustrates the relationship between the Python environment and the external firmware processes.

```mermaid
graph TD
    subgraph "Python_gym-pybullet-drones"
        BA["BetaAviary_Class"]
        CTBR["CTBRControl"]
        PYB["PyBullet_Engine"]
    end

    subgraph "External_Processes"
        BF0["betaflight_SITL.elf_Drone_0"]
        BF1["betaflight_SITL.elf_Drone_1"]
    end

    BA -- "fdm_packet_UDP_9003" --> BF0
    BA -- "rc_packet_UDP_9004" --> BF0
    BF0 -- "pwm_packet_UDP_9002" --> BA

    BA -- "fdm_packet_UDP_9013" --> BF1
    BA -- "rc_packet_UDP_9014" --> BF1
    BF1 -- "pwm_packet_UDP_9012" --> BA

    CTBR -- "Thrust_Rates" --> BA
    BA -- "Motor_RPMs" --> PYB
    PYB -- "State_Sensors" --> BA
```
Sources: `[gym_pybullet_drones/envs/BetaAviary.py:87-111]()`, `[gym_pybullet_drones/envs/BetaAviary.py:117-175]()`

## Control and Trajectories

### CTBRControl
The `CTBRControl` (Constant Thrust Body Rate) class is used to bridge high-level position targets to the Betaflight firmware `[gym_pybullet_drones/examples/beta.py:79]()`. It computes target thrust and body rates based on the drone's state and desired trajectory.

The output `norm_thrust` and `body_rates` are passed to `BetaAviary.ctbr2beta()` to generate RC inputs `[gym_pybullet_drones/examples/beta.py:132-136]()`.

### `beta.py` Example
The script `[gym_pybullet_drones/examples/beta.py:1-177]()` demonstrates a multi-drone flight using SITL.
* **Trajectory Loading**: It reads setpoints from `[gym_pybullet_drones/assets/beta-traj.csv:1-63]()` `[gym_pybullet_drones/examples/beta.py:91-118]()`.
* **Arming Sequence**: The environment manages an arming delay (`ARM_TIME`) where the `aux1` channel is toggled to enable the firmware `[gym_pybullet_drones/examples/beta.py:120]()`, `[gym_pybullet_drones/envs/BetaAviary.py:155]()`.
* **Simulation Loop**: It steps the `BetaAviary` environment, calculates control via `CTBRControl`, and logs the results using the `Logger` class `[gym_pybullet_drones/examples/beta.py:123-146]()`.

### Data Interaction Diagram
This diagram maps the code entities involved in the control loop from the trajectory file to the firmware.

```mermaid
sequenceDiagram
    participant CSV as "beta-traj.csv"
    participant Script as "beta.py"
    participant CTRL as "CTBRControl"
    participant ENV as "BetaAviary.py"
    participant ELF as "betaflight_SITL.elf"

    Script->>CSV: Load_p_x_p_y_p_z_v_x_v_y_v_z
    loop Every_Control_Step
        Script->>CTRL: computeControlFromState
        CTRL-->>Script: norm_thrust_body_rates
        Script->>ENV: step_action
        ENV->>ENV: ctbr2beta
        ENV->>ELF: Send_rc_packet_UDP
        ENV->>ELF: Send_fdm_packet_UDP
        ELF-->>ENV: Recv_pwm_packet_UDP
        ENV->>ENV: Apply_Motor_RPMs_to_PyBullet
    end
```
Sources: `[gym_pybullet_drones/examples/beta.py:91-136]()`, `[gym_pybullet_drones/envs/BetaAviary.py:117-175]()`, `[gym_pybullet_drones/assets/beta-traj.csv:1-63]()`

---

# Page: Crazyflie Firmware SITL

# Crazyflie Firmware SITL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_pybullet_drones/assets/cf2p.urdf](gym_pybullet_drones/assets/cf2p.urdf)
- [gym_pybullet_drones/assets/cf2x.urdf](gym_pybullet_drones/assets/cf2x.urdf)
- [gym_pybullet_drones/envs/BetaAviary.py](gym_pybullet_drones/envs/BetaAviary.py)

</details>



The Crazyflie Firmware SITL (Software-In-The-Loop) integration allows the simulation to run actual C-based firmware code from the Bitcraze Crazyflie stack via Python bindings. This is implemented through the `CFAviary` environment and the `pycffirmware` package, providing a high-fidelity representation of the drone's flight control logic, including sensor filtering, state estimation structures, and advanced controllers like Mellinger.

## Overview and CFAviary

The `CFAviary` class wraps the PyBullet simulation to interface with `pycffirmware` [gym_pybullet_drones/envs/CFAviary.py:16-17](). It manages the lifecycle of the firmware, translating simulation states into firmware sensor data and firmware motor commands into PyBullet forces.

### Key Configuration Constants
*   **Frequencies**: The firmware typically runs at 1000Hz for PID control or 500Hz for Mellinger control [gym_pybullet_drones/envs/CFAviary.py:80-81]().
*   **Motor Emulation**: PWM values from the firmware are converted to RPM using the constants `PWM2RPM_SCALE` (0.2685) and `PWM2RPM_CONST` (4070.3) [gym_pybullet_drones/envs/CFAviary.py:104-105]().
*   **Low-Pass Filters**: Emulates hardware jitter reduction using `lpf2pData` for accelerometers (30Hz cutoff) and gyroscopes (80Hz cutoff) [gym_pybullet_drones/envs/CFAviary.py:24-25, 127-131]().

**Sources:** [gym_pybullet_drones/envs/CFAviary.py:16-131]()

## Firmware Lifecycle and Data Structures

The SITL integration relies on four primary C-equivalent structures from `pycffirmware` to manage the flight state:

| Structure | Purpose |
| :--- | :--- |
| `sensorData_t` | Holds "raw" sensor readings (accel, gyro, baro, mag) [gym_pybullet_drones/envs/CFAviary.py:136](). |
| `state_t` | Represents the estimated vehicle state (position, velocity, orientation) [gym_pybullet_drones/envs/CFAviary.py:137](). |
| `setpoint_t` | Contains the desired target state (position, velocity, or attitude) [gym_pybullet_drones/envs/CFAviary.py:135](). |
| `control_t` | Output of the controller, containing target thrust and moments/rates [gym_pybullet_drones/envs/CFAviary.py:134](). |

### Firmware Logic Flow
The following diagram illustrates how PyBullet states are fed into the firmware structures to produce motor commands.

**Firmware Data Flow Architecture**
```mermaid
graph TD
    subgraph "PyBullet Environment [BaseAviary]"
        PYB_STATE["PyBullet State (Pos, Vel, Quat, AngVel)"]
    end

    subgraph "CFAviary Processing"
        LPF["lpf2pProcess (Low-Pass Filters)"]
        SENS["sensorData_t"]
        STATE["state_t"]
    end

    subgraph "pycffirmware Controller"
        CMD["High-Level Commander / Setpoint"]
        CTRL["controllerMellingerUpdate / controllerPidUpdate"]
        POWER["powerDistribution"]
    end

    PYB_STATE --> LPF
    LPF --> SENS
    PYB_STATE --> STATE
    SENS & STATE & CMD --> CTRL
    CTRL --> POWER
    POWER --> PWM["PWM Output"]
    PWM --> RPM["RPM (via PWM2RPM_SCALE)"]
    RPM --> PYB_STEP["PyBullet Physics Step"]
```
**Sources:** [gym_pybullet_drones/envs/CFAviary.py:127-140](), [gym_pybullet_drones/envs/CFAviary.py:157-164]()

## High-Level Commander and Commands

The SITL environment supports the Crazyflie "High-Level Commander," which allows for complex maneuvers via simple API calls rather than manual setpoint management.

*   **`sendTakeoffCmd`**: Initiates a vertical takeoff to a specified height.
*   **`sendLandCmd`**: Commands the drone to land at a specific height and velocity.
*   **`sendStopCmd`**: Immediately stops the motors.
*   **`sendFullStateCmd`**: Overrides the high-level commander to provide explicit position, velocity, acceleration, and yaw targets [gym_pybullet_drones/examples/cf.py:97]().

In the `cf.py` example, `sendFullStateCmd` is used to follow a pre-calculated trajectory [gym_pybullet_drones/examples/cf.py:84-97]().

**Sources:** [gym_pybullet_drones/envs/CFAviary.py:154](), [gym_pybullet_drones/examples/cf.py:75-97]()

## Controllers: PID vs. Mellinger

`CFAviary` supports two primary control stacks selectable via the `CONTROLLER` attribute [gym_pybullet_drones/envs/CFAviary.py:21]():

1.  **PID Controller**: The standard nested-loop PID implementation. Initialized via `firm.controllerPidInit()` [gym_pybullet_drones/envs/CFAviary.py:158]().
2.  **Mellinger Controller**: A non-linear geometric controller capable of high-performance maneuvers. Initialized via `firm.controllerMellingerInit()` [gym_pybullet_drones/envs/CFAviary.py:161](). 
    *   *Note*: Mellinger requires a fixed frequency of 500Hz [gym_pybullet_drones/envs/CFAviary.py:162]().

**Sources:** [gym_pybullet_drones/envs/CFAviary.py:157-164]()

## Safety and Emulation Features

### Tumble Detection
The environment implements a "tumble detection" mechanism to identify if the drone has crashed or lost control. If the orientation or angular velocity exceeds safety thresholds for a sustained period, the `tumble_counter` increments, eventually triggering an error state [gym_pybullet_drones/envs/CFAviary.py:143]().

### Hardware Motor Emulation
The firmware outputs PWM signals in the range of `MIN_PWM` (20000) to `MAX_PWM` (65535) [gym_pybullet_drones/envs/CFAviary.py:106-107](). `CFAviary` translates these into RPM values that the PyBullet physics engine can apply as forces:
$$RPM = \sqrt{PWM \times \text{SCALE} + \text{CONST}}$$
This ensures the simulation respects the actual power limits and non-linearities of the physical Crazyflie motors.

**Sources:** [gym_pybullet_drones/envs/CFAviary.py:104-107](), [gym_pybullet_drones/envs/CFAviary.py:143]()

## Example Usage: cf.py

The script `examples/cf.py` demonstrates how to use the SITL environment. It defines a 3D trajectory and iterates through it, passing targets to the firmware at each step.

**SITL Execution Sequence**
```mermaid
sequenceDiagram
    participant UserScript as cf.py
    participant Env as CFAviary
    participant FW as pycffirmware

    UserScript->>Env: __init__(drone_model=DroneModel.CF2X)
    Env->>FW: controllerMellingerInit()
    loop Every Simulation Step
        UserScript->>Env: step(action)
        Env->>FW: lpf2pProcess(sensors)
        UserScript->>Env: sendFullStateCmd(pos, vel, yaw)
        Env->>FW: controllerMellingerUpdate()
        FW-->>Env: control_t (Thrust/Moments)
        Env->>Env: PWM to RPM Conversion
        Env->>Env: applyExternalForce (PyBullet)
    end
```

**Sources:** [gym_pybullet_drones/examples/cf.py:51-115](), [gym_pybullet_drones/envs/CFAviary.py:112-164]()

---

# Page: Example Scripts

# Example Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_pybullet_drones/examples/beta.py](gym_pybullet_drones/examples/beta.py)
- [gym_pybullet_drones/examples/downwash.py](gym_pybullet_drones/examples/downwash.py)
- [gym_pybullet_drones/examples/learn.py](gym_pybullet_drones/examples/learn.py)
- [gym_pybullet_drones/examples/mrac.py](gym_pybullet_drones/examples/mrac.py)
- [gym_pybullet_drones/examples/pid.py](gym_pybullet_drones/examples/pid.py)
- [gym_pybullet_drones/examples/pid_velocity.py](gym_pybullet_drones/examples/pid_velocity.py)

</details>



The `gym-pybullet-drones` repository includes a variety of example scripts in the `examples/` directory designed to demonstrate the library's capabilities across classical control, reinforcement learning (RL), and Software-In-The-Loop (SITL) simulation. These scripts serve as the primary entry points for users to understand how to interface with the `Aviary` environments and the `BaseControl` implementations.

### System Overview: Example to Environment Mapping

The following diagram illustrates how the example scripts bridge user-level commands to the core simulation and control entities.

**Example Script Architecture**
```mermaid
graph TD
    subgraph "User_Space"
        PID["pid.py / pid_velocity.py"]
        LRN["learn.py"]
        SITL["beta.py"]
        MRAC_EX["mrac.py"]
    end

    subgraph "Control_Space"
        DSLPID["DSLPIDControl"]
        SB3["stable_baselines3.PPO"]
        CTBR["CTBRControl"]
        MRAC_CTRL["MRACControl"]
    end

    subgraph "Simulation_Space_(envs/)"
        CTRLA["CtrlAviary"]
        RLA["HoverAviary / MultiHoverAviary"]
        SITLA["BetaAviary"]
        VELA["VelocityAviary"]
    end

    PID --> DSLPID
    PID --> VELA
    DSLPID --> CTRLA
    LRN --> SB3
    SB3 --> RLA
    SITL --> CTBR
    CTBR --> SITLA
    MRAC_EX --> MRAC_CTRL
    MRAC_CTRL --> CTRLA
```
Sources: [gym_pybullet_drones/examples/pid.py:30-31](), [gym_pybullet_drones/examples/learn.py:26-33](), [gym_pybullet_drones/examples/beta.py:37-39](), [gym_pybullet_drones/examples/mrac.py:9-10]()

---

### Classical Control Examples
These scripts demonstrate the use of deterministic controllers to follow predefined trajectories or velocity setpoints. They are ideal for validating physics parameters and understanding the multi-drone synchronization logic.

*   **`pid.py`**: Demonstrates multi-drone circular trajectory tracking using position and velocity references via `DSLPIDControl` [gym_pybullet_drones/examples/pid.py:1-15]().
*   **`pid_velocity.py`**: Focuses on drone stabilization based on a desired velocity vector reference using the `VelocityAviary` environment [gym_pybullet_drones/examples/pid_velocity.py:1-15]().
*   **`downwash.py`**: A specialized script demonstrating the aerodynamic downwash effect between two drones using the `Physics.PYB_DW` model [gym_pybullet_drones/examples/downwash.py:1-13]().
*   **`mrac.py`**: Demonstrates the use of a Model Reference Adaptive Controller (`MRACControl`) for stabilizing a drone at a target position [gym_pybullet_drones/examples/mrac.py:10-76]().

For detailed implementation details, trajectory setup, and waypoint management, see **[Classical Control Examples](#5.1)**.

---

### Reinforcement Learning Examples
These examples utilize the `gymnasium` interface and `stable-baselines3` to train and evaluate neural network policies. They highlight the transition from high-level `ActionType` (like `ONE_D_RPM`) to low-level motor commands.

*   **`learn.py`**: The training script. It supports single-agent tasks (`HoverAviary`) and multi-agent tasks (`MultiHoverAviary`) using PPO [gym_pybullet_drones/examples/learn.py:3-17](). It manages training via `EvalCallback` and saves models as `.zip` files [gym_pybullet_drones/examples/learn.py:85-98]().
*   **`play.py`**: A utility to load a trained model and visualize the agent's performance in the GUI.

For details on observation spaces, reward thresholds, and model saving/loading, see **[Reinforcement Learning Examples](#5.2)**.

---

### Debug and Utility Scripts
Beyond flight control, the repository provides tools for manual inspection and post-processing of simulation data.

*   **`debug.py`**: Used for manual inspection of the simulation environment, often including static obstacles like `box.urdf` to test collision and sensor behavior.
*   **`ffmpeg_png2mp4.sh`**: A shell script helper to compile PNG frames recorded during a simulation run into a high-quality MP4 video.

For more information on debugging tools and recording utilities, see **[Debug and Utility Scripts](#5.3)**.

---

### SITL Integration Examples
The library supports Software-In-The-Loop (SITL) to run actual flight firmware against the PyBullet physics engine.

*   **`beta.py`**: Connects the simulation to the **Betaflight** SITL backend. It uses `BetaAviary` to communicate with external Betaflight executables and `CTBRControl` for trajectory tracking [gym_pybullet_drones/examples/beta.py:1-27]().

For setup instructions and firmware-specific configuration, see the dedicated **SITL Integration** section.

---

### Common CLI Arguments
Most example scripts share a common set of command-line arguments to modify simulation behavior without editing the code:

| Argument | Description | Default (Typical) |
| :--- | :--- | :--- |
| `--drone` | Selects the model (e.g., `cf2x`, `cf2p`, `racer`) | `cf2x` [gym_pybullet_drones/examples/pid.py:35]() |
| `--num_drones` | Number of drones to spawn | `3` [gym_pybullet_drones/examples/pid.py:36]() |
| `--physics` | Physics implementation (`pyb`, `dyn`, `pyb_dw`, etc.) | `pyb` [gym_pybullet_drones/examples/pid.py:37]() |
| `--gui` | Whether to launch the PyBullet GUI | `True` [gym_pybullet_drones/examples/pid.py:38]() |
| `--record_video`| Save simulation frames to `results/` | `False` [gym_pybullet_drones/examples/pid.py:39]() |
| `--plot` | Generate a state plot using `Logger` at the end | `True` [gym_pybullet_drones/examples/pid.py:40]() |

**CLI to Code Flow**
```mermaid
graph LR
    subgraph "CLI_Entry"
        ARG["argparse.ArgumentParser"]
    end

    subgraph "Initialization"
        ENUM["gym_pybullet_drones.utils.enums"]
        ENV["Aviary_Subclass"]
        CTRL["BaseControl_Subclass"]
    end

    ARG -- "--physics" --> ENUM
    ARG -- "--drone" --> ENV
    ENUM --> ENV
    ENV --> CTRL
```
Sources: [gym_pybullet_drones/examples/pid.py:168-185](), [gym_pybullet_drones/examples/beta.py:168-182](), [gym_pybullet_drones/examples/pid_velocity.py:157-170]()

---

# Page: Classical Control Examples

# Classical Control Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [gym_pybullet_drones/control/DSLPIDControl.py](gym_pybullet_drones/control/DSLPIDControl.py)
- [gym_pybullet_drones/examples/downwash.py](gym_pybullet_drones/examples/downwash.py)
- [gym_pybullet_drones/examples/pid.py](gym_pybullet_drones/examples/pid.py)
- [gym_pybullet_drones/examples/pid_velocity.py](gym_pybullet_drones/examples/pid_velocity.py)
- [gym_pybullet_drones/utils/Logger.py](gym_pybullet_drones/utils/Logger.py)

</details>



This page documents the standard examples provided in the `gym-pybullet-drones` repository that utilize classical control theory. These examples demonstrate the integration of the simulation environment with PID-based controllers, velocity-reference tracking, and complex aerodynamic models like downwash.

## Overview of Classical Examples

The classical control examples serve as the primary entry point for users interested in non-RL flight control. They typically follow a structured loop:
1.  **Initialization**: Setup of `CtrlAviary` or `VelocityAviary` [gym_pybullet_drones/examples/pid.py:101-113]().
2.  **Trajectory Planning**: Generation of waypoints using trigonometric functions or static arrays [gym_pybullet_drones/examples/pid.py:72-78]().
3.  **Control Loop**: Iterative computation of motor RPMs using `DSLPIDControl` or direct velocity commands [gym_pybullet_drones/examples/pid.py:141-147]().
4.  **Logging**: Recording state and control data via the `Logger` class [gym_pybullet_drones/examples/pid.py:153-160]().

### System Data Flow

The following diagram illustrates the relationship between the simulation environment, the controller, and the logging utility.

**Control and Logging Data Flow**
```mermaid
graph TD
    subgraph "Simulation Loop (examples/pid.py)"
        ["env.step()"] --> |"obs (State Vector)"| ["ctrl.computeControlFromState()"]
        ["ctrl.computeControlFromState()"] --> |"action (RPMs)"| ["env.step()"]
        ["env.step()"] --> |"obs"| ["Logger.log()"]
        ["ctrl.computeControlFromState()"] --> |"target"| ["Logger.log()"]
    end

    subgraph "Code Entities"
        ["env.step()"]:::code --> [gym_pybullet_drones/envs/CtrlAviary.py]
        ["ctrl.computeControlFromState()"]:::code --> [gym_pybullet_drones/control/DSLPIDControl.py]
        ["Logger.log()"]:::code --> [gym_pybullet_drones/utils/Logger.py]
    end

    classDef code font-family:monospace;
```
**Sources:** [gym_pybullet_drones/examples/pid.py:132-160](), [gym_pybullet_drones/utils/Logger.py:83-102](), [gym_pybullet_drones/control/DSLPIDControl.py:87-153]()

---

## Multi-Drone Trajectory Tracking (`pid.py`)

The `pid.py` script demonstrates multi-drone synchronization using the `DSLPIDControl` class to follow circular trajectories.

### Trajectory and Waypoint Management
The script initializes a circular trajectory in the X-Y plane around the point (0, -0.3) [gym_pybullet_drones/examples/pid.py:14-15](). 
- **Waypoints**: A `TARGET_POS` array is precomputed based on the control frequency and a 10-second period [gym_pybullet_drones/examples/pid.py:72-76]().
- **Phasing**: Multiple drones are distributed along the trajectory using `wp_counters` initialized with offsets [gym_pybullet_drones/examples/pid.py:77]().
- **Update**: At each control step, the `wp_counters` are incremented and wrapped using modulo logic [gym_pybullet_drones/examples/pid.py:150-151]().

### Control Implementation
The script instantiates a list of `DSLPIDControl` objects, one for each drone [gym_pybullet_drones/examples/pid.py:126-127](). Control is computed using `computeControlFromState`, which takes the current observation and the target waypoint [gym_pybullet_drones/examples/pid.py:142-147]().

**Sources:** [gym_pybullet_drones/examples/pid.py:64-78](), [gym_pybullet_drones/examples/pid.py:141-151]()

---

## Velocity-Reference Control (`pid_velocity.py`)

`pid_velocity.py` utilizes the `VelocityAviary` environment, where the action space is defined as desired velocity vectors rather than motor RPMs.

### Environment and Action Space
- **Environment**: Uses `VelocityAviary`, which internally handles the PID tracking of velocity commands [gym_pybullet_drones/examples/pid_velocity.py:76-88]().
- **Action Format**: A 4-element vector `[vx, vy, vz, duration]` [gym_pybullet_drones/examples/pid_velocity.py:102-105]().
- **Targets**: The script defines a `TARGET_VEL` matrix where different drones are assigned specific velocity profiles (e.g., oscillating in Y or Z) [gym_pybullet_drones/examples/pid_velocity.py:100-105]().

**Sources:** [gym_pybullet_drones/examples/pid_velocity.py:76-88](), [gym_pybullet_drones/examples/pid_velocity.py:100-105]()

---

## Aerodynamic Downwash (`downwash.py`)

This example highlights the simulation's ability to model aerodynamic interactions between drones using the `Physics.PYB_DW` model.

### Downwash Configuration
The simulation is initialized with two drones positioned vertically relative to each other to trigger the downwash effect [gym_pybullet_drones/examples/downwash.py:45-49]().
- **Physics Mode**: `Physics.PYB_DW` enables the downwash sub-model, which calculates the induced velocity from a "leader" drone on a "follower" drone [gym_pybullet_drones/examples/downwash.py:49]().
- **Trajectory**: The drones move in the X-Z plane between $x = 0.5$ and $x = -0.5$, causing them to pass through each other's vertical wake [gym_pybullet_drones/examples/downwash.py:11-12]().

**Sources:** [gym_pybullet_drones/examples/downwash.py:45-56](), [gym_pybullet_drones/examples/downwash.py:61-64]()

---

## Data Logging and Visualization

All classical examples utilize the `Logger` class for performance analysis.

### Logger Implementation
The `Logger` preallocates NumPy arrays to store timestamps, states (16 variables), and control targets (12 variables) [gym_pybullet_drones/utils/Logger.py:47-80]().

| Feature | Description |
| :--- | :--- |
| **State Mapping** | Maps the 20-element observation to a 16-element log vector: `[pos(3), vel(3), rpy(3), ang_vel(3), rpm(4)]` [gym_pybullet_drones/utils/Logger.py:51-66](). |
| **Buffering** | If the simulation exceeds the preallocated duration, the logger dynamically concatenates new rows [gym_pybullet_drones/utils/Logger.py:107-110](). |
| **Persistence** | Data can be saved as `.npy` via `save()` [gym_pybullet_drones/utils/Logger.py:123-127]() or `.csv` via `save_as_csv()` [gym_pybullet_drones/utils/Logger.py:152](). |

### Entity Mapping: Logger Data Structure

**Logger State Vector Mapping**
```mermaid
classDiagram
    class Logger {
        +np.ndarray "states"
        +np.ndarray "controls"
        +log(drone, timestamp, state, control)
    }
    class Observation {
        +pos_xyz "[0:3]"
        +quat_unit "[3:7]"
        +rpy "[7:10]"
        +vel_lin "[10:13]"
        +vel_ang "[13:16]"
        +last_rpm "[16:20]"
    }
    Logger --|> Observation : "Reorders for logging"
    note for Logger "states[drone, :, step] = np.hstack([state[0:3], state[10:13], state[7:10], state[13:20]])"
```
**Sources:** [gym_pybullet_drones/utils/Logger.py:51-66](), [gym_pybullet_drones/utils/Logger.py:117]()

### Synchronization
To ensure the GUI visualization matches real-time, the `sync()` utility is used. It calculates the elapsed wall-clock time and sleeps the process to match the simulation's `CTRL_TIMESTEP` [gym_pybullet_drones/examples/pid.py:165-166]().

**Sources:** [gym_pybullet_drones/utils/utils.py:sync](), [gym_pybullet_drones/examples/pid.py:165-166]()

---

# Page: Reinforcement Learning Examples

# Reinforcement Learning Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_pybullet_drones/assets/marl.gif](gym_pybullet_drones/assets/marl.gif)
- [gym_pybullet_drones/assets/rl.gif](gym_pybullet_drones/assets/rl.gif)
- [gym_pybullet_drones/envs/HoverAviary.py](gym_pybullet_drones/envs/HoverAviary.py)
- [gym_pybullet_drones/examples/learn.py](gym_pybullet_drones/examples/learn.py)
- [gym_pybullet_drones/examples/play.py](gym_pybullet_drones/examples/play.py)

</details>



This page documents the integration of `gym-pybullet-drones` with reinforcement learning (RL) libraries, specifically focusing on the use of Proximal Policy Optimization (PPO) via `stable-baselines3`. It covers the training pipeline in `learn.py` and the policy visualization/evaluation workflow in `play.py`.

## Overview

The reinforcement learning examples demonstrate how to utilize the Gymnasium interface of the simulation environments for agent training. The examples primarily utilize `HoverAviary` (single-agent) and `MultiHoverAviary` (multi-agent) tasks.

### Key Components
*   **Algorithm**: PPO (Proximal Policy Optimization) from `stable-baselines3` [gym_pybullet_drones/examples/learn.py:26-26]().
*   **Observation Space**: Defaults to `ObservationType.KIN` (Kinematic state: position, quaternion, velocities, and angular velocities) [gym_pybullet_drones/examples/learn.py:42-42]().
*   **Action Space**: Defaults to `ActionType.ONE_D_RPM`, which maps a single scalar to all four motors for simplified hover control [gym_pybullet_drones/examples/learn.py:43-43]().

### RL Training Data Flow

The following diagram illustrates the interaction between the RL script, the stable-baselines3 wrappers, and the custom Aviary environments.

**RL Training Architecture**
```mermaid
graph TD
    subgraph "Stable-Baselines3 Space"
        PPO["PPO Algorithm"]
        VecEnv["make_vec_env()"]
        EvalCB["EvalCallback"]
        StopCB["StopTrainingOnRewardThreshold"]
    end

    subgraph "gym-pybullet-drones Space"
        HA["HoverAviary"]
        MHA["MultiHoverAviary"]
        Log["Logger"]
    end

    PPO -->|predict| VecEnv
    VecEnv -->|step| HA
    VecEnv -->|step| MHA
    HA -->|obs, reward| PPO
    MHA -->|obs, reward| PPO
    
    EvalCB -->|trigger| StopCB
    EvalCB -->|save| ModelZip["best_model.zip"]
    
    PPO -->|learn| EvalCB
```
Sources: [gym_pybullet_drones/examples/learn.py:26-35](), [gym_pybullet_drones/examples/learn.py:53-66](), [gym_pybullet_drones/examples/learn.py:83-95]()

---

## Training with learn.py

The `learn.py` script manages the lifecycle of an RL experiment, including environment vectorization, callback setup, and model persistence.

### Environment Setup
The script uses `make_vec_env` to wrap the environments. For single-agent training, it initializes `HoverAviary` [gym_pybullet_drones/envs/HoverAviary.py:6-7](), while for multi-agent scenarios, it uses `MultiHoverAviary` with a specified `num_drones` [gym_pybullet_drones/examples/learn.py:53-66]().

### Reward and Termination Logic
In `HoverAviary`, the environment defines specific logic for the RL loop:
*   **Reward**: Calculated as `max(0, 2 - np.linalg.norm(self.TARGET_POS-state[0:3])**4)`, incentivizing the drone to stay at `[0, 0, 1]` [gym_pybullet_drones/envs/HoverAviary.py:68-79]().
*   **Termination**: The episode terminates if the drone is within `0.0001` meters of the target [gym_pybullet_drones/envs/HoverAviary.py:83-96]().
*   **Truncation**: The episode truncates if the drone moves too far (x/y > 1.5m, z > 2.0m), tilts too much (r/p > 0.4 rad), or exceeds `EPISODE_LEN_SEC` (8 seconds) [gym_pybullet_drones/envs/HoverAviary.py:100-117]().

### Callbacks and Training Control
To ensure efficient training, two specific callbacks are used:
1.  **`EvalCallback`**: Periodically evaluates the policy on a separate `eval_env`, saves the best performing model, and logs progress to `evaluations.npz` [gym_pybullet_drones/examples/learn.py:85-92]().
2.  **`StopTrainingOnRewardThreshold`**: Stops the training process once the agent reaches a predefined cumulative reward threshold [gym_pybullet_drones/examples/learn.py:83-84]().

### Reward Thresholds
Target rewards are defined based on the `ActionType` and whether the environment is multi-agent:
| Action Type | Single Agent Target | Multi-Agent Target |
| :--- | :--- | :--- |
| `ONE_D_RPM` | 474.0 | 949.5 |
| Others (`RPM`, `PID`, etc.) | 467.0 | 920.0 |

Sources: [gym_pybullet_drones/examples/learn.py:79-84](), [gym_pybullet_drones/envs/HoverAviary.py:51-52]()

---

## Policy Playback with play.py

The `play.py` script is designed to load a trained `.zip` model and visualize the resulting flight behavior in the PyBullet GUI.

### Execution Logic
1.  **Model Loading**: Loads the policy using `PPO.load(model_path)` [gym_pybullet_drones/examples/play.py:26-26]().
2.  **Simulation Loop**: Runs for a duration of `EPISODE_LEN_SEC + 2` seconds [gym_pybullet_drones/examples/play.py:44-44]().
3.  **Action Squeezing**: Actions from the model are squeezed to match the expected input shape of the environment [gym_pybullet_drones/examples/play.py:49-49]().
4.  **Synchronization**: Uses `sync(i, start, env.CTRL_TIMESTEP)` to ensure the GUI visualization matches real-time wall-clock speed [gym_pybullet_drones/examples/play.py:71-71]().
5.  **Logging**: Records state and control data into a `Logger` instance, which generates a 10x2 plot of the flight trajectory upon completion [gym_pybullet_drones/examples/play.py:35-38](), [gym_pybullet_drones/examples/play.py:76-76]().

**Policy Evaluation Data Flow**
```mermaid
graph LR
    subgraph "Input Space"
        ModelZip["best_model.zip"]
    end

    subgraph "Execution Space"
        Play["play.py:play()"]
        Predict["model.predict()"]
        EnvStep["env.step()"]
    end

    subgraph "Output Space"
        GUI["PyBullet GUI"]
        NPZ["evaluations.npz"]
        LogPlot["Logger.plot()"]
    end

    ModelZip --> Play
    Play --> Predict
    Predict --> EnvStep
    EnvStep -->|obs| Predict
    EnvStep --> GUI
    EnvStep --> LogPlot
```
Sources: [gym_pybullet_drones/examples/play.py:20-76](), [gym_pybullet_drones/examples/learn.py:102-113]()

---

## Outputs and Evaluation

### evaluations.npz
Generated by the `EvalCallback` during training in `learn.py`. It contains:
*   `timesteps`: The training steps at which evaluations occurred [gym_pybullet_drones/examples/learn.py:103-103]().
*   `results`: The mean rewards obtained during evaluation episodes [gym_pybullet_drones/examples/learn.py:104-104]().

### Visualization
*   **Training Progress**: `learn.py` uses `matplotlib` to plot the reward curve from `evaluations.npz` after training finishes [gym_pybullet_drones/examples/learn.py:109-113]().
*   **Flight Performance**: `play.py` utilizes the `Logger.plot()` function to display position, velocity, and orientation over time [gym_pybullet_drones/examples/play.py:76-76]().

Sources: [gym_pybullet_drones/examples/learn.py:101-113](), [gym_pybullet_drones/examples/play.py:76-76]()

---

# Page: Debug and Utility Scripts

# Debug and Utility Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_pybullet_drones/assets/box.urdf](gym_pybullet_drones/assets/box.urdf)
- [gym_pybullet_drones/assets/ffmpeg_png2mp4.sh](gym_pybullet_drones/assets/ffmpeg_png2mp4.sh)
- [gym_pybullet_drones/assets/helix.gif](gym_pybullet_drones/assets/helix.gif)
- [gym_pybullet_drones/assets/helix.png](gym_pybullet_drones/assets/helix.png)
- [gym_pybullet_drones/examples/debug.py](gym_pybullet_drones/examples/debug.py)

</details>



This section documents specialized scripts used for manual simulation inspection, coordinate system debugging, and post-processing utility scripts for video generation.

## Manual Simulation Debugging

The `debug.py` script serves as a lightweight sandbox for inspecting PyBullet physics, coordinate transforms, and the behavior of the `box.urdf` asset without the overhead of the full `Aviary` environment hierarchy [gym_pybullet_drones/examples/debug.py:1-105]().

### Implementation Details
The script initializes a GUI-based PyBullet client with gravity disabled to facilitate the inspection of forces and torques in a weightless environment [gym_pybullet_drones/examples/debug.py:15-17](). It loads two instances of the `box.urdf` robot model [gym_pybullet_drones/examples/debug.py:19-20]().

Key functionalities include:
*   **Visual Debugging**: Uses `p.addUserDebugLine` to draw local coordinate axes (Red for X, Green for Y, Blue for Z) attached to the base link of the loaded URDFs [gym_pybullet_drones/examples/debug.py:37-43]().
*   **Force and Torque Application**: Demonstrates the application of external torques and forces in the `p.LINK_FRAME` using `p.applyExternalTorque` and `p.applyExternalForce`. Specifically, it applies a torque of `5e-5` around the Z-axis of `ROBOT_1` [gym_pybullet_drones/examples/debug.py:63-79]().
*   **Real-time Telemetry**: Displays the current linear and angular velocity of the object directly in the 3D GUI using `p.addUserDebugText` [gym_pybullet_drones/examples/debug.py:89-94]().
*   **Time Synchronization**: Implements a basic wall-clock synchronization loop using `time.sleep()` to maintain a simulation frequency of 240Hz [gym_pybullet_drones/examples/debug.py:98-100]().

### Box Obstacle Asset
The `box.urdf` is a simple primitive used for debugging collisions and physics interactions. It defines a single `baseLink` with a mass of 0.1 and a visual box geometry of size 0.05 x 0.05 x 0.1 [gym_pybullet_drones/assets/box.urdf:3-15]().

### Data Flow: Debug Inspection
The following diagram illustrates the interaction between the debug script and the PyBullet engine.

**Debug Script Entity Map**
```mermaid
graph TD
    subgraph "Python Process (debug.py)"
        MAIN["__main__"]
        LOOP["Simulation Loop (DURATION_SEC * 240)"]
        SYNC["Time Sync (elapsed vs i/240)"]
    end

    subgraph "PyBullet GUI (PYB_CLIENT)"
        CLIENT["p.connect(p.GUI)"]
        BOX1["ROBOT_1 (box.urdf)"]
        BOX2["ROBOT_2 (box.urdf)"]
        AXES["p.addUserDebugLine (X_AX_1, Y_AX_1, Z_AX_1)"]
        TEXT["p.addUserDebugText (vel, ang_vel)"]
    end

    MAIN --> CLIENT
    MAIN -- "p.loadURDF" --> BOX1
    MAIN -- "p.loadURDF" --> BOX2
    LOOP --> SYNC
    LOOP --> AXES
    LOOP --> TEXT
    LOOP -- "p.applyExternalTorque" --> BOX1
    LOOP -- "p.stepSimulation" --> CLIENT
```
Sources: [gym_pybullet_drones/examples/debug.py:13-100](), [gym_pybullet_drones/assets/box.urdf:1-16]()

---

## Video Conversion Utility

The repository includes a helper shell script, `ffmpeg_png2mp4.sh`, designed to convert sequences of PNG frames (often generated by the simulation's vision system or PyBullet's logging) into compressed MP4 videos [gym_pybullet_drones/assets/ffmpeg_png2mp4.sh:1-12]().

### Configuration and Usage
The script uses `ffmpeg` to encode images using the `libx264` codec. It is intended to be copied into the directory containing the frame sequence [gym_pybullet_drones/assets/ffmpeg_png2mp4.sh:4-7]().

| Parameter | Default Value | Description |
| :--- | :--- | :--- |
| `FRAME_RATE` | 24 | Output video frames per second [gym_pybullet_drones/assets/ffmpeg_png2mp4.sh:9]() |
| `RESOLUTION` | 640x480 | Target dimensions of the output video [gym_pybullet_drones/assets/ffmpeg_png2mp4.sh:10]() |
| `Input Pattern` | `frame_%d.png` | Expected naming convention for image files [gym_pybullet_drones/assets/ffmpeg_png2mp4.sh:12]() |
| `Codec` | `libx264` | H.264 video encoding [gym_pybullet_drones/assets/ffmpeg_png2mp4.sh:12]() |
| `Pixel Format` | `yuv420p` | Standard pixel format for compatibility [gym_pybullet_drones/assets/ffmpeg_png2mp4.sh:12]() |
| `CRF` | 25 | Constant Rate Factor (quality vs size) [gym_pybullet_drones/assets/ffmpeg_png2mp4.sh:12]() |

### Implementation Logic
The script executes a single `ffmpeg` command that maps a sequence of numbered images into a video stream. It uses the `image2` demuxer to read the files sequentially based on the `%d` decimal integer pattern [gym_pybullet_drones/assets/ffmpeg_png2mp4.sh:12]().

**Utility Script Data Flow**
```mermaid
graph LR
    subgraph "File System"
        PNG["frame_*.png (image2)"]
        SH["ffmpeg_png2mp4.sh"]
        MP4["video.mp4"]
    end

    subgraph "FFmpeg Tool"
        ENC["libx264 Encoder (-vcodec)"]
        PIX["yuv420p (-pix_fmt)"]
        MUX["MP4 Muxer"]
    end

    SH -- "Execution" --> ENC
    PNG -- "-i frame_%d.png" --> ENC
    ENC --> PIX
    PIX --> MUX
    MUX --> MP4
```
Sources: [gym_pybullet_drones/assets/ffmpeg_png2mp4.sh:1-12]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [gym_pybullet_drones/assets/racer.urdf](gym_pybullet_drones/assets/racer.urdf)
- [gym_pybullet_drones/utils/Logger.py](gym_pybullet_drones/utils/Logger.py)
- [gym_pybullet_drones/utils/__init__.py](gym_pybullet_drones/utils/__init__.py)
- [gym_pybullet_drones/utils/enums.py](gym_pybullet_drones/utils/enums.py)

</details>



The `utils/` package provides the essential infrastructure for configuration, data logging, and simulation synchronization across the `gym-pybullet-drones` ecosystem. It serves as the connective tissue between the physics environments, control systems, and external reinforcement learning wrappers.

## [Enumerations and Configuration Constants](#6.1)

The codebase relies on centralized enumerations defined in `gym_pybullet_drones/utils/enums.py` to ensure consistency across the simulation. These enums define the physical properties of the drones, the complexity of the physics engine, and the structure of observations and actions.

*   **DroneModel**: Defines supported hardware profiles, including the Bitcraze Crazyflie 2.x (in both `CF2X` and `CF2P` configurations) and a larger `RACE` drone [gym_pybullet_drones/utils/enums.py:3-8]().
*   **Physics**: Selects the simulation fidelity, ranging from standard PyBullet updates (`PYB`) to complex models including ground effect (`PYB_GND`), drag (`PYB_DRAG`), and downwash (`PYB_DW`) [gym_pybullet_drones/utils/enums.py:13-21]().
*   **ActionType**: Determines how control inputs are interpreted, such as raw motor speeds (`RPM`), `PID` setpoints, or high-level `VEL` (velocity) commands [gym_pybullet_drones/utils/enums.py:35-41]().
*   **ObservationType**: Specifies the data returned by the environment, such as kinematic states (`KIN`) or vision-based inputs (`RGB`, `DEP`) [gym_pybullet_drones/utils/enums.py:45-50]().

For a full reference of all available constants, see [Enumerations and Configuration Constants](#6.1).

**System Mapping: Enums to Configuration**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Drone Hardware Type"]
        B["Physics Fidelity"]
        C["Control Interface"]
    end

    subgraph "Code Entity Space (enums.py)"
        A --> D["DroneModel (CF2X, CF2P, RACE)"]
        B --> E["Physics (PYB, DYN, PYB_DW, etc.)"]
        C --> F["ActionType (RPM, PID, VEL, etc.)"]
    end
    
    D --- G["gym_pybullet_drones/utils/enums.py:3-8"]
    E --- H["gym_pybullet_drones/utils/enums.py:13-21"]
    F --- I["gym_pybullet_drones/utils/enums.py:35-41"]
```
Sources: [gym_pybullet_drones/utils/enums.py:1-50]()

## [Logger: Data Recording and Visualization](#6.2)

The `Logger` class is the primary tool for telemetry and performance analysis [gym_pybullet_drones/utils/Logger.py:9-15](). It is designed for high-performance data ingestion during simulation runs, using preallocated NumPy buffers to avoid memory allocation overhead during the simulation loop [gym_pybullet_drones/utils/Logger.py:47-51]().

*   **Data Collection**: The `log()` method ingests a 20-element state vector and maps it to a 16-variable internal state representation including position, orientation, velocities, and motor RPMs [gym_pybullet_drones/utils/Logger.py:83-119]().
*   **Exporting**: Data can be saved in compressed NumPy formats (`.npz`) via `save()` [gym_pybullet_drones/utils/Logger.py:123-127]() or exported to standard `.csv` for post-processing.
*   **Visualization**: A built-in `plot()` function generates a 10x2 subplot grid, providing immediate visual feedback on the drone's trajectory, attitude, and motor outputs.

For implementation details and data mapping schemas, see [Logger: Data Recording and Visualization](#6.2).

**Data Flow: Simulation to Visualization**
```mermaid
graph LR
    subgraph "Simulation Loop"
        ENV["BaseAviary"] -- "State Vector (20,)" --> LOG["Logger.log()"]
    end

    subgraph "Logger Storage"
        LOG -- "NumPy Buffer" --> MEM["self.states (16, N)"]
    end

    subgraph "Output Formats"
        MEM --> CSV["save_as_csv()"]
        MEM --> NPZ["Logger.save()"]
        MEM --> PLT["Logger.plot()"]
    end
```
Sources: [gym_pybullet_drones/utils/Logger.py:1-127]()

## [Utility Functions](#6.3)

The `utils.py` module contains helper functions that assist with simulation management and user input handling.

*   **Real-time Synchronization**: The `sync()` function calculates the necessary delay to keep the simulation running at wall-clock speed. It includes optimizations for high-frequency loops to ensure smooth visualization and SITL (Software-In-The-Loop) performance.
*   **CLI Parsing**: The `str2bool()` function provides a robust way to handle boolean flags in command-line arguments, supporting common strings like "yes", "true", "t", "y", and "1".

For function signatures and usage examples, see [Utility Functions](#6.3).

**System Logic: Wall-Clock Synchronization**
```mermaid
graph TD
    START["Start of Step i"] --> PROC["Process Simulation & Control"]
    PROC --> TIME["Check Elapsed Time"]
    TIME --> SYNC["sync(i, start_time, timestep)"]
    SYNC --> CALC{"Is Elapsed < (i * timestep)?"}
    CALC -- "Yes" --> SLEEP["Sleep for Difference"]
    CALC -- "No" --> NEXT["Continue to Step i+1"]
    SLEEP --> NEXT
```
Sources: [gym_pybullet_drones/utils/Logger.py:1-127](), [gym_pybullet_drones/utils/enums.py:1-50]()

---

# Page: Enumerations and Configuration Constants

# Enumerations and Configuration Constants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_pybullet_drones/assets/racer.urdf](gym_pybullet_drones/assets/racer.urdf)
- [gym_pybullet_drones/envs/BaseAviary.py](gym_pybullet_drones/envs/BaseAviary.py)
- [gym_pybullet_drones/utils/enums.py](gym_pybullet_drones/utils/enums.py)

</details>



This page provides a comprehensive reference for the enumeration types defined in `gym-pybullet-drones`. These enums serve as the primary configuration mechanism for selecting drone models, physics engines, control interfaces, and observation modalities across the simulation framework.

The central source for these definitions is [gym_pybullet_drones/utils/enums.py:1-50]().

## Drone Models

The `DroneModel` enumeration defines the physical configurations and URDF assets available for simulation. Each model corresponds to a specific `.urdf` file in the `assets/` directory which contains inertial properties and aerodynamic coefficients.

| Enum Member | String Value | Description |
| :--- | :--- | :--- |
| `CF2X` | `"cf2x"` | Bitcraze Crazyflie 2.0 in the "X" configuration. |
| `CF2P` | `"cf2p"` | Bitcraze Crazyflie 2.0 in the "+" configuration. |
| `RACE` | `"racer"` | A larger racer drone in the "X" configuration. |

The `BaseAviary` class uses the `DroneModel` value to construct the path to the robot's URDF file [gym_pybullet_drones/envs/BaseAviary.py:94-94](). For instance, the `RACE` model specifies significantly different physical properties compared to the Crazyflie, such as a mass of 0.830 kg [gym_pybullet_drones/assets/racer.urdf:11-11]() and an arm length of 0.109m [gym_pybullet_drones/assets/racer.urdf:5-5]().

**Sources:** [gym_pybullet_drones/utils/enums.py:3-9](), [gym_pybullet_drones/envs/BaseAviary.py:88-94](), [gym_pybullet_drones/assets/racer.urdf:1-94]()

## Physics Implementations

The `Physics` enum selects the backend simulation logic. This ranges from standard rigid-body dynamics to complex aerodynamic models including ground effect and downwash.

| Enum Member | String Value | Description |
| :--- | :--- | :--- |
| `PYB` | `"pyb"` | Base PyBullet physics update. |
| `DYN` | `"dyn"` | Explicit dynamics model (analytical). |
| `PYB_GND` | `"pyb_gnd"` | PyBullet physics update with ground effect. |
| `PYB_DRAG` | `"pyb_drag"` | PyBullet physics update with drag. |
| `PYB_DW` | `"pyb_dw"` | PyBullet physics update with downwash. |
| `PYB_GND_DRAG_DW` | `"pyb_gnd_drag_dw"` | Combined: ground effect, drag, and downwash. |

### Configuration Mapping Diagram
The following diagram illustrates how `Physics` enums map to specific aerodynamic constants defined in the URDF `<properties>` tag, which are parsed during environment initialization [gym_pybullet_drones/envs/BaseAviary.py:113-113]().

**Title: Physics Enum to URDF Property Mapping**
```mermaid
graph TD
    subgraph "Physics_Enum_enums.py"
        ["Physics.PYB_GND"]
        ["Physics.PYB_DRAG"]
        ["Physics.PYB_DW"]
    end

    subgraph "URDF_Properties_racer.urdf"
        GND_EFF["gnd_eff_coeff"]
        DRAG_COEFF["drag_coeff_xy / drag_coeff_z"]
        DW_COEFF["dw_coeff_1 / dw_coeff_2 / dw_coeff_3"]
    end

    ["Physics.PYB_GND"] -->|"Enables"| GND_EFF
    ["Physics.PYB_DRAG"] -->|"Enables"| DRAG_COEFF
    ["Physics.PYB_DW"] -->|"Enables"| DW_COEFF
```
**Sources:** [gym_pybullet_drones/utils/enums.py:13-21](), [gym_pybullet_drones/assets/racer.urdf:5-5](), [gym_pybullet_drones/envs/BaseAviary.py:108-113]()

## Action Types

The `ActionType` enum determines the input format for the environment's `step()` function. This abstracts the interface from raw motor speeds (RPM) to high-level velocity commands.

| Enum Member | String Value | Description |
| :--- | :--- | :--- |
| `RPM` | `"rpm"` | 4D vector representing the RPMs for each motor. |
| `PID` | `"pid"` | Target position and orientation; processed by an internal PID controller. |
| `VEL` | `"vel"` | Target velocity vector; converted to RPMs via PID control. |
| `ONE_D_RPM` | `"one_d_rpm"` | 1D scalar; applies the same RPM to all 4 motors. |
| `ONE_D_PID` | `"one_d_pid"` | 1D scalar; target altitude/thrust using PID control. |

**Sources:** [gym_pybullet_drones/utils/enums.py:35-41]()

## Observation and Image Types

These enums define the data returned to the agent or captured by the simulation's vision system.

### ObservationType
Defines the state representation for Reinforcement Learning tasks.

| Enum Member | String Value | Description |
| :--- | :--- | :--- |
| `KIN` | `"kin"` | Kinematic information: pose (position, quaternion), linear velocity, and angular velocity. |
| `RGB` | `"rgb"` | RGB camera capture in each drone's POV. |
| `DEP` | `"dep"` | Depth camera capture in each drone's POV. |
| `ALL` | `"all"` | Combined Kinematic + RGBD data. |

### ImageType
Used when `vision_attributes` is enabled in `BaseAviary` [gym_pybullet_drones/envs/BaseAviary.py:134-146]() or when manually capturing frames.

| Enum Member | Int Value | Description |
| :--- | :--- | :--- |
| `RGB` | `0` | Red, green, blue (and alpha). |
| `DEP` | `1` | Depth map. |
| `SEG` | `2` | Segmentation by object ID. |
| `BW` | `3` | Black and white. |

**Sources:** [gym_pybullet_drones/utils/enums.py:25-31](), [gym_pybullet_drones/utils/enums.py:45-50](), [gym_pybullet_drones/envs/BaseAviary.py:133-140]()

## System Integration Diagram

This diagram shows how different enums are utilized during the initialization and execution of the `BaseAviary` environment.

**Title: Enum Usage in BaseAviary Lifecycle**
```mermaid
graph LR
    subgraph "Initialization_BaseAviary_init"
        DM["DroneModel"] -->|"Selects URDF"| URDF["racer.urdf / cf2x.urdf"]
        PH["Physics"] -->|"Selects Aerodynamics"| PHYS_ENG["Physics Engine"]
    end

    subgraph "Execution_Loop_step"
        AT["ActionType"] -->|"Determines Input Space"| ACT["step(action)"]
        OT["ObservationType"] -->|"Determines Output Space"| OBS["_getObservation()"]
        IT["ImageType"] -->|"Determines Buffer"| REND["_getDroneImages()"]
    end

    URDF -.-> PHYS_ENG
    ACT --> PHYS_ENG
    PHYS_ENG --> OBS
    REND -.->|"Uses ImageType"| IT
```

**Sources:** [gym_pybullet_drones/utils/enums.py:1-50](), [gym_pybullet_drones/envs/BaseAviary.py:25-40](), [gym_pybullet_drones/envs/BaseAviary.py:88-94]()

---

# Page: Logger: Data Recording and Visualization

# Logger: Data Recording and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [gym_pybullet_drones/examples/learn.py](gym_pybullet_drones/examples/learn.py)
- [gym_pybullet_drones/utils/Logger.py](gym_pybullet_drones/utils/Logger.py)

</details>



The `Logger` class provides a centralized mechanism for recording, exporting, and visualizing simulation data for one or more drones. It is designed for high-performance data ingestion using preallocated NumPy buffers and includes built-in plotting routines for trajectory analysis.

## Core Design and Data Buffering

The `Logger` class optimizes performance by preallocating NumPy arrays when the simulation duration is known. This avoids the overhead of dynamic memory reallocation during the simulation loop.

### Internal Storage Structure
The logger maintains three primary data structures:
1.  **Timestamps**: A 2D array of shape `(num_drones, duration_steps)` [gym_pybullet_drones/utils/Logger.py:49]().
2.  **States**: A 3D array of shape `(num_drones, 16, duration_steps)` [gym_pybullet_drones/utils/Logger.py:51]().
3.  **Controls**: A 3D array of shape `(num_drones, 12, duration_steps)` [gym_pybullet_drones/utils/Logger.py:68]().

If `duration_sec` is not provided during initialization (defaulting to 0), the logger sets `self.PREALLOCATED_ARRAYS` to `False` [gym_pybullet_drones/utils/Logger.py:47](). In this mode, the logger dynamically expands these arrays using `np.concatenate` within the `log()` method as needed [gym_pybullet_drones/utils/Logger.py:107-110]().

### Data Flow: Ingestion to Storage
The following diagram illustrates how the `log()` method maps the raw state vector from the environment into the internal 16-variable logger format.

**Logger Data Mapping Architecture**
```mermaid
graph TD
    subgraph "Input: Logger.log() Method"
        RAW_STATE["state (20-element vector)"]
        RAW_CTRL["control (12-element vector)"]
        TS["timestamp"]
    end

    subgraph "Internal Processing"
        MAP["np.hstack Reordering"]
        INDEX["self.counters Indexing"]
    end

    subgraph "Storage: Logger Instance"
        S_STATES["self.states (16 variables)"]
        S_CTRLS["self.controls (12 variables)"]
        S_TIME["self.timestamps"]
    end

    RAW_STATE --> MAP
    MAP --> S_STATES
    RAW_CTRL --> INDEX
    INDEX --> S_CTRLS
    TS --> S_TIME
```
Sources: [gym_pybullet_drones/utils/Logger.py:83-120]()

## The log() Method and State Mapping

The `log()` method accepts a 20-element state vector (typically provided by `BaseAviary._getDroneStateVector()`) and reorders it into a 16-variable internal representation [gym_pybullet_drones/utils/Logger.py:117]().

### State Vector Transformation
The transformation uses `np.hstack` to slice and reorder the raw simulation state. Note that the logger stores velocity (indices 10-12 in raw state) before attitude (indices 7-9 in raw state) [gym_pybullet_drones/utils/Logger.py:117]().

| Logger Index | Description | Source Index (Raw State) |
| :--- | :--- | :--- |
| 0, 1, 2 | Position (X, Y, Z) | 0, 1, 2 |
| 3, 4, 5 | Velocity (X, Y, Z) | 10, 11, 12 |
| 6, 7, 8 | Attitude (Roll, Pitch, Yaw) | 7, 8, 9 |
| 9, 10, 11 | Angular Velocity (X, Y, Z) | 13, 14, 15 |
| 12, 13, 14, 15 | Motor RPMs (0, 1, 2, 3) | 16, 17, 18, 19 |

Sources: [gym_pybullet_drones/utils/Logger.py:51-66](), [gym_pybullet_drones/utils/Logger.py:117]()

## Data Export Formats

The `Logger` supports two primary export methods for post-simulation analysis:

1.  **save()**: Exports data to a compressed `.npy` file using `np.savez`. The filename is timestamped and stored in the `results/` directory [gym_pybullet_drones/utils/Logger.py:123-127]().
2.  **save_as_csv()**: Specifically designed for firmware-compatible formats. It can convert RPMs to PWM values for Crazyflie drones using a square-root relationship ($PWM = \sqrt{RPM / k}$), where $k$ is a model-specific constant [gym_pybullet_drones/utils/Logger.py:131-158]().

**Export Data Flow**
```mermaid
graph LR
    subgraph "Logger Class"
        BUFFERS["Internal NumPy Arrays"]
    end

    subgraph "Export Methods"
        SAVE["Logger.save()"]
        CSV["Logger.save_as_csv()"]
    end

    subgraph "File System"
        NPY[".npy Binary"]
        FILE_CSV[".csv Text"]
    end

    BUFFERS --> SAVE
    BUFFERS --> CSV
    SAVE --> NPY
    CSV --> FILE_CSV
```
Sources: [gym_pybullet_drones/utils/Logger.py:123-158]()

## Visualization with plot()

The `plot()` method generates a comprehensive 10x2 subplot grid using `matplotlib`. This grid visualizes the trajectory of all logged drones simultaneously [gym_pybullet_drones/utils/Logger.py:160-247]().

### Subplot Organization
The 20 subplots are organized as follows:
*   **Rows 1-3**: Position (X, Y, Z) [gym_pybullet_drones/utils/Logger.py:183-193]().
*   **Rows 4-6**: Velocity (X, Y, Z) [gym_pybullet_drones/utils/Logger.py:195-205]().
*   **Rows 7-9**: Orientation (Roll, Pitch, Yaw) [gym_pybullet_drones/utils/Logger.py:207-217]().
*   **Row 10**: Angular Velocity (L, M, N) [gym_pybullet_drones/utils/Logger.py:219-224]().

Each plot overlays the **actual state** (solid line) with the **control target** (dashed line) for each drone, allowing for immediate visual verification of controller tracking performance [gym_pybullet_drones/utils/Logger.py:186-187]().

## Integration in RL Workflows
In reinforcement learning scripts like `learn.py`, the `Logger` is initialized using the environment's control frequency (`test_env.CTRL_FREQ`) to ensure the time axis in plots matches the simulation step size [gym_pybullet_drones/examples/learn.py:143-147](). During evaluation, the `logger.log()` method is called within the simulation loop to capture the agent's behavior for post-training analysis [gym_pybullet_drones/examples/learn.py:167-172]().

Sources: [gym_pybullet_drones/utils/Logger.py:160-247](), [gym_pybullet_drones/examples/learn.py:143-172]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_pybullet_drones/utils/__init__.py](gym_pybullet_drones/utils/__init__.py)
- [gym_pybullet_drones/utils/utils.py](gym_pybullet_drones/utils/utils.py)

</details>



The `utils.py` module provides essential helper functions used across the repository to manage simulation timing and facilitate command-line interface (CLI) interactions. Its primary roles are to synchronize the simulation's execution speed with real-world time and to provide robust parsing for boolean configuration arguments.

**Sources:**
- [gym_pybullet_drones/utils/utils.py:1-2]()

## Real-Time Synchronization: sync()

The `sync()` function is a critical utility for visualization and hardware-in-the-loop scenarios. It ensures that the simulation does not run faster than the intended wall-clock time by throttling the execution loop.

### Implementation Logic
The function calculates the expected elapsed time based on the current iteration count and the desired timestep. If the actual elapsed wall-clock time is less than the theoretical simulation time, it invokes `time.sleep()` to pause the process until the physical clock catches up [gym_pybullet_drones/utils/utils.py:27-29]().

### High-Frequency Optimization
To minimize the computational overhead of frequent system calls (like `time.time()`) during high-frequency simulations (e.g., 240Hz physics loops), `sync()` employs a conditional check:
1. **Low Frequency:** If the `timestep` is greater than 0.04s (25Hz or less), synchronization occurs every iteration [gym_pybullet_drones/utils/utils.py:26-26]().
2. **High Frequency:** If the `timestep` is small, synchronization is throttled to occur approximately every 1/24th of a second (roughly 24Hz) using the modulo operation `i%(int(1/(24*timestep))) == 0` [gym_pybullet_drones/utils/utils.py:26-26](). This prevents the overhead of the `sync()` function itself from becoming a bottleneck while still maintaining smooth visual playback.

### Logic Flow: Wall-Clock Synchronization

The following diagram illustrates how `sync()` determines whether to pause execution.

Title: sync() Execution Flow
```mermaid
graph TD
    "START[Start sync(i, start_time, timestep)]" --> "CHECK_FREQ{timestep > 0.04 OR\ni % (int(1/(24*timestep))) == 0?}"
    "CHECK_FREQ" -- "No" --> "END[Return]"
    "CHECK_FREQ" -- "Yes" --> "CALC_ELAPSED[elapsed = time.time() - start_time]"
    "CALC_ELAPSED" --> "CHECK_DRIFT{elapsed < i * timestep?}"
    "CHECK_DRIFT" -- "No (Simulation Behind)" --> "END"
    "CHECK_DRIFT" -- "Yes (Simulation Ahead)" --> "SLEEP[time.sleep(timestep*i - elapsed)]"
    "SLEEP" --> "END"
```
**Sources:**
- [gym_pybullet_drones/utils/utils.py:10-30]()

## CLI Argument Parsing: str2bool()

The `str2bool()` function is a robust utility designed for use with `argparse`. It converts various string representations of truth values into Python `bool` objects, which standard `argparse` types do not handle intuitively (e.g., `argparse` often treats any non-empty string as `True`).

### Supported Mappings
The function performs a case-insensitive check against common boolean strings:

| Boolean Result | Supported String Inputs |
| :--- | :--- |
| `True` | "yes", "true", "t", "y", "1" |
| `False` | "no", "false", "f", "n", "0" |

If the input is already a boolean, it is returned as-is [gym_pybullet_drones/utils/utils.py:47-48](). If the input does not match any known truth/falsehood string, it raises an `argparse.ArgumentTypeError` [gym_pybullet_drones/utils/utils.py:53-54]().

### Integration in CLI Space

The following diagram shows how `str2bool` bridges user input from the terminal to the internal configuration of simulation objects.

Title: CLI String to Boolean Conversion
```mermaid
graph LR
    subgraph "Natural Language / CLI Space"
        "INPUT_STR[--gui 'false']"
        "INPUT_STR2[--gui 'T']"
    end

    subgraph "gym_pybullet_drones/utils/utils.py"
        "STR2BOOL_FUNC[str2bool(val)]"
    end

    subgraph "Code Entity Space"
        "BOOL_VAL[Boolean: False]"
        "BOOL_VAL2[Boolean: True]"
        "ERR[argparse.ArgumentTypeError]"
    end

    "INPUT_STR" -- "val" --> "STR2BOOL_FUNC"
    "INPUT_STR2" -- "val" --> "STR2BOOL_FUNC"
    "STR2BOOL_FUNC" -- "val.lower() in ('no', 'false', ...)" --> "BOOL_VAL"
    "STR2BOOL_FUNC" -- "val.lower() in ('yes', 'true', ...)" --> "BOOL_VAL2"
    "STR2BOOL_FUNC" -- "invalid string" --> "ERR"
```

**Sources:**
- [gym_pybullet_drones/utils/utils.py:33-54]()

---

# Page: Testing and CI

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [pyproject.toml](pyproject.toml)
- [tests/test_build.py](tests/test_build.py)
- [tests/test_examples.py](tests/test_examples.py)

</details>



This page documents the quality assurance infrastructure for `gym-pybullet-drones`, including the automated test suite, continuous integration (CI) workflows via GitHub Actions, and dependency management.

## Overview of Testing Strategy

The repository employs a functional testing strategy that validates both the package structure and the operational integrity of the simulation environments. The test suite is designed to ensure that changes to the core physics engine or control logic do not break the primary example workflows.

### Test Components

| Component | File | Purpose |
| :--- | :--- | :--- |
| **Build Validation** | `tests/test_build.py` | Verifies that all sub-packages are discoverable and importable. |
| **Integration Tests** | `tests/test_examples.py` | Runs headless versions of major example scripts to verify end-to-end execution. |
| **CI Workflow** | `.github/workflows/test.yml` | Automates test execution on every push to the main branch. |
| **Dependency Bot** | `.github/dependabot.yml` | Monitors and updates Python package dependencies. |

**Sources:**
- [.github/workflows/test.yml:1-32]()
- [tests/test_build.py:1-6]()
- [tests/test_examples.py:1-15]()

---

## Unit and Build Tests

The build tests perform basic sanity checks to ensure the Python environment is correctly configured and all modules within the `gym_pybullet_drones` namespace are accessible.

### Module Import Validation
The `test_imports()` function in `tests/test_build.py` attempts to import the core sub-packages. This prevents regressions where refactoring or file movement might break the package structure.

**Build Dependency Diagram**
```mermaid
graph TD
    subgraph "tests/test_build.py"
        A["test_imports()"] --> B["import gym_pybullet_drones"]
        B --> C["import gym_pybullet_drones.control"]
        B --> D["import gym_pybullet_drones.envs"]
        B --> E["import gym_pybullet_drones.examples"]
        B --> F["import gym_pybullet_drones.utils"]
    end
```

**Sources:**
- [tests/test_build.py:1-6]()

---

## Integration Tests (Example Validation)

The integration tests located in `tests/test_examples.py` wrap the `run()` functions of the main example scripts. These tests execute the simulation logic but suppress GUI rendering and plotting to allow for fast, headless execution in CI environments.

### Key Test Functions
*   **`test_pid()`**: Invokes `gym_pybullet_drones.examples.pid.run()` with `gui=False` and `plot=False` [tests/test_examples.py:1-3]().
*   **`test_pid_velocity()`**: Invokes `gym_pybullet_drones.examples.pid_velocity.run()` to validate velocity-based control [tests/test_examples.py:5-7]().
*   **`test_downwash()`**: Invokes `gym_pybullet_drones.examples.downwash.run()` to verify aerodynamic interaction models [tests/test_examples.py:9-11]().
*   **`test_learn()`**: Invokes `gym_pybullet_drones.examples.learn.run()` to ensure the Reinforcement Learning pipeline (using Stable Baselines3) initializes and steps correctly [tests/test_examples.py:13-15]().

### Data Flow in Integration Tests

**Example Execution Flow**
```mermaid
graph LR
    subgraph "tests/test_examples.py"
        T1["test_pid()"]
        T2["test_learn()"]
    end

    subgraph "gym_pybullet_drones/examples/"
        E1["pid.py: run()"]
        E2["learn.py: run()"]
    end

    subgraph "Simulation Outputs"
        O1["tmp/ (CSV/NPZ logs)"]
    end

    T1 -->|calls with gui=False| E1
    T2 -->|calls with local=False| E2
    E1 --> O1
    E2 --> O1
```

**Sources:**
- [tests/test_examples.py:1-15]()

---

## Continuous Integration (CI)

The project uses GitHub Actions to automate testing. The workflow is defined in `.github/workflows/test.yml`.

### Workflow Triggers
The CI pipeline is triggered by:
1.  **Push**: Any push to the `main` branch [.github/workflows/test.yml:4-5]().
2.  **Schedule**: A weekly "cron" job every Saturday at 03:00 UTC [.github/workflows/test.yml:6-7]().
3.  **Manual**: Manual execution via the `workflow_dispatch` event [.github/workflows/test.yml:8]().

### Job Execution Steps
The `run_tests` job executes on an `ubuntu-latest` runner using Python 3.12 [.github/workflows/test.yml:14-21]().

1.  **Environment Setup**: Installs `pytest` and upgrades `pip` [.github/workflows/test.yml:24-25]().
2.  **Package Installation**: Installs the current repository in editable mode (`pip install -e .`) to resolve internal dependencies [.github/workflows/test.yml:28]().
3.  **Test Execution**: Runs `python -m pytest tests/` and subsequently cleans up the `tmp/` directory created by simulation logs [.github/workflows/test.yml:31-32]().

**Sources:**
- [.github/workflows/test.yml:1-32]()
- [pyproject.toml:14-14]()

---

## Dependency Management

The repository utilizes **Dependabot** to maintain up-to-date dependencies. The configuration in `.github/dependabot.yml` targets the `pip` ecosystem and checks for updates to package manifests (like `pyproject.toml`) on a weekly interval [.github/dependabot.yml:4-9]().

The project dependencies are managed via `pyproject.toml`, which specifies core requirements including `pybullet`, `gymnasium`, `stable-baselines3`, and `torch` [pyproject.toml:13-26]().

**Sources:**
- [.github/dependabot.yml:1-9]()
- [pyproject.toml:1-30]()

---

## Running Tests Locally

To run the test suite locally, ensure you have installed the development dependencies and then execute `pytest` from the root of the repository:

```bash
# Install the package and pytest
pip install -e .
pip install pytest

# Execute all tests
python -m pytest tests/

# Clean up temporary test artifacts
rm -rf tmp/
```

**Sources:**
- [.github/workflows/test.yml:23-32]()
- [tests/test_examples.py:3]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gym_pybullet_drones/assets/clone_bfs.sh](gym_pybullet_drones/assets/clone_bfs.sh)
- [gym_pybullet_drones/assets/racer.urdf](gym_pybullet_drones/assets/racer.urdf)
- [gym_pybullet_drones/control/DSLPIDControl.py](gym_pybullet_drones/control/DSLPIDControl.py)
- [gym_pybullet_drones/envs/BaseAviary.py](gym_pybullet_drones/envs/BaseAviary.py)
- [gym_pybullet_drones/envs/HoverAviary.py](gym_pybullet_drones/envs/HoverAviary.py)
- [gym_pybullet_drones/utils/enums.py](gym_pybullet_drones/utils/enums.py)

</details>



This page provides a comprehensive reference for terms, class names, and technical concepts used throughout the `gym-pybullet-drones` repository.

## Core Simulation Entities

### Aviary
The top-level simulation environment class. It encapsulates the PyBullet physics client, drone models, and world objects. It inherits from `gymnasium.Env` [gym_pybullet_drones/envs/BaseAviary.py:18-19]().

*   **BaseAviary**: The fundamental class handling PyBullet initialization, URDF parsing, and the simulation step loop [gym_pybullet_drones/envs/BaseAviary.py:18-40](). It manages parameters like `M` (mass), `L` (arm length), and inertia `J` [gym_pybullet_drones/envs/BaseAviary.py:97-100]().
*   **BaseRLAviary**: A specialized subclass for Reinforcement Learning that introduces action buffers and configurable observation/action spaces [gym_pybullet_drones/envs/BaseRLAviary.py:11-29]().
*   **HoverAviary**: A concrete implementation of `BaseRLAviary` for a single-agent hover task at a target position [gym_pybullet_drones/envs/HoverAviary.py:6-7]().

### Drone Models
The physical configuration of the quadcopters, defined in the `DroneModel` enum [gym_pybullet_drones/utils/enums.py:3-9]().
*   **CF2X**: Bitcraze Crazyflie 2.0 in "X" configuration [gym_pybullet_drones/utils/enums.py:6]().
*   **CF2P**: Bitcraze Crazyflie 2.0 in "+" configuration [gym_pybullet_drones/utils/enums.py:7]().
*   **RACE**: A larger "Racer" drone model [gym_pybullet_drones/utils/enums.py:8](). Its properties are defined in `racer.urdf` [gym_pybullet_drones/assets/racer.urdf:3-5]().

### Physics Modes
Implementations of different aerodynamic and physics behaviors defined in the `Physics` enum [gym_pybullet_drones/utils/enums.py:13-21]().
*   **PYB**: Standard PyBullet rigid body physics [gym_pybullet_drones/utils/enums.py:16]().
*   **DYN**: Explicit dynamics integration (non-PyBullet) [gym_pybullet_drones/utils/enums.py:17]().
*   **PYB_GND**: PyBullet with Ground Effect modeling [gym_pybullet_drones/utils/enums.py:18]().
*   **PYB_DRAG**: PyBullet with drag modeling [gym_pybullet_drones/utils/enums.py:19]().
*   **PYB_DW**: PyBullet with Downwash modeling for multi-drone interactions [gym_pybullet_drones/utils/enums.py:20]().

### Relationship Diagram: Aviary Hierarchy
The following diagram maps the natural language concept of "The Simulation Environment" to specific code entities and their inheritance.

Title: Aviary Class Hierarchy and Components
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Simulation World"]
        B["Physics Rules"]
        C["RL Task"]
    end

    subgraph "Code Entity Space"
        direction LR
        BaseAviary["BaseAviary (envs/BaseAviary.py)"]
        BaseRLAviary["BaseRLAviary (envs/BaseRLAviary.py)"]
        HoverAviary["HoverAviary (envs/HoverAviary.py)"]
        PhysicsEnum["Physics Enum (utils/enums.py)"]
        
        BaseAviary -->|Inherits| BaseRLAviary
        BaseRLAviary -->|Inherits| HoverAviary
        BaseAviary -->|Uses| PhysicsEnum
    end

    A --- BaseAviary
    B --- PhysicsEnum
    C --- HoverAviary
```
Sources: [gym_pybullet_drones/envs/BaseAviary.py:18-19](), [gym_pybullet_drones/envs/BaseRLAviary.py:11-12](), [gym_pybullet_drones/envs/HoverAviary.py:6-7](), [gym_pybullet_drones/utils/enums.py:13-21]().

---

## Control Subsystem Terms

### ActionType
Defines how the environment interprets the input `action` in `step()`. Defined in `ActionType` enum [gym_pybullet_drones/utils/enums.py:35-41]().
*   **RPM**: Direct motor speed control (4 values per drone) [gym_pybullet_drones/utils/enums.py:37]().
*   **PID**: Target position (X, Y, Z) converted to RPMs via internal `DSLPIDControl` [gym_pybullet_drones/utils/enums.py:38]().
*   **VEL**: Target velocity (Vx, Vy, Vz) [gym_pybullet_drones/utils/enums.py:39]().
*   **ONE_D_RPM**: Single RPM value applied to all 4 motors [gym_pybullet_drones/utils/enums.py:40]().

### Controllers
*   **DSLPIDControl**: A nested-loop PID controller implementing position and attitude control, based on work from UTIAS' DSL [gym_pybullet_drones/control/DSLPIDControl.py:9-20]().
*   **BaseControl**: The abstract base class for all controllers, requiring an implementation of `computeControl()` and `reset()` [gym_pybullet_drones/control/BaseControl.py:7-15]().

### Mixer Matrix
A matrix used to map desired thrust and torques (roll, pitch, yaw) to the 4 individual motor RPMs/PWMs. Implementation varies by drone model configuration (X vs +) [gym_pybullet_drones/control/DSLPIDControl.py:52-65]().

### Control Loop Data Flow
The following diagram illustrates how a target state is processed through the control stack into motor commands.

Title: Control Signal Flow
```mermaid
graph LR
    subgraph "Input"
        Target["Target (Pos/Vel)"]
    end

    subgraph "Controller Logic (DSLPIDControl.py)"
        PosCtrl["_dslPIDPositionControl()"]
        AttCtrl["_dslPIDAttitudeControl()"]
        Mixer["MIXER_MATRIX Application"]
    end

    subgraph "Actuation"
        RPM["Motor RPMs"]
    end

    Target --> PosCtrl
    PosCtrl -->|Desired RPY| AttCtrl
    AttCtrl -->|Thrust + Torques| Mixer
    Mixer --> RPM
```
Sources: [gym_pybullet_drones/control/DSLPIDControl.py:137-151](), [gym_pybullet_drones/control/DSLPIDControl.py:52-65]().

---

## SITL (Software-In-The-Loop) Concepts

### Betaflight SITL
Running the actual Betaflight firmware as a Linux executable that communicates with the simulation via UDP sockets.
*   **clone_bfs.sh**: A bash script to clone, patch, and build multiple Betaflight SITL instances with unique UDP ports [gym_pybullet_drones/assets/clone_bfs.sh:3-12]().
*   **UDP Ports**: SITL uses four primary ports: `PORT_PWM_RAW` (90x1), `PORT_PWM` (90x2), `PORT_STATE` (90x3), and `PORT_RC` (90x4) [gym_pybullet_drones/assets/clone_bfs.sh:53-61]().

---

## Technical Definitions Table

| Term | Definition | Source File |
| :--- | :--- | :--- |
| **KF** | Thrust coefficient: converts $RPM^2$ to Newtons. | [gym_pybullet_drones/envs/BaseAviary.py:102]() |
| **KM** | Torque coefficient: converts $RPM^2$ to $N \cdot m$. | [gym_pybullet_drones/envs/BaseAviary.py:103]() |
| **PWM2RPM** | Scale and constant to convert 16-bit PWM (0-65535) to RPM. | [gym_pybullet_drones/control/DSLPIDControl.py:48-49]() |
| **GND_EFF_COEFF** | Coefficient for the ground effect model. | [gym_pybullet_drones/envs/BaseAviary.py:108]() |
| **DW_COEFF** | Coefficients (1, 2, 3) for the downwash model. | [gym_pybullet_drones/envs/BaseAviary.py:111-113]() |
| **pyb_freq** | Frequency (Hz) of the PyBullet physics engine updates. | [gym_pybullet_drones/envs/BaseAviary.py:32]() |
| **ctrl_freq** | Frequency (Hz) of the environment `step()` and control logic. | [gym_pybullet_drones/envs/BaseAviary.py:33]() |
| **ObservationType** | Enum defining if the agent sees Kinematics (KIN) or Vision (RGB/DEP). | [gym_pybullet_drones/utils/enums.py:45-50]() |

Sources: [gym_pybullet_drones/envs/BaseAviary.py:32-113](), [gym_pybullet_drones/control/DSLPIDControl.py:48-49](), [gym_pybullet_drones/utils/enums.py:45-50]().