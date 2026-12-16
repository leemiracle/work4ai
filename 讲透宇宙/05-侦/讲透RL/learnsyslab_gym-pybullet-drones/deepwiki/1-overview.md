<!-- source: DeepWiki mcp.deepwiki.com · repo learnsyslab/gym-pybullet-drones · page 1 Overview · fetched 2026-12-07 -->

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

