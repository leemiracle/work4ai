<!-- source: DeepWiki mcp.deepwiki.com · repo Skylark0924/Rofunc · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [doc/source/lfd/RofuncRL/AMP.md](doc/source/lfd/RofuncRL/AMP.md)
- [doc/source/lfd/RofuncRL/ASE.md](doc/source/lfd/RofuncRL/ASE.md)
- [doc/source/lfd/RofuncRL/PPO.md](doc/source/lfd/RofuncRL/PPO.md)
- [examples/learning_rl/IsaacGym_RofuncRL/example_DexterousHands_RofuncRL.py](examples/learning_rl/IsaacGym_RofuncRL/example_DexterousHands_RofuncRL.py)
- [examples/learning_rl/README.rst](examples/learning_rl/README.rst)
- [examples/robolab/example_ergo_manip.py](examples/robolab/example_ergo_manip.py)
- [requirements.txt](requirements.txt)
- [rofunc/__init__.py](rofunc/__init__.py)
- [rofunc/config/learning/model_zoo.json](rofunc/config/learning/model_zoo.json)
- [rofunc/config/learning/rl/task/CURIQbSoftHandSynergyGrasp.yaml](rofunc/config/learning/rl/task/CURIQbSoftHandSynergyGrasp.yaml)
- [rofunc/config/utils.py](rofunc/config/utils.py)
- [rofunc/utils/oslab/path.py](rofunc/utils/oslab/path.py)
- [rofunc/utils/robolab/kinematics/kinpy_utils.py](rofunc/utils/robolab/kinematics/kinpy_utils.py)
- [rofunc/utils/robolab/kinematics/pytorch_kinematics_utils.py](rofunc/utils/robolab/kinematics/pytorch_kinematics_utils.py)
- [scripts/utils/gif_cropping.sh](scripts/utils/gif_cropping.sh)
- [scripts/utils/gif_watermark.sh](scripts/utils/gif_watermark.sh)
- [scripts/utils/mp4_to_gif.sh](scripts/utils/mp4_to_gif.sh)
- [scripts/utils/zed_record.sh](scripts/utils/zed_record.sh)
- [scripts/utils/zed_setup.sh](scripts/utils/zed_setup.sh)
- [setup.py](setup.py)

</details>



Rofunc is a comprehensive Python toolkit designed for robot learning with a focus on Learning from Demonstration (LfD), Reinforcement Learning (RL), and robot manipulation. This page provides an introduction to the Rofunc repository's core purpose, architecture, and major components.

## Purpose and Scope

Rofunc provides a full-process pipeline from demonstration data collection to robot deployment, including tools for:
- Data collection from various sensing modalities (motion capture, video, EMG)
- Data pre-processing and synchronization
- Learning algorithms for imitation and reinforcement learning
- Planning and control methods
- Simulation environments for training and evaluation
- Utilities for robotics development

The framework aims to simplify and standardize robot learning workflows, enabling researchers and engineers to rapidly develop and deploy robot policies.

## Core Architecture

Diagram: Rofunc Core Architecture
```mermaid
graph TD
    subgraph "Rofunc"
        DataCollection["Data Collection"]
        Learning["Learning Algorithms"]
        Planning["Planning & Control"]
        Simulation["Simulation"]
        Utils["Utilities"]
    end

    DataCollection -->|"provides data"| Learning
    Learning -->|"generates policies"| Planning
    Planning -->|"controls"| Simulation
    Utils -->|"supports"| DataCollection
    Utils -->|"supports"| Learning
    Utils -->|"supports"| Planning
    Utils -->|"supports"| Simulation
```

Sources: 
- [README.md:31-35]()
- [rofunc/__init__.py:19-25]()

## Key Components

### Data Collection

Rofunc provides tools for collecting various types of data required for robot learning:

| Component | Description | Purpose |
|-----------|-------------|---------|
| `xsens` | Motion capture interface | Record human motion for demonstration |
| `optitrack` | Motion capture interface | Record precision motion data |
| `zed` | ZED camera interface | Record video and 3D data |
| `emg` | EMG sensor interface | Record muscle activation data |
| `mmodal` | Multi-modal tools | Synchronize different data sources |

Each data collection component includes methods for recording, exporting, and visualizing the data.

Sources:
- [rofunc/__init__.py:19]()
- [README.md:100-115]()

### Learning Algorithms

Rofunc implements several learning approaches organized into three main subsystems:

Diagram: Learning Subsystems
```mermaid
graph LR
    subgraph "rofunc.learning"
        RofuncML["RofuncML"]
        RofuncIL["RofuncIL"]
        RofuncRL["RofuncRL"]
    end
    
    RofuncML -->|"contains"| ML["TPGMM\nGMR\nTPGMR"]
    RofuncIL -->|"contains"| IL["BC\nBCO\n(In Development)"]
    RofuncRL -->|"contains"| RL["Online RL\nOffline RL\nMixline RL"]
    
    RL -->|"Online"| OnlineAlgs["PPO\nSAC\nTD3\nA2C"]
    RL -->|"Offline"| OfflineAlgs["DTrans\nCQL\nTD3BC"]
    RL -->|"Mixline"| MixlineAlgs["AMP\nASE\nHOTU"]
```

Sources:
- [rofunc/__init__.py:21]()
- [rofunc/__init__.py:28]()
- [README.md:120-130]()

#### RofuncRL

The RofuncRL subsystem is a modular reinforcement learning framework that has been extensively tested with various simulators like OpenAI Gym, Isaac Gym, and OmniIsaacGym.

Diagram: RofuncRL Architecture
```mermaid
graph TB
    subgraph "RofuncRL"
        Tasks["Tasks"]
        Trainers["Trainers"]
        Agents["Agents"]
        Models["Neural Networks"]
        Memory["Experience Memory"]
    end

    Tasks -->|"provides environment"| Trainers
    Trainers -->|"trains"| Agents
    Agents -->|"uses"| Models
    Agents -->|"stores experience in"| Memory
    Agents -->|"acts in"| Tasks

    subgraph "Task Examples"
        Humanoid["Humanoid Tasks"]
        CURICabinet["CURI Cabinet"]
        Grasping["Dexterous Grasping"]
        Franka["Franka Tasks"]
    end

    Tasks --- Task Examples
```

RofuncRL supports several advanced algorithms:
- **PPO**: Proximal Policy Optimization for stable policy gradient training
- **AMP**: Adversarial Motion Priors for stylized physics-based character control
- **ASE**: Adversarial Skill Embeddings for reusable skill learning

Sources:
- [README.md:133-147]()
- [examples/learning_rl/IsaacGym_RofuncRL/example_DexterousHands_RofuncRL.py:11-15]()
- [doc/source/lfd/RofuncRL/PPO.md:1-10]()
- [doc/source/lfd/RofuncRL/AMP.md:1-17]()
- [doc/source/lfd/RofuncRL/ASE.md:1-9]()

### Planning and Control

Rofunc provides methods for trajectory planning and control:

| Component | Description |
|-----------|-------------|
| `lqt` | Linear Quadratic Tracking for trajectory following |
| `lqr` | Linear Quadratic Regulator for system stabilization |
| `iLQR` | Iterative LQR for nonlinear systems |

Sources:
- [rofunc/__init__.py:22]()
- [README.md:106-107]()

### Simulation

Rofunc integrates with physics simulators for training and evaluation:

Diagram: Simulation Framework
```mermaid
graph TD
    subgraph "rofunc.simulator"
        BaseSim["base_sim"]
        RobotSim["robot_sim"]
        
        subgraph "Robot Implementations"
            CURISim["curi_sim"]
            HumanoidSim["humanoid_sim"]
            WalkerSim["walker_sim"]
            FrankaSim["franka_sim"]
            MultiRobotSim["multirobot_sim"]
        end
        
        BaseSim -->|"extends to"| RobotSim
        RobotSim -->|"implements"| Robot Implementations
    end
    
    IsaacGym["Isaac Gym API"] -->|"used by"| BaseSim
    OmniIsaacGym["Omni Isaac Gym API"] -->|"used by"| BaseSim
```

The simulator supports various robot models including:
- CURI robot manipulator
- Humanoid robots for full-body control
- Franka Panda manipulator
- Dexterous hands (Shadow Hand, qbSoftHand)

Sources:
- [rofunc/__init__.py:20]()
- [examples/learning_rl/IsaacGym_RofuncRL/example_DexterousHands_RofuncRL.py:109-117]()
- [examples/learning_rl/README.rst:12-241]()

### Utilities

Supporting utilities across all components:

| Module | Purpose | Key Features |
|--------|---------|--------------|
| `visualab` | Visualization tools | Distribution, ellipsoid, trajectory visualization |
| `robolab` | Robotics utilities | Coordinate transforms, forward/inverse kinematics |
| `datalab` | Data processing | Primitive extraction, data generation |
| `logger` | Logging | Formatted logging with different message types |
| `oslab` | OS utilities | Path handling, directory processing |
| `maniplab` | Manipulation tools | Ergonomics analysis, manipulation metrics |

Sources:
- [rofunc/__init__.py:23-25]()
- [rofunc/utils/robolab/kinematics/pytorch_kinematics_utils.py:17-51]()
- [rofunc/utils/oslab/path.py:16-90]()
- [examples/robolab/example_ergo_manip.py:8-81]()

## Full Pipeline Workflow

Rofunc facilitates a complete workflow from data collection to robot deployment:

Diagram: Rofunc Pipeline
```mermaid
graph LR
    subgraph "Data Collection"
        MoCap["Motion Capture\n(xsens, optitrack)"]
        Video["Video\n(zed)"]
        Sensors["Sensors\n(emg)"]
    end

    subgraph "Data Processing"
        Sync["mmodal.sync"]
        Processing["datalab"]
    end

    subgraph "Learning"
        RofuncML["RofuncML\n(TPGMM, GMR)"]
        RofuncRL["RofuncRL\n(PPO, AMP, ASE)"]
    end

    subgraph "Deployment"
        Planning["Planning\n(lqt, lqr)"]
        Control["Control"]
        Sim["Simulation"]
        Robot["Real Robot"]
    end

    Data Collection -->|"raw data"| Data Processing
    Data Processing -->|"processed data"| Learning
    Learning -->|"trained policies"| Deployment
    Deployment -->|"new data"| Data Collection
```

Sources:
- [README.md:31-37]()
- [README.md:36-37]()

## Supported Tasks and Model Zoo

Rofunc includes a wide range of pre-built tasks with pre-trained models in the Model Zoo:

| Category | Tasks |
|----------|-------|
| Robot Manipulation | Cabinet opening, object grasping, cube stacking |
| Humanoid Control | Walking, running, flipping, dancing, combat |
| Dexterous Hands | Object manipulation, door interaction, transfer |

Pre-trained models can be loaded from the Model Zoo:

```python
from rofunc.learning.pre_trained_models.download import model_zoo
model_path = model_zoo(name="HumanoidAMP_dance.pth")
```

Sources:
- [README.md:18-23]()
- [examples/learning_rl/README.rst:145-241]()
- [rofunc/config/learning/model_zoo.json:1-242]()
- [examples/learning_rl/IsaacGym_RofuncRL/example_DexterousHands_RofuncRL.py:95-99]()

## Getting Started

For installation instructions and setup, see the [Installation](#1.1) page.

For documentation of specific subsystems:
- [Learning Framework](#2) for detailed information on learning algorithms
- [Simulation](#3) for information on simulation environments
- [Data Collection](#4) for details on gathering demonstration data

Sources:
- [README.md:81-84]()
- [setup.py:1-60]()

---

