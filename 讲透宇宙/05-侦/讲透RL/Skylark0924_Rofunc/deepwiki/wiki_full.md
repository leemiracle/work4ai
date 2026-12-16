# Page: Overview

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [doc/source/conf.py](doc/source/conf.py)
- [doc/source/index.md](doc/source/index.md)
- [doc/source/installation.rst](doc/source/installation.rst)
- [examples/robolab/example_ergo_manip.py](examples/robolab/example_ergo_manip.py)
- [requirements.txt](requirements.txt)
- [rofunc/__init__.py](rofunc/__init__.py)
- [rofunc/config/utils.py](rofunc/config/utils.py)
- [rofunc/utils/oslab/path.py](rofunc/utils/oslab/path.py)
- [rofunc/utils/robolab/kinematics/kinpy_utils.py](rofunc/utils/robolab/kinematics/kinpy_utils.py)
- [rofunc/utils/robolab/kinematics/pytorch_kinematics_utils.py](rofunc/utils/robolab/kinematics/pytorch_kinematics_utils.py)
- [scripts/install_mac.sh](scripts/install_mac.sh)
- [scripts/install_w_isaacgym.sh](scripts/install_w_isaacgym.sh)
- [scripts/install_w_isaacgym_w_baselines.sh](scripts/install_w_isaacgym_w_baselines.sh)
- [scripts/install_w_isaaclab.sh](scripts/install_w_isaaclab.sh)
- [scripts/update_package.sh](scripts/update_package.sh)
- [setup.py](setup.py)

</details>



This page provides detailed installation instructions for Rofunc, a comprehensive robot learning framework. Rofunc supports multiple installation methods and environments, including installations with or without simulation frameworks like IsaacGym, IsaacLab, and OmniIsaacGym.

## System Requirements

Before installing Rofunc, ensure your system meets the following requirements:

- **Python Version**: Python 3.7-3.10 (Python 3.8 strongly recommended)
- **Operating Systems**: Linux (recommended), macOS (limited functionality)
- **GPU**: NVIDIA GPU recommended for simulation environments
- **Special Requirements**:
  - For IsaacLab: Python 3.10 required
  - For OmniIsaacGym: Isaac Sim 2022.2.1 required (not compatible with 2023.1.0)

## Installation Methods Overview

Rofunc offers two primary installation approaches:

```mermaid
flowchart TD
    Start["Installation Methods"]
    
    Nightly["Nightly Version (GitHub)\nLatest features, examples & datasets"]
    Stable["Stable Version (PyPI)\nSource code only"]
    
    IsaacGym["With IsaacGym"]
    IsaacLab["With IsaacLab"]
    OmniIsaacGym["With OmniIsaacGym"]
    Baselines["With RL Baselines\n(SKRL, RLlib, SB3)"]
    
    Start --> Nightly
    Start --> Stable
    
    Nightly --> IsaacGym
    Nightly --> IsaacLab
    Nightly --> OmniIsaacGym
    
    IsaacGym --> Baselines
    
    Stable --> StableIsaacGym["With IsaacGym"]
    Stable --> StableOmniIsaacGym["With OmniIsaacGym"]
    
    StableIsaacGym --> StableBaselines["With RL Baselines"]
```

Sources: [doc/source/installation.rst:10-111](), [setup.py:9-12]()

## Dependency Structure

Rofunc's functionality depends on various components and external libraries:

```mermaid
flowchart TD
    Rofunc["Rofunc Package"]
    
    subgraph "CoreDependencies"
        Config["Config System\nomegaconf & hydra-core"]
        Vision["Computer Vision\nopencv-python"]
        DataProc["Data Processing\npandas, numpy, tqdm"]
        Viz["Visualization\nwandb, tensorboard"]
        Kinematics["Robot Kinematics\npytorch_kinematics"]
        Geo["Geometry\ntrimesh, lxml"]
        RL["RL Environments\ngym, gymnasium"]
    end
    
    subgraph "OptionalDependencies"
        RLFrameworks["RL Frameworks\nskrl, rllib, stable-baselines3"]
        SimFrameworks["Simulation Frameworks\nIsaacGym, IsaacLab, OmniIsaacGym"]
        PBDL["Probabilistic Learning\npbdlib"]
        ZED["ZED SDK\n(for ZED cameras)"]
    end
    
    subgraph "Components"
        Learning["Learning\nRofuncRL, RofuncIL, RofuncML"]
        Simulator["Simulator"]
        DevicesComp["Devices\nzed, xsens, optitrack, mmodal, emg"]
        PlanningControl["Planning & Control\nlqt, lqr"]
        Utils["Utilities\nvisualab, robolab, datalab"]
    end
    
    CoreDependencies --> Rofunc
    OptionalDependencies -.-> Rofunc
    
    Rofunc --> Components
    
    RLFrameworks -.-> Learning
    SimFrameworks -.-> Simulator
    ZED -.-> DevicesComp
    PBDL -.-> Learning
```

Sources: [setup.py:25-48](), [rofunc/__init__.py:19-28]()

## Nightly Version Installation (Recommended)

The nightly version (from GitHub) is recommended as it includes examples and datasets.

### With IsaacGym

```bash
# 1. Clone the repository
git clone https://github.com/Skylark0924/Rofunc.git
cd Rofunc

# 2. Create a conda environment with Python 3.8
conda create -n rofunc python=3.8
conda activate rofunc

# 3. Install Rofunc with IsaacGym
sh ./scripts/install.sh
```

Sources: [doc/source/installation.rst:16-32](), [scripts/install_w_isaacgym.sh:1-36]()

### With IsaacGym and Baseline RL Frameworks

```bash
# Follow steps 1-2 above, then:
sh ./scripts/install_w_baselines.sh
```

This installs additional RL frameworks like SKRL, RLlib, and Stable Baselines3.

Sources: [doc/source/installation.rst:30-31](), [scripts/install_w_isaacgym_w_baselines.sh:1-32]()

### For MacOS Users

```bash
# Follow steps 1-2 above, then:
sh ./scripts/mac_install.sh
```

Note that Isaac Gym-based simulators are not supported on MacOS.

Sources: [doc/source/installation.rst:32-33](), [scripts/install_mac.sh:1-28]()

### With IsaacLab

IsaacLab requires Python 3.10 and Isaac Sim 4.1.0:

```bash
# 1. Install Isaac Sim 4.1.0 from NVIDIA documentation
# 2. Clone the repository
git clone https://github.com/Skylark0924/Rofunc.git
cd Rofunc

# 3. Create a conda environment with Python 3.10
conda create -n rofunc python=3.10
conda activate rofunc

# 4. Follow IsaacLab setup instructions
# The installation path should be $HOME/.local/share/ov/pkg/isaac-sim-4.1.0
```

Sources: [doc/source/installation.rst:34-47](), [scripts/install_w_isaaclab.sh:1-17]()

### With OmniIsaacGym

OmniIsaacGym requires Isaac Sim 2022.2.1:

```bash
# 1. Install Isaac Sim 2022.2.1 from NVIDIA documentation

# 2. Add Isaac Sim python alias to your .bashrc
gedit ~/.bashrc
# Add: alias pysim2="/home/[user_name]/.local/share/ov/pkg/isaac_sim-2022.2.1/python.sh"
source ~/.bashrc

# 3. Clone the repository
git clone https://github.com/Skylark0924/Rofunc.git
cd Rofunc

# 4. Install Rofunc
pysim2 -m pip install .
```

Sources: [doc/source/installation.rst:50-70]()

## Stable Version Installation (PyPI)

### Basic Installation

```bash
# Install the core package
pip install rofunc

# Install required wheels
pip install https://github.com/Skylark0924/Rofunc/releases/download/v0.0.2.3/pbdlib-0.1-py3-none-any.whl
pip install https://github.com/Skylark0924/Rofunc/releases/download/v0.0.0.9/isaacgym-1.0rc4-py3-none-any.whl
```

Sources: [doc/source/installation.rst:75-86](), [requirements.txt:1-3]()

### With Baseline RL Frameworks

```bash
# Install with baseline RL frameworks
pip install rofunc[baselines]

# Install required wheels
pip install https://github.com/Skylark0924/Rofunc/releases/download/v0.0.2.3/pbdlib-0.1-py3-none-any.whl
pip install https://github.com/Skylark0924/Rofunc/releases/download/v0.0.0.9/isaacgym-1.0rc4-py3-none-any.whl
```

Sources: [doc/source/installation.rst:81-86](), [setup.py:9-12]()

### With OmniIsaacGym (Stable Version)

```bash
# 1. Install Isaac Sim 2022.2.1 and set up alias (see above)

# 2. Install Rofunc
pysim2 -m pip install rofunc

# 3. Optional: Install with baselines
pysim2 -m pip install rofunc[baselines]

# 4. Install pbdlib
pysim2 -m pip install https://github.com/Skylark0924/Rofunc/releases/download/v0.0.2.3/pbdlib-0.1-py3-none-any.whl
```

Sources: [doc/source/installation.rst:88-109]()

## Optional Dependencies

### ZED Camera Support

If you want to use ZED camera functionality, you need to install the ZED SDK manually:

```bash
# Download and install ZED SDK from StereoLabs website
# https://www.stereolabs.com/developers/release/#downloads
```

Sources: [doc/source/installation.rst:113-115]()

## Package Dependencies

Rofunc depends on numerous Python packages. The core dependencies include:

```
shutup
setuptools==57.4.0
omegaconf==2.3.0
opencv-python==4.7.0.72
tqdm==4.67.1
pandas==2.0.3
hydra-core==1.3.2
trimesh==4.5.3
lxml==5.3.0
pytorch_kinematics==0.7.2
nestle==0.2.0
gdown==5.2.0
transformations==2022.9.26
gym>=0.26.2
numpy<=1.23.0
wandb==0.18.7
gymnasium==1.0.0
tensorboard==2.14.0
transformers==4.46.3
```

The optional baseline dependencies include:

```
skrl==0.10.2
ray[rllib]==2.2.0
stable-baselines3==1.8.0
rl-games==1.6.0
mujoco_py==2.1.2.14
gym[all]==0.26.2
gymnasium[all]==0.28.1
mujoco-py<2.2,>=2.1
```

Sources: [setup.py:26-48]()

## Verifying Installation

After installation, you can verify that Rofunc is properly installed by running:

```python
import rofunc as rf
print(rf.__path__)
```

This should display the path to your Rofunc installation directory. If it raises an ImportError, the installation was not successful.

The path functions in Rofunc can also help you verify proper installation:

```python
import rofunc as rf
print(rf.utils.oslab.path.get_rofunc_path())
```

Sources: [rofunc/utils/oslab/path.py:24-36]()

---

# Page: Learning Framework

# Learning Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/source/lfd/RofuncRL/AMP.md](doc/source/lfd/RofuncRL/AMP.md)
- [doc/source/lfd/RofuncRL/ASE.md](doc/source/lfd/RofuncRL/ASE.md)
- [doc/source/lfd/RofuncRL/PPO.md](doc/source/lfd/RofuncRL/PPO.md)
- [examples/learning_rl/IsaacGym_RofuncRL/example_DexterousHands_RofuncRL.py](examples/learning_rl/IsaacGym_RofuncRL/example_DexterousHands_RofuncRL.py)
- [examples/learning_rl/README.rst](examples/learning_rl/README.rst)
- [rofunc/config/learning/model_zoo.json](rofunc/config/learning/model_zoo.json)
- [rofunc/config/learning/rl/task/CURIQbSoftHandSynergyGrasp.yaml](rofunc/config/learning/rl/task/CURIQbSoftHandSynergyGrasp.yaml)
- [rofunc/learning/RofuncRL/agents/base_agent.py](rofunc/learning/RofuncRL/agents/base_agent.py)
- [rofunc/learning/RofuncRL/agents/mixline/amp_agent.py](rofunc/learning/RofuncRL/agents/mixline/amp_agent.py)
- [rofunc/learning/RofuncRL/agents/mixline/ase_agent.py](rofunc/learning/RofuncRL/agents/mixline/ase_agent.py)
- [rofunc/learning/RofuncRL/agents/mixline/ase_hrl_agent.py](rofunc/learning/RofuncRL/agents/mixline/ase_hrl_agent.py)
- [rofunc/learning/RofuncRL/agents/mixline/odtrans_agent.py](rofunc/learning/RofuncRL/agents/mixline/odtrans_agent.py)
- [rofunc/learning/RofuncRL/agents/online/a2c_agent.py](rofunc/learning/RofuncRL/agents/online/a2c_agent.py)
- [rofunc/learning/RofuncRL/agents/online/ppo_agent.py](rofunc/learning/RofuncRL/agents/online/ppo_agent.py)
- [rofunc/learning/RofuncRL/agents/online/sac_agent.py](rofunc/learning/RofuncRL/agents/online/sac_agent.py)
- [rofunc/learning/RofuncRL/agents/online/td3_agent.py](rofunc/learning/RofuncRL/agents/online/td3_agent.py)
- [rofunc/learning/RofuncRL/trainers/ase_trainer.py](rofunc/learning/RofuncRL/trainers/ase_trainer.py)
- [rofunc/learning/RofuncRL/trainers/base_trainer.py](rofunc/learning/RofuncRL/trainers/base_trainer.py)
- [scripts/utils/gif_cropping.sh](scripts/utils/gif_cropping.sh)
- [scripts/utils/gif_watermark.sh](scripts/utils/gif_watermark.sh)
- [scripts/utils/mp4_to_gif.sh](scripts/utils/mp4_to_gif.sh)
- [scripts/utils/zed_record.sh](scripts/utils/zed_record.sh)
- [scripts/utils/zed_setup.sh](scripts/utils/zed_setup.sh)

</details>



The Rofunc Learning Framework provides a comprehensive suite of algorithms and tools for robot learning tasks, with a focus on Reinforcement Learning (RL), Imitation Learning (IL), and Learning from Demonstration (LfD). This page gives an overview of the framework architecture and the primary learning methods supported. For in-depth coverage of specific algorithms, refer to the detailed subsections on [Reinforcement Learning (RofuncRL)](#2.1) and [Machine Learning Methods](#2.2).

## Framework Architecture

The Rofunc Learning Framework follows a modular design with clear separation of concerns, enabling users to easily implement and experiment with different learning algorithms.

```mermaid
flowchart TB
    subgraph "Learning Framework"
        direction TB
        Agents["Agent Layer"]
        Trainers["Trainer Layer"]
        Models["Model Layer"]
        Memory["Memory Layer"]
        Processors["Processors Layer"]
    end

    subgraph "External Components"
        Tasks["Task/Environment Layer"]
        DataCollection["Data Collection"]
        Simulation["Simulation"]
    end

    Tasks --> |"observations,\nrewards"| Trainers
    Trainers --> |"actions"| Tasks
    Trainers --> |"coordinates\ntraining"| Agents
    Agents --> |"implements\nalgorithms"| Trainers
    Agents --> |"uses"| Models
    Agents --> |"stores\ntransitions"| Memory
    Agents --> |"uses"| Processors
    DataCollection --> |"demonstrations,\nmotions"| Trainers
    Trainers --> Simulation
```

Sources: [rofunc/learning/RofuncRL/trainers/base_trainer.py](), [rofunc/learning/RofuncRL/agents/base_agent.py](), [README.md]()

### Core Components

The Learning Framework is structured into several layers:

| Component | Role | Key Classes |
|-----------|------|-------------|
| Agents | Implement specific learning algorithms | `BaseAgent`, `PPOAgent`, `SACAgent`, `A2CAgent`, `TD3Agent`, `AMPAgent`, `ASEAgent` |
| Trainers | Manage training loops and environments | `BaseTrainer`, `ASETrainer` |
| Models | Neural network architectures | Actor models, Critic models |
| Memory | Store and process transitions | `Memory`, `RandomMemory` |
| Processors | Handle data normalization, noise, etc. | `RunningStandardScaler`, `Normalization` |

Sources: [rofunc/learning/RofuncRL/agents/base_agent.py](), [rofunc/learning/RofuncRL/trainers/base_trainer.py]()

## RofuncRL Overview

RofuncRL is a modular and easy-to-use Reinforcement Learning sub-package designed for robot learning tasks. It supports a variety of environments including `OpenAIGym`, `IsaacGym`, `OmniIsaacGym`, and differentiable simulators like `PlasticineLab` and `DiffCloth`.

```mermaid
classDiagram
    class BaseAgent {
        +memory
        +device
        +act()
        +store_transition()
        +update_net()
        +save_ckpt()
        +load_ckpt()
    }
    
    class OnlineAgents {
        +PPOAgent
        +SACAgent 
        +TD3Agent
        +A2CAgent
    }
    
    class MixlineAgents {
        +AMPAgent
        +ASEAgent
        +ASEHRLAgent
    }
    
    class OfflineAgents {
        +DTrans
    }
    
    BaseAgent <|-- OnlineAgents
    BaseAgent <|-- MixlineAgents
    BaseAgent <|-- OfflineAgents
    
    class BaseTrainer {
        +env
        +agent
        +train()
        +eval()
        +inference()
    }
```

Sources: [rofunc/learning/RofuncRL/agents/base_agent.py](), [rofunc/learning/RofuncRL/agents/online/ppo_agent.py](), [rofunc/learning/RofuncRL/agents/mixline/amp_agent.py](), [rofunc/learning/RofuncRL/agents/mixline/ase_agent.py]()

### Agent Categories

RofuncRL supports three categories of reinforcement learning agents:

1. **Online RL Agents**: Standard agents that learn from online interactions with the environment
   - PPO (Proximal Policy Optimization)
   - SAC (Soft Actor-Critic)
   - TD3 (Twin Delayed Deep Deterministic Policy Gradient)
   - A2C (Advantage Actor-Critic)

2. **Mixline RL Agents**: Agents that combine online learning with demonstrations
   - AMP (Adversarial Motion Priors) - Combines task rewards with style rewards from a discriminator
   - ASE (Adversarial Skill Embeddings) - Learns generalizable skill embeddings from demonstrations
   - HOTU (Human-to-Humanoid) - Transfers skills from humans to humanoid robots

3. **Offline RL Agents**: 
   - DTrans (Decision Transformer) - Transformer-based approach for offline RL

Sources: [rofunc/learning/RofuncRL/agents/online/ppo_agent.py](), [rofunc/learning/RofuncRL/agents/online/sac_agent.py](), [rofunc/learning/RofuncRL/agents/online/td3_agent.py](), [rofunc/learning/RofuncRL/agents/online/a2c_agent.py](), [rofunc/learning/RofuncRL/agents/mixline/amp_agent.py](), [rofunc/learning/RofuncRL/agents/mixline/ase_agent.py](), [rofunc/learning/RofuncRL/agents/mixline/ase_hrl_agent.py]()

## Training Architecture

The interaction between trainers, agents, and environments forms the core of the learning workflow:

```mermaid
sequenceDiagram
    participant Trainer as "BaseTrainer"
    participant Agent as "Agent"
    participant Environment as "Environment"
    
    Trainer->>Environment: reset()
    Environment-->>Trainer: states, infos
    
    loop Training Loop
        Trainer->>Trainer: pre_interaction()
        Trainer->>Agent: get_action(states)
        Agent-->>Trainer: actions
        
        Trainer->>Environment: step(actions)
        Environment-->>Trainer: next_states, rewards, terminated, truncated, infos
        
        Trainer->>Agent: store_transition(states, actions, next_states, rewards, terminated, truncated, infos)
        
        Trainer->>Trainer: post_interaction()
        Note over Trainer: Update networks, log metrics, save checkpoints
        
        Trainer->>Agent: update_net()
        
        alt Episodes Terminated
            Trainer->>Environment: reset()
            Environment-->>Trainer: states, infos
        else Episodes Continuing
            Note over Trainer: states = next_states
        end
    end
```

Sources: [rofunc/learning/RofuncRL/trainers/base_trainer.py:154-202]()

### Trainer-Agent Relationship

The Trainer manages the overall training process, including:
- Environment interaction
- Logging and checkpointing
- Tensorboard integration
- Optional evaluation during training

The Agent implements the learning algorithm:
- Neural network models
- Action selection and exploration
- Experience storage
- Network updates

Sources: [rofunc/learning/RofuncRL/trainers/base_trainer.py](), [rofunc/learning/RofuncRL/agents/base_agent.py]()

## Supported Tasks and Environments

RofuncRL supports an extensive range of robot learning tasks:

| Environment | Task Categories | Examples |
|-------------|-----------------|----------|
| IsaacGym | Locomotion | Ant, Humanoid |
| IsaacGym | Manipulation | FrankaCabinet, CURICabinet |
| IsaacGym | Dexterous Hands | BiShadowHand tasks, CURIQbSoftHandSynergyGrasp |
| IsaacGym | Motion Skills | HumanoidAMP (backflip, dance, etc.), HumanoidASE |
| OmniIsaacGym | Various | AllegroHand, Ant, Anymal, FrankaCabinet, etc. |
| OpenAI Gym | Classic Control | Pendulum, CartPole, Acrobot |
| D4RL | Benchmarks | Hopper, Walker2d, HalfCheetah, Reacher2d |

Sources: [examples/learning_rl/README.rst](), [rofunc/config/learning/model_zoo.json]()

## Machine Learning Methods

Beyond reinforcement learning, Rofunc supports several trajectory learning methods:

- **TPGMM**: Task-Parameterized Gaussian Mixture Models
- **GMR**: Gaussian Mixture Regression
- **TPGMR**: Task-Parameterized Gaussian Mixture Regression

These methods are particularly useful for learning from demonstration and trajectory generation. For details, refer to the [Machine Learning Methods](#2.2) page.

## Model Zoo

Rofunc provides a model zoo with pre-trained models for various tasks. These can be used for inference, fine-tuning, or as references for new tasks.

```mermaid
flowchart LR
    User["User"] --> |"Request model\nfor task"| ModelZoo["model_zoo(name)"]
    ModelZoo --> |"Download if not available"| LocalCache["Local Cache"]
    LocalCache --> |"Load checkpoint"| Agent["Agent.load_ckpt()"]
    Agent --> |"Run inference"| Environment["Environment"]
```

Sources: [rofunc/config/learning/model_zoo.json](), [examples/learning_rl/IsaacGym_RofuncRL/example_DexterousHands_RofuncRL.py:96-99]()

## Example Usage

Here's a typical workflow for using RofuncRL:

1. **Configure task and agent parameters**:
```python
args_overrides = ["task={}".format(task_name),
                 "train={}{}RofuncRL".format(task_name, agent_name.upper()),
                 "device_id={}".format(sim_device),
                 "rl_device=cuda:{}".format(rl_device)]
cfg = get_config('./learning/rl', 'config', args=args_overrides)
```

2. **Instantiate environment**:
```python
env = Tasks().task_map[task_name](cfg=cfg_dict,
                                  rl_device=cfg.rl_device,
                                  sim_device=f'cuda:{cfg.device_id}',
                                  graphics_device_id=cfg.device_id,
                                  headless=cfg.headless)
```

3. **Create trainer and agent**:
```python
trainer = Trainers().trainer_map[agent_name](cfg=cfg,
                                            env=env,
                                            device=cfg.rl_device,
                                            env_name=task_name)
```

4. **Train or run inference**:
```python
# Training
trainer.train()  

# Inference with pre-trained model
trainer.agent.load_ckpt(model_path)
trainer.inference()
```

Sources: [examples/learning_rl/IsaacGym_RofuncRL/example_DexterousHands_RofuncRL.py:19-59](), [examples/learning_rl/IsaacGym_RofuncRL/example_DexterousHands_RofuncRL.py:62-102]()

## Conclusion

The Rofunc Learning Framework provides a comprehensive and modular architecture for robot learning tasks. The RofuncRL sub-package offers a wide range of reinforcement learning algorithms, from standard online methods to advanced approaches combining demonstrations and online learning. The framework integrates seamlessly with simulation environments and provides tools for effective training, evaluation, and deployment of learned policies.

For detailed information on specific algorithms and implementations, refer to the following pages:
- [Reinforcement Learning (RofuncRL)](#2.1)
- [RL Trainers and Agents](#2.1.1)
- [RL Tasks](#2.1.2)
- [Advanced RL Algorithms](#2.1.3)
- [Machine Learning Methods](#2.2)

---

# Page: Reinforcement Learning (RofuncRL)

# Reinforcement Learning (RofuncRL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/lfd/RofuncRL/A2C.md](doc/source/lfd/RofuncRL/A2C.md)
- [doc/source/lfd/RofuncRL/DTrans.md](doc/source/lfd/RofuncRL/DTrans.md)
- [doc/source/lfd/RofuncRL/HOTU.md](doc/source/lfd/RofuncRL/HOTU.md)
- [doc/source/lfd/RofuncRL/SAC.md](doc/source/lfd/RofuncRL/SAC.md)
- [doc/source/lfd/RofuncRL/TD3.md](doc/source/lfd/RofuncRL/TD3.md)
- [doc/source/lfd/RofuncRL/index.rst](doc/source/lfd/RofuncRL/index.rst)
- [doc/source/lfd/index.rst](doc/source/lfd/index.rst)
- [rofunc/learning/RofuncRL/agents/base_agent.py](rofunc/learning/RofuncRL/agents/base_agent.py)
- [rofunc/learning/RofuncRL/agents/mixline/amp_agent.py](rofunc/learning/RofuncRL/agents/mixline/amp_agent.py)
- [rofunc/learning/RofuncRL/agents/mixline/ase_agent.py](rofunc/learning/RofuncRL/agents/mixline/ase_agent.py)
- [rofunc/learning/RofuncRL/agents/mixline/ase_hrl_agent.py](rofunc/learning/RofuncRL/agents/mixline/ase_hrl_agent.py)
- [rofunc/learning/RofuncRL/agents/mixline/odtrans_agent.py](rofunc/learning/RofuncRL/agents/mixline/odtrans_agent.py)
- [rofunc/learning/RofuncRL/agents/online/a2c_agent.py](rofunc/learning/RofuncRL/agents/online/a2c_agent.py)
- [rofunc/learning/RofuncRL/agents/online/ppo_agent.py](rofunc/learning/RofuncRL/agents/online/ppo_agent.py)
- [rofunc/learning/RofuncRL/agents/online/sac_agent.py](rofunc/learning/RofuncRL/agents/online/sac_agent.py)
- [rofunc/learning/RofuncRL/agents/online/td3_agent.py](rofunc/learning/RofuncRL/agents/online/td3_agent.py)
- [rofunc/learning/RofuncRL/trainers/ase_trainer.py](rofunc/learning/RofuncRL/trainers/ase_trainer.py)
- [rofunc/learning/RofuncRL/trainers/base_trainer.py](rofunc/learning/RofuncRL/trainers/base_trainer.py)

</details>



## Purpose and Scope

The RofuncRL module provides a comprehensive framework for reinforcement learning (RL) in robotic applications within the Rofunc ecosystem. It implements a variety of RL algorithms including standard online methods (PPO, SAC, TD3, A2C), as well as advanced mixline methods that combine online and offline learning (AMP, ASE, HOTU) specialized for robot motion and control tasks.

This document covers the architecture, components, and functionality of the RofuncRL system, focusing on how to understand and use the various agent and trainer classes. For machine learning methods like TPGMM and GMR, see [Machine Learning Methods](#2.2).

## System Architecture

RofuncRL follows a modular design with separate components for agents, trainers, models, and utilities. The system is built around a core Agent-Trainer pattern where trainers handle environment interaction and workflow, while agents manage learning algorithms and model updates.

```mermaid
flowchart TD
    subgraph "RofuncRL Framework"
        direction TB
        Trainers["Trainers"] --> |"uses"| Agents["Agents"]
        Agents --> |"defines"| Models["Models"]
        Agents --> |"uses"| Memory["Memory"]
        Agents --> |"uses"| Processors["Processors"]
        Models --> |"built with"| BaseModels["Base Models"]
        Trainers --> |"interacts with"| Environment["Environment"]
        Environment --> |"provides"| States["States"]
        Agents --> |"produces"| Actions["Actions"]
        Environment --> |"returns"| Rewards["Rewards"]
        Trainers --> |"logs to"| TensorBoard["TensorBoard"]
    end
```

Sources: [rofunc/learning/RofuncRL/trainers/base_trainer.py:39-306](), [rofunc/learning/RofuncRL/agents/base_agent.py:33-229]()

## Agent Hierarchy

RofuncRL implements a variety of agent types, all inheriting from BaseAgent, specialized for different algorithms and use cases.

```mermaid
classDiagram
    direction TB
    BaseAgent <|-- OnlineAgents
    BaseAgent <|-- MixlineAgents
    OnlineAgents <|-- PPOAgent
    OnlineAgents <|-- SACAgent
    OnlineAgents <|-- TD3Agent
    OnlineAgents <|-- A2CAgent
    MixlineAgents <|-- AMPAgent
    MixlineAgents <|-- ASEAgent
    ASEAgent <|-- ASEHRLAgent
    
    class BaseAgent {
        +__init__(cfg, observation_space, action_space, memory, device)
        +act(states)
        +store_transition(...)
        +update_net()
        +track_data(tag, value)
        +save_ckpt(path)
        +load_ckpt(path)
    }
    
    class OnlineAgents {
        Online RL algorithms
    }
    
    class MixlineAgents {
        Combining online+offline
    }
    
    class PPOAgent {
        Proximal Policy Optimization
    }
    
    class SACAgent {
        Soft Actor-Critic
    }
    
    class TD3Agent {
        Twin Delayed DDPG
    }
    
    class A2CAgent {
        Advantage Actor-Critic
    }
    
    class AMPAgent {
        Adversarial Motion Priors
    }
    
    class ASEAgent {
        Adversarial Skill Embeddings
    }
    
    class ASEHRLAgent {
        Hierarchical ASE
    }
```

Sources: [rofunc/learning/RofuncRL/agents/base_agent.py:33-229](), [rofunc/learning/RofuncRL/agents/online/ppo_agent.py:34-344](), [rofunc/learning/RofuncRL/agents/online/sac_agent.py:35-288](), [rofunc/learning/RofuncRL/agents/online/td3_agent.py:36-270](), [rofunc/learning/RofuncRL/agents/online/a2c_agent.py:35-307](), [rofunc/learning/RofuncRL/agents/mixline/amp_agent.py:36-445](), [rofunc/learning/RofuncRL/agents/mixline/ase_agent.py:31-437](), [rofunc/learning/RofuncRL/agents/mixline/ase_hrl_agent.py:39-441]()

## Training System

The BaseTrainer class manages the training loop and environment interaction. It handles setup, logging, checkpointing, and evaluation. Specialized trainers like ASETrainer extend this base functionality for specific algorithms.

### Training Loop

```mermaid
flowchart LR
    subgraph "Training Loop"
        direction LR
        ResetEnv["Reset Environment"] --> PreInteract["Pre-interaction"]
        PreInteract --> GetAction["Get Action"]
        GetAction --> EnvStep["Environment Step"]
        EnvStep --> StoreTransition["Store Transition"]
        StoreTransition --> CheckReset["Check Reset"]
        CheckReset --> PostInteract["Post-interaction"]
        PostInteract --> Update["Update Networks"]
        Update --> WriteData["Write Data"]
        WriteData --> ResetEnv
    end
```

Sources: [rofunc/learning/RofuncRL/trainers/base_trainer.py:154-202]()

### Environment Interaction and Data Flow

```mermaid
sequenceDiagram
    participant Trainer as "BaseTrainer"
    participant Agent as "Agent"
    participant Env as "Environment"
    participant Memory as "Memory"
    participant Model as "Models"
    
    Trainer->>Env: reset()
    Env->>Trainer: states, infos
    
    loop Training Loop
        Trainer->>Agent: get_action(states)
        Agent->>Model: forward pass
        Model->>Agent: actions, log_prob
        Agent->>Trainer: actions, log_prob
        
        Trainer->>Env: step(actions)
        Env->>Trainer: next_states, rewards, terminated, truncated, infos
        
        Trainer->>Agent: store_transition(states, actions, next_states, rewards, terminated, truncated, infos)
        Agent->>Memory: add_samples(...)
        
        Trainer->>Agent: post_interaction()
        
        alt Update Condition
            Agent->>Memory: sample(...)
            Memory->>Agent: batched data
            Agent->>Model: update parameters
            Agent->>Agent: track_data(...)
        end
        
        Trainer->>Env: reset() [if needed]
        Env->>Trainer: states, infos
    end
```

Sources: [rofunc/learning/RofuncRL/trainers/base_trainer.py:154-202](), [rofunc/learning/RofuncRL/agents/base_agent.py:104-152]()

## Core Agent Components

### BaseAgent

The `BaseAgent` class provides the foundation for all agent implementations with the following key functionality:

- Initialization of models, memory, and logging components
- Interface for action selection, transition storage, and network updates
- Checkpoint management (saving and loading)
- Tracking of rewards and metrics for logging
- Device management for multi-GPU training

```python
# Key BaseAgent Methods:
def act(self, states: torch.Tensor): ...  # Get action from policy
def store_transition(self, states, actions, next_states, rewards, terminated, truncated, infos): ...  # Store experience
def update_net(self): ...  # Update policy/value networks
def save_ckpt(self, path: str): ...  # Save checkpoint
def load_ckpt(self, path: str, load_modules: list = None): ...  # Load checkpoint
```

Sources: [rofunc/learning/RofuncRL/agents/base_agent.py:33-229]()

### PPO Agent

The Proximal Policy Optimization (PPO) agent implements the PPO algorithm with these key features:

- Separate actor (policy) and critic (value) networks
- Generalized Advantage Estimation (GAE)
- Clipped surrogate objective function
- Adaptive learning rate scheduling
- Support for both Gaussian and Beta distributions for continuous actions

```mermaid
flowchart TD
    subgraph "PPO Workflow"
        direction TB
        Collect["Collect Trajectories"] --> ComputeGAE["Compute GAE"]
        ComputeGAE --> NormalizeAdv["Normalize Advantages"]
        NormalizeAdv --> MiniBatch["Mini-batch Sampling"]
        MiniBatch --> PolicyUpdate["Policy Update"]
        PolicyUpdate --> ValueUpdate["Value Update"]
        ValueUpdate --> ClipRatio["Clip Probability Ratio"]
        ClipRatio --> LossCompute["Compute Losses"]
        LossCompute --> GradUpdate["Gradient Update"]
        GradUpdate --> RepeatEpochs["Repeat for Epochs"]
    end
```

Sources: [rofunc/learning/RofuncRL/agents/online/ppo_agent.py:34-344]()

### SAC Agent

The Soft Actor-Critic (SAC) agent implements the SAC algorithm with:

- Off-policy learning with replay buffer
- Entropy maximization for exploration
- Twin critics for value function learning
- Adaptive temperature parameter (alpha)
- Polyak averaging for target network updates

Sources: [rofunc/learning/RofuncRL/agents/online/sac_agent.py:35-288]()

### TD3 Agent

The Twin Delayed Deep Deterministic Policy Gradient (TD3) agent includes:

- Delayed policy updates
- Target policy smoothing regularization
- Twin critics to reduce overestimation bias
- Off-policy learning with replay buffer

Sources: [rofunc/learning/RofuncRL/agents/online/td3_agent.py:36-270]()

### A2C Agent

The Advantage Actor-Critic (A2C) agent provides:

- On-policy learning
- Separate policy and value networks
- Entropy regularization
- Gradient clipping
- Learning rate scheduling

Sources: [rofunc/learning/RofuncRL/agents/online/a2c_agent.py:35-307]()

## Advanced Mixline Agents

RofuncRL implements advanced mixline agents that combine online and offline learning, specialized for motion control and skill learning in robotics.

### AMP Agent

The Adversarial Motion Priors (AMP) agent combines reinforcement learning with motion imitation:

```mermaid
flowchart TB
    subgraph "AMP Components"
        direction TB
        Actor["Actor Network"] --> |"outputs"| Actions["Actions"]
        Critic["Critic Network"] --> |"computes"| QValues["Q-Values"]
        Discriminator["Discriminator"] --> |"distinguishes"| StyleRewards["Style Rewards"]
        MotionDataset["Motion Dataset"] --> |"reference"| Discriminator
        ReplayBuffer["Replay Buffer"] --> |"past experience"| Discriminator
        
        TaskRewards["Task Rewards"] --> |"combined with"| StyleRewards
        StyleRewards --> |"forms"| CombinedRewards["Combined Rewards"]
        CombinedRewards --> |"trains"| Actor
        CombinedRewards --> |"trains"| Critic
    end
```

Sources: [rofunc/learning/RofuncRL/agents/mixline/amp_agent.py:36-445]()

### ASE Agent

The Adversarial Skill Embeddings (ASE) agent extends AMP with skill embedding learning:

```mermaid
flowchart TB
    subgraph "ASE Components"
        direction TB
        Actor["Actor Network"] --> |"outputs"| Actions["Actions"]
        Critic["Critic Network"] --> |"computes"| QValues["Q-Values"]
        Discriminator["Discriminator"] --> |"distinguishes"| StyleRewards["Style Rewards"]
        Encoder["Encoder Network"] --> |"embeds skills"| ASELatents["ASE Latents"]
        ASELatents --> |"conditions"| Actor
        ASELatents --> |"evaluated by"| Encoder
        Encoder --> |"produces"| EncoderRewards["Encoder Rewards"]
        
        MotionDataset["Motion Dataset"] --> |"reference"| Discriminator
        ReplayBuffer["Replay Buffer"] --> |"past experience"| Discriminator
        
        TaskRewards["Task Rewards"] --> CombinedRewards["Combined Rewards"]
        StyleRewards --> CombinedRewards
        EncoderRewards --> CombinedRewards
        CombinedRewards --> |"trains"| Actor
        CombinedRewards --> |"trains"| Critic
    end
```

Sources: [rofunc/learning/RofuncRL/agents/mixline/ase_agent.py:31-437](), [rofunc/learning/RofuncRL/trainers/ase_trainer.py:23-107]()

### ASE-HRL Agent

The Hierarchical ASE Agent extends ASE with hierarchical RL:

```mermaid
flowchart TB
    subgraph "ASE-HRL Components"
        direction TB
        HLPolicy["High-Level Policy"] --> |"outputs"| ASELatents["ASE Latents"]
        ASELatents --> |"conditions"| LLController["Low-Level Controller"]
        LLController --> |"outputs"| Actions["Actions"]
        
        Environment["Environment"] --> |"provides"| States["States"]
        States --> |"input to"| HLPolicy
        States --> |"task-agnostic part to"| LLController
        
        TaskRewards["Task Rewards"] --> HLPolicyTraining["High-Level Policy Training"]
        StyleRewards["Style Rewards"] --> HLPolicyTraining
    end
```

Sources: [rofunc/learning/RofuncRL/agents/mixline/ase_hrl_agent.py:39-441]()

## Training Configuration

RofuncRL trainers are configured using the Hydra configuration system. Key configuration sections include:

| Configuration Section | Description |
|----------------------|-------------|
| `train.Trainer` | General training settings (learning rate, batch size, etc.) |
| `train.Agent` | Agent-specific settings (discount factor, update frequency, etc.) |
| `train.Model` | Model architecture settings (hidden sizes, activation functions, etc.) |
| `task` | Environment and task-specific settings |

Sources: [rofunc/learning/RofuncRL/trainers/base_trainer.py:39-95]()

## Using the RofuncRL System

### Basic Training Flow

The typical workflow for using RofuncRL involves:

1. Creating an environment
2. Configuring the trainer and agent
3. Running the training loop
4. Evaluating the trained agent

```python
# Example usage pattern:
env = gym.make("YourEnvironment")
trainer = BaseTrainer(cfg, env, device="cuda")  # or a specialized trainer
trainer.train()  # Run training loop
trainer.eval()   # Evaluate trained agent
```

The BaseTrainer handles the main training loop, which follows this pattern:

```python
# Simplified training loop:
states, _ = env.reset()
for _ in range(max_steps):
    # Pre-interaction processing
    actions = agent.get_action(states)
    next_states, rewards, terminated, truncated, infos = env.step(actions)
    agent.store_transition(states, actions, next_states, rewards, terminated, truncated, infos)
    # Reset if needed
    if terminated or truncated:
        states, _ = env.reset()
    else:
        states = next_states
    # Post-interaction processing (including model updates)
```

Sources: [rofunc/learning/RofuncRL/trainers/base_trainer.py:154-202]()

### Advanced Training (ASE Example)

For advanced algorithms like ASE, specialized trainers handle the additional complexity:

```python
# ASE training setup
trainer = ASETrainer(cfg, env, device="cuda", hrl=False)
# Training loop handles latent updates
trainer.train()
```

Key components in the ASE trainer include:
- Motion dataset and replay buffer management
- Latent variable updates and scheduling
- Discriminator training
- Skill embedding learning

Sources: [rofunc/learning/RofuncRL/trainers/ase_trainer.py:23-107]()

## Integration with Other Rofunc Components

RofuncRL integrates with other Rofunc components:

- Data collection tools for motion capture processing
- Simulation environments (Isaac Gym, Omniverse)
- Visualization tools
- Pre-trained models (for transfer learning)

The system supports both simulation-only training and real-robot deployment through simulation-to-real transfer techniques.

---

# Page: RL Trainers and Agents

# RL Trainers and Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rofunc/config/learning/rl/train/CURICabinetPPORofuncRL.yaml](rofunc/config/learning/rl/train/CURICabinetPPORofuncRL.yaml)
- [rofunc/learning/RofuncRL/agents/base_agent.py](rofunc/learning/RofuncRL/agents/base_agent.py)
- [rofunc/learning/RofuncRL/agents/mixline/amp_agent.py](rofunc/learning/RofuncRL/agents/mixline/amp_agent.py)
- [rofunc/learning/RofuncRL/agents/mixline/ase_agent.py](rofunc/learning/RofuncRL/agents/mixline/ase_agent.py)
- [rofunc/learning/RofuncRL/agents/mixline/ase_hrl_agent.py](rofunc/learning/RofuncRL/agents/mixline/ase_hrl_agent.py)
- [rofunc/learning/RofuncRL/agents/mixline/odtrans_agent.py](rofunc/learning/RofuncRL/agents/mixline/odtrans_agent.py)
- [rofunc/learning/RofuncRL/agents/online/a2c_agent.py](rofunc/learning/RofuncRL/agents/online/a2c_agent.py)
- [rofunc/learning/RofuncRL/agents/online/ppo_agent.py](rofunc/learning/RofuncRL/agents/online/ppo_agent.py)
- [rofunc/learning/RofuncRL/agents/online/sac_agent.py](rofunc/learning/RofuncRL/agents/online/sac_agent.py)
- [rofunc/learning/RofuncRL/agents/online/td3_agent.py](rofunc/learning/RofuncRL/agents/online/td3_agent.py)
- [rofunc/learning/RofuncRL/trainers/ase_trainer.py](rofunc/learning/RofuncRL/trainers/ase_trainer.py)
- [rofunc/learning/RofuncRL/trainers/base_trainer.py](rofunc/learning/RofuncRL/trainers/base_trainer.py)

</details>



## Purpose and Scope

This document explains the Reinforcement Learning (RL) Trainer and Agent system in Rofunc - a key component of the learning framework that enables training RL policies for robot control. The Trainer orchestrates the training process, while Agents implement specific RL algorithms. For information about the specific RL tasks that can be solved with these trainers and agents, see [RL Tasks](#2.1.2).

## Overview

The RL system in Rofunc is organized around two main components:

1. **Trainers**: Classes that manage the training process, coordinate environment interactions, and handle evaluation.
2. **Agents**: Implementations of specific RL algorithms that define the learning strategy and neural network updates.

```mermaid
flowchart TB
    subgraph "RL Training System"
        Trainer["BaseTrainer"]
        Agent["BaseAgent"]
        Env["Environment"]
        Memory["Memory"]
        
        Trainer -->|"initializes"| Agent
        Trainer -->|"interacts with"| Env
        Agent -->|"uses"| Memory
        Trainer -->|"training loop"| Agent
        Env -->|"provides states, rewards"| Agent
        Agent -->|"selects actions"| Env
    end
```

Sources: [rofunc/learning/RofuncRL/trainers/base_trainer.py:39-306](), [rofunc/learning/RofuncRL/agents/base_agent.py:33-229]()

## Trainer Architecture

The `BaseTrainer` serves as the foundation for all trainers, implementing the core training loop and interaction logic.

```mermaid
classDiagram
    class BaseTrainer {
        +__init__(cfg, env, device, env_name, inference)
        +train()
        +pre_interaction()
        +post_interaction()
        +eval()
        +inference()
        +get_action(states)
        +write_tensorboard()
    }
    
    class ASETrainer {
        +__init__(cfg, env, device, env_name, hrl, inference)
        +pre_interaction()
        +post_interaction()
        +_reset_latents(env_ids)
        +_update_latents()
    }
    
    BaseTrainer <|-- ASETrainer
```

Sources: [rofunc/learning/RofuncRL/trainers/base_trainer.py:39-306](), [rofunc/learning/RofuncRL/trainers/ase_trainer.py:16-107]()

### Training Process

The main training loop follows this general flow:

1. The environment is reset
2. For each step:
   - `pre_interaction()` is called
   - The agent selects an action
   - The environment is stepped with the action
   - The transition is stored
   - `post_interaction()` is called, which may trigger the agent's learning
3. The environment is closed

```mermaid
sequenceDiagram
    participant Trainer as "BaseTrainer"
    participant Agent as "Agent"
    participant Env as "Environment"
    
    Trainer->>Env: reset()
    Env-->>Trainer: states, info
    loop For each step
        Trainer->>Trainer: pre_interaction()
        Trainer->>Agent: get_action(states)
        Agent-->>Trainer: actions
        Trainer->>Env: step(actions)
        Env-->>Trainer: next_states, rewards, terminated, truncated, info
        Trainer->>Agent: store_transition(states, actions, next_states, rewards, terminated, truncated, info)
        Trainer->>Trainer: post_interaction()
        Note over Trainer,Agent: If conditions met, call agent.update_net()
        Note over Trainer: Optional TensorBoard logging and checkpointing
    end
    Trainer->>Env: close()
```

Sources: [rofunc/learning/RofuncRL/trainers/base_trainer.py:154-202]()

### Key Trainer Methods

- `__init__(cfg, env, device, env_name, inference)`: Initializes the trainer with configuration, environment, and other parameters.
- `train()`: The main training loop that orchestrates environment interactions and agent updates.
- `pre_interaction()`: Called before environment interaction, can be overridden by specific trainers.
- `post_interaction()`: Called after environment interaction, handles logging, checkpointing, and triggering agent updates.
- `eval()`: Evaluates the agent on the evaluation environment.
- `inference()`: Runs the agent in inference mode without training.

Sources: [rofunc/learning/RofuncRL/trainers/base_trainer.py:40-306]()

## Agent Architecture

The `BaseAgent` provides the foundation for all RL agent implementations, defining common functionality and interfaces.

```mermaid
classDiagram
    class BaseAgent {
        +__init__(cfg, observation_space, action_space, memory, device, experiment_dir, rofunc_logger)
        +act(states) abstract
        +store_transition(states, actions, next_states, rewards, terminated, truncated, infos)
        +update_net() abstract
        +save_ckpt(path)
        +load_ckpt(path, load_modules)
        +track_data(tag, value)
    }
    
    class PPOAgent {
        +act(states, deterministic)
        +store_transition(states, actions, next_states, rewards, terminated, truncated, infos)
        +update_net()
    }
    
    class SACAgent {
        +act(states, deterministic)
        +store_transition(states, actions, next_states, rewards, terminated, truncated, infos)
        +update_net()
    }
    
    class TD3Agent {
        +act(states, deterministic)
        +store_transition(states, actions, next_states, rewards, terminated, truncated, infos)
        +update_net()
    }
    
    class A2CAgent {
        +act(states, deterministic)
        +store_transition(states, actions, next_states, rewards, terminated, truncated, infos)
        +update_net()
    }
    
    class AMPAgent {
        +act(states, deterministic)
        +store_transition(states, actions, next_states, rewards, terminated, truncated, infos)
        +update_net()
    }
    
    class ASEAgent {
        +act(states, deterministic, ase_latents)
        +store_transition(states, actions, next_states, rewards, terminated, truncated, infos)
        +update_net()
    }
    
    class ASEHRLAgent {
        +act(states, deterministic)
        +store_transition(states, actions, next_states, rewards, terminated, truncated, infos)
        +update_net()
        +_get_llc_action(states, omega_actions)
    }
    
    BaseAgent <|-- PPOAgent
    BaseAgent <|-- SACAgent
    BaseAgent <|-- TD3Agent
    BaseAgent <|-- A2CAgent
    BaseAgent <|-- AMPAgent
    AMPAgent <|-- ASEAgent
    BaseAgent <|-- ASEHRLAgent
```

Sources: [rofunc/learning/RofuncRL/agents/base_agent.py:33-229](), [rofunc/learning/RofuncRL/agents/online/ppo_agent.py:34-344](), [rofunc/learning/RofuncRL/agents/online/sac_agent.py:35-288](), [rofunc/learning/RofuncRL/agents/online/td3_agent.py:36-270](), [rofunc/learning/RofuncRL/agents/online/a2c_agent.py:35-307](), [rofunc/learning/RofuncRL/agents/mixline/amp_agent.py:36-446](), [rofunc/learning/RofuncRL/agents/mixline/ase_agent.py:31-437](), [rofunc/learning/RofuncRL/agents/mixline/ase_hrl_agent.py:39-441]()

### Key Agent Methods

- `__init__(cfg, observation_space, action_space, memory, device, experiment_dir, rofunc_logger)`: Initializes the agent with configuration and spaces.
- `act(states, deterministic=False)`: Selects actions based on the current state observations, returns actions and optional log probabilities.
- `store_transition(states, actions, next_states, rewards, terminated, truncated, infos)`: Stores transitions in the agent's memory.
- `update_net()`: Updates the agent's networks using the stored transitions.
- `save_ckpt(path)`: Saves the agent's model checkpoints.
- `load_ckpt(path, load_modules=None)`: Loads the agent's model checkpoints.

Sources: [rofunc/learning/RofuncRL/agents/base_agent.py:33-229]()

## Agent Types

Rofunc supports multiple RL agent types, categorized into Online RL, Mixline RL, and experimental algorithms.

### Online RL Agents

These are standard online RL algorithms that learn directly from environment interactions.

#### PPO Agent

Proximal Policy Optimization (PPO) is an on-policy algorithm that uses clipped surrogate objectives to ensure stable learning.

```python
# Key configuration parameters for PPO
discount: 0.99                      # Discount factor gamma
td_lambda: 0.95                     # TD(lambda) for GAE
learning_epochs: 8                  # Number of epochs per update
mini_batch_size: 8                  # Mini-batch size
lr_a: 5e-4                          # Actor learning rate
lr_c: 5e-4                          # Critic learning rate
entropy_loss_scale: 0.01            # Entropy loss scale
ratio_clip: 0.2                     # PPO clipping parameter
```

Sources: [rofunc/learning/RofuncRL/agents/online/ppo_agent.py:34-344](), [rofunc/config/learning/rl/train/CURICabinetPPORofuncRL.yaml:1-92]()

#### SAC Agent

Soft Actor-Critic (SAC) is an off-policy algorithm that optimizes a stochastic policy with entropy regularization.

Key components:
- Actor network that outputs actions and log probabilities
- Twin critics for value estimation (reduces overestimation bias)
- Entropy coefficient that can be automatically adjusted

Sources: [rofunc/learning/RofuncRL/agents/online/sac_agent.py:35-288]()

#### TD3 Agent

Twin Delayed Deep Deterministic Policy Gradient (TD3) improves upon DDPG with twin critics, delayed policy updates, and target policy smoothing.

Key features:
- Twin critics to reduce value overestimation
- Delayed policy updates
- Target policy smoothing with noise

Sources: [rofunc/learning/RofuncRL/agents/online/td3_agent.py:36-270]()

#### A2C Agent

Advantage Actor-Critic (A2C) is an on-policy algorithm that uses the advantage function to reduce variance in policy gradient updates.

Sources: [rofunc/learning/RofuncRL/agents/online/a2c_agent.py:35-307]()

### Mixline RL Agents

These agents combine online RL with reference data, typically for motion generation and control.

#### AMP Agent

Adversarial Motion Priors (AMP) uses a discriminator to encourage the agent to produce realistic motions similar to reference data.

```mermaid
flowchart TB
    subgraph "AMP Components"
        Policy["Policy Network"]
        Value["Value Network"]
        Disc["Discriminator Network"]
        MotionData["Motion Dataset"]
        ReplayBuffer["Replay Buffer"]
        
        Policy -->|"selects actions"| Actions
        States -->|"input"| Policy
        States -->|"input"| Value
        AmpStates["AMP States"] -->|"input"| Disc
        MotionData -->|"reference data"| Disc
        ReplayBuffer -->|"previous experience"| Disc
        
        Disc -->|"style rewards"| CombinedRewards
        TaskRewards -->|"task rewards"| CombinedRewards
        CombinedRewards -->|"learning signal"| Policy
        CombinedRewards -->|"target values"| Value
    end
```

Key features:
- Task rewards for achieving objectives
- Style rewards from a discriminator to ensure motion realism
- Motion dataset for reference motions

Sources: [rofunc/learning/RofuncRL/agents/mixline/amp_agent.py:36-446]()

#### ASE Agent

Adversarial Skill Embeddings (ASE) extends AMP with a latent skill space, allowing for more diverse and reusable skills.

Key additions to AMP:
- Encoder network to produce skill embeddings
- Skill latent space for controlling the type of motion

Sources: [rofunc/learning/RofuncRL/agents/mixline/ase_agent.py:31-437]()

#### ASE HRL Agent

Hierarchical Reinforcement Learning with ASE uses a pre-trained low-level controller (LLC) with a high-level policy for task planning.

```mermaid
flowchart TB
    subgraph "ASE HRL Components"
        HighLevelPolicy["High-Level Policy"]
        LowLevelController["Low-Level Controller (ASE)"]
        HighLevelValue["High-Level Value Network"]
        
        TaskStates["Task States"] -->|"input"| HighLevelPolicy
        HighLevelPolicy -->|"omega_actions (skill embeddings)"| LowLevelController
        TaskAgnosticStates["Task-Agnostic States"] -->|"input"| LowLevelController
        LowLevelController -->|"low-level actions"| Actions
        
        TaskStates -->|"input"| HighLevelValue
        CombinedRewards -->|"learning signal"| HighLevelPolicy
        CombinedRewards -->|"target values"| HighLevelValue
    end
```

Key features:
- High-level policy outputs skill embeddings
- Pre-trained low-level controller (ASE) translates embeddings to actions
- Hierarchical structure for long-horizon tasks

Sources: [rofunc/learning/RofuncRL/agents/mixline/ase_hrl_agent.py:39-441]()

### Specialized Trainers

Some RL algorithms require specialized trainers to handle their unique requirements.

#### ASE Trainer

The ASE Trainer is specifically designed to work with ASE and ASE HRL agents, handling latent skill management and reference motion collection.

Key functionality:
- Management of skill latent space
- Periodic updating of skill latents
- Reference motion collection for training

Sources: [rofunc/learning/RofuncRL/trainers/ase_trainer.py:16-107]()

## Training Configuration

RL training in Rofunc is highly configurable through YAML configuration files. Here's an example PPO configuration:

```yaml
# Trainer parameters
Trainer:
  experiment_name:                            # Experiment name for logging
  write_interval: 100                         # TensorBoard write interval
  maximum_steps: 100000                       # Maximum training steps
  eval_flag: False                            # Enable/disable evaluation
  
# Agent parameters
Agent:
  discount: 0.99                              # Discount factor gamma
  td_lambda: 0.95                             # TD(lambda) for GAE
  learning_epochs: 8                          # Epochs per update
  mini_batch_size: 8                          # Mini-batch size
  lr_a: 5e-4                                  # Actor learning rate
  lr_c: 5e-4                                  # Critic learning rate
  
# Model parameters
Model:
  actor:
    type: "Gaussian"                          # Actor distribution type
    mlp_hidden_dims: [ 512, 256, 128 ]        # Actor network architecture
  critic:
    mlp_hidden_dims: [ 512, 256, 128 ]        # Critic network architecture
```

Sources: [rofunc/config/learning/rl/train/CURICabinetPPORofuncRL.yaml:1-92]()

## Usage Flow

The typical usage flow for training an RL agent in Rofunc involves:

1. Creating an environment
2. Initializing a trainer with the environment and configuration
3. Creating an agent through the trainer
4. Running the training loop

```mermaid
sequenceDiagram
    participant User
    participant Environment
    participant Trainer
    participant Agent
    
    User->>Environment: Create environment
    User->>Trainer: Initialize trainer(cfg, env, device)
    Trainer->>Agent: Initialize agent
    User->>Trainer: Call train()
    
    loop Training Loop
        Trainer->>Environment: Step with actions
        Environment-->>Trainer: next_states, rewards
        Trainer->>Agent: store_transition()
        Trainer->>Agent: update_net() periodically
    end
    
    User->>Trainer: Call inference() for testing
```

## Conclusion

The RL Trainers and Agents system in Rofunc provides a flexible and extensible framework for training various reinforcement learning algorithms. From standard online RL methods like PPO and SAC to specialized algorithms for motion generation like AMP and ASE, the architecture supports diverse learning approaches while maintaining a consistent interface.

---

# Page: RL Tasks

# RL Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rofunc/config/learning/rl/task/HumanoidASEGetupSwordShield.yaml](rofunc/config/learning/rl/task/HumanoidASEGetupSwordShield.yaml)
- [rofunc/config/learning/rl/task/HumanoidASEHeadingSwordShield.yaml](rofunc/config/learning/rl/task/HumanoidASEHeadingSwordShield.yaml)
- [rofunc/config/learning/rl/task/HumanoidASEPerturbSwordShield.yaml](rofunc/config/learning/rl/task/HumanoidASEPerturbSwordShield.yaml)
- [rofunc/config/learning/rl/task/HumanoidHOTUHeading.yaml](rofunc/config/learning/rl/task/HumanoidHOTUHeading.yaml)
- [rofunc/config/learning/rl/task/HumanoidHOTUPerturb.yaml](rofunc/config/learning/rl/task/HumanoidHOTUPerturb.yaml)
- [rofunc/config/learning/rl/task/HumanoidHOTUStyle.yaml](rofunc/config/learning/rl/task/HumanoidHOTUStyle.yaml)
- [rofunc/config/learning/rl/train/HumanoidHOTUHeadingRofuncRL.yaml](rofunc/config/learning/rl/train/HumanoidHOTUHeadingRofuncRL.yaml)
- [rofunc/config/learning/rl/train/HumanoidHOTUStyleRofuncRL.yaml](rofunc/config/learning/rl/train/HumanoidHOTUStyleRofuncRL.yaml)
- [rofunc/learning/RofuncRL/tasks/__init__.py](rofunc/learning/RofuncRL/tasks/__init__.py)
- [rofunc/learning/RofuncRL/trainers/__init__.py](rofunc/learning/RofuncRL/trainers/__init__.py)

</details>



## Purpose and Scope

This document provides detailed information about the task system in the RofuncRL framework. Tasks in RofuncRL define reinforcement learning environments where agents operate, providing the observation space, action space, reward functions, and termination conditions. This page covers task organization, configuration, and the various task types available in the framework.

For information about the agents that operate within these tasks, see [RL Trainers and Agents](#2.1.1). For advanced algorithms that use these tasks, see [Advanced RL Algorithms](#2.1.3).

## Task System Architecture

The RofuncRL task system is structured as a collection of task classes that are registered with a central task registry. Tasks are organized by environment type (primarily Isaac Gym and Omni Isaac Gym) and further categorized by domain.

```mermaid
graph TD
    subgraph "Task Registry"
        TaskClass["Tasks Class"]
        IsaacGymTasks["Isaac Gym Tasks"]
        OmniIsaacGymTasks["Omni Isaac Gym Tasks"]
    end
    
    TaskClass --> IsaacGymTasks
    TaskClass --> OmniIsaacGymTasks
    
    subgraph "Isaac Gym Task Categories"
        BasicTasks["Basic Tasks"]
        RobotTasks["Robot Tasks"]
        HumanoidTasks["Humanoid Tasks"]
        HandTasks["Hand Tasks"]
    end
    
    IsaacGymTasks --> BasicTasks
    IsaacGymTasks --> RobotTasks
    IsaacGymTasks --> HumanoidTasks
    IsaacGymTasks --> HandTasks
    
    BasicTasks --> |"Contains"| Ant["AntTask"]
    BasicTasks --> |"Contains"| Cartpole["CartpoleTask"]
    
    RobotTasks --> |"Contains"| CURI["CURICabinetTask, etc."]
    RobotTasks --> |"Contains"| Franka["FrankaCabinetTask, etc."]
    
    HumanoidTasks --> |"Contains"| HumanoidBase["HumanoidTask"]
    HumanoidTasks --> |"Contains"| HumanoidAMP["HumanoidAMPTask"]
    HumanoidTasks --> |"Contains"| HumanoidASE["HumanoidASE* Tasks"]
    HumanoidTasks --> |"Contains"| HumanoidPhysHOI["HumanoidPhysHOITask"]
    
    HandTasks --> |"Contains"| ShadowHand["ShadowHand* Tasks"]
    HandTasks --> |"Contains"| QbSoftHand["QbSoftHand* Tasks"]
```

Sources: [rofunc/learning/RofuncRL/tasks/__init__.py:1-57]()

## Task Registration

Tasks are registered in a central registry through the `Tasks` class, which maps task names to their corresponding implementation classes. This facilitates easy instantiation of tasks based on their names.

```mermaid
graph LR
    subgraph "Task Registration"
        TR["Tasks Registry"]
        TaskMap["task_map Dictionary"]
        
        TR -->|"contains"| TaskMap
        
        subgraph "Task Name to Class Mapping"
            TaskName1["Ant"] --> TaskClass1["AntTask"]
            TaskName2["HumanoidAMP"] --> TaskClass2["HumanoidAMPTask"]
            TaskName3["ShadowHandGrasp"] --> TaskClass3["ShadowHandGraspTask"]
            TaskNameN["..."] --> TaskClassN["..."]
        end
        
        TaskMap -->|"maps"| TaskName1
        TaskMap -->|"maps"| TaskName2
        TaskMap -->|"maps"| TaskName3
        TaskMap -->|"maps"| TaskNameN
    end
```

Sources: [rofunc/learning/RofuncRL/tasks/__init__.py:59-112]()

## Task Categories

The RofuncRL framework includes a diverse range of tasks that can be categorized into several groups:

### Basic Tasks
Fundamental RL environments for testing algorithms:
- Ant: Multi-legged locomotion task
- Cartpole: Classic inverted pendulum balancing task

### Robot Manipulation Tasks
Tasks involving robotic arms and manipulators:
- CURI Cabinet: Cabinet opening/closing with CURI robot
- CURI Coffee Stirring: Coffee stirring with CURI robot
- Franka Cabinet: Cabinet manipulation with Franka Emika robot
- Franka Cube Stack: Cube stacking with Franka Emika robot

### Humanoid Tasks
Tasks involving humanoid characters with various objectives:
- Basic Humanoid: Basic humanoid locomotion
- Humanoid AMP: Advanced humanoid motion control using Adversarial Motion Priors
- ASE Humanoid Tasks: Advanced Style-conditioned Embedding tasks including:
  - Getup: Recovering from fallen positions
  - Perturb: Maintaining balance under perturbations
  - Heading: Following target headings/directions
  - Location: Reaching target locations
  - Reach: Reaching for objects
  - Strike: Making striking motions with objects (e.g., sword)
- PhysHOI: Physics-based Human-Object Interaction tasks

### Hand Manipulation Tasks
Dexterous manipulation tasks with various hand models:
- Shadow Hand: Various manipulation tasks with the Shadow Hand model, including:
  - Grasping
  - Re-orientation
  - Block stacking
  - Door opening/closing
  - Object catching
  - Tool use (scissors, pen)
- QB Soft Hand: Tasks using the soft QB Hand model, including:
  - Basic grasping
  - Bimanual manipulation
  - Synergy-based control

Sources: [rofunc/learning/RofuncRL/tasks/__init__.py:5-57]()

## Task Configuration

Tasks in RofuncRL are configured using YAML files. These configuration files define all aspects of a task, including environment parameters, simulation settings, and task-specific behaviors.

### Common Configuration Structure

Task configurations typically include the following sections:

| Section | Description |
|---------|-------------|
| `name` | Task name identifier |
| `physics_engine` | Physics engine to use (e.g., PhysX) |
| `env` | Environment settings (numEnvs, spacing, episode length, etc.) |
| `sim` | Simulation settings (timestep, gravity, etc.) |
| `task` | Task-specific settings and parameters |

### Example Configuration Elements

Below are important configuration parameters commonly found in task definitions:

#### Environment Settings
- `numEnvs`: Number of parallel environments to simulate
- `envSpacing`: Spacing between environments
- `episodeLength`: Maximum steps per episode
- `controlFrequencyInv`: Control frequency divider (lower = more frequent control)
- `terminationHeight`: Height below which episode terminates (for humanoids)

#### Physics Simulation
- `dt`: Simulation timestep
- `substeps`: Number of physics steps per control step
- `gravity`: Gravity vector
- `physx`: PhysX physics engine parameters

#### Task-Specific Parameters
For Humanoid ASE/HOTU tasks:
- `localRootObs`: Whether to use local root observations
- `keyBodies`: Important body parts to track
- `motion_file`: Reference motion data file paths
- `stateInit`: Initial state initialization method
- `enableTaskObs`: Enable task-specific observations

Sources: 
- [rofunc/config/learning/rl/task/HumanoidHOTUPerturb.yaml:1-179]()
- [rofunc/config/learning/rl/task/HumanoidHOTUHeading.yaml:1-179]()
- [rofunc/config/learning/rl/task/HumanoidASEGetupSwordShield.yaml:1-139]()

## Task Integration with Trainers

Tasks are integrated with the training system through trainers, which orchestrate the interaction between agents and tasks. The diagram below illustrates this integration:

```mermaid
graph TD
    subgraph "RofuncRL Framework"
        Trainers["Trainers"] -->|"selects"| Trainer["Specific Trainer\n(PPO, SAC, ASE, etc.)"]
        Tasks["Tasks"] -->|"selects"| Task["Specific Task\n(Humanoid, CURI, etc.)"]
        
        Trainer -->|"interacts with"| Task
        Trainer -->|"manages"| Agent["Agent"]
        
        Agent -->|"acts in"| Task
        Task -->|"provides observations,\nrewards to"| Agent
    end
```

Sources: 
- [rofunc/learning/RofuncRL/tasks/__init__.py:1-143]()
- [rofunc/learning/RofuncRL/trainers/__init__.py:1-27]()

## Task Configuration Examples

Below is a simplified example of how task configurations are structured, highlighting key parameters for a humanoid task:

### Humanoid Heading Task Configuration

```
name: HumanoidHOTUHeading
physics_engine: ${..physics_engine}
env:
  numEnvs: 4096
  envSpacing: 2
  episodeLength: 300
  pdControl: True
  powerScale: 1.0
  controlFrequencyInv: 2  # 30 Hz
  
  # Task-specific parameters
  tarSpeedMin: 1.5
  tarSpeedMax: 1.6
  headingChangeStepsMin: 100
  headingChangeStepsMax: 200
  enableRandHeading: True
  enableTaskObs: True
  
sim:
  dt: 0.0166  # 1/60 s
  substeps: 2
  gravity: [0.0, 0.0, -9.81]
  
task:
  # Domain randomization
  randomize: False
  randomization_params:
    # Various randomization settings...
  
  # Task-specific parameters
  use_synergy: True  # Use synergy for hand control
```

Sources: 
- [rofunc/config/learning/rl/task/HumanoidHOTUHeading.yaml:1-179]()
- [rofunc/config/learning/rl/task/HumanoidHOTUStyle.yaml:1-174]()

## Trainer-Specific Task Configuration

Certain trainers require specific task configurations to enable advanced features:

### ASE (Advanced Style-conditioned Embedding) Tasks

ASE tasks include additional parameters for style conditioning and hierarchical reinforcement learning:

```
Agent:
  learn_style: True
  
  # ASE-specific parameters
  ase_latent_dim: 64
  ase_latent_steps_min: 1
  ase_latent_steps_max: 150
  
  # Reward weights
  task_reward_weight: 0
  style_reward_weight: 1
  hrl_style_reward_weight: 2
  
  # Hierarchical RL parameters
  llc_ckpt_path: ""
  llc_steps_per_high_action: 1
```

Sources:
- [rofunc/config/learning/rl/train/HumanoidHOTUStyleRofuncRL.yaml:1-114]()
- [rofunc/config/learning/rl/train/HumanoidHOTUHeadingRofuncRL.yaml:1-101]()

## Using Tasks in the Framework

Tasks are typically instantiated based on their names, which are mapped to their corresponding implementations through the task registry. The following is a conceptual example of how tasks are used:

1. **Task Selection**: Select a task by name (e.g., "HumanoidAMP")
2. **Task Instantiation**: Create the task instance using the Tasks registry
3. **Task Configuration**: Apply configuration parameters from YAML files
4. **Trainer Integration**: Connect the task to a trainer
5. **Agent Training**: Use the task environment for agent training

This process enables flexible use of various tasks with different training algorithms in the RofuncRL framework.

---

# Page: Advanced RL Algorithms

# Advanced RL Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/lfd/RofuncRL/A2C.md](doc/source/lfd/RofuncRL/A2C.md)
- [doc/source/lfd/RofuncRL/DTrans.md](doc/source/lfd/RofuncRL/DTrans.md)
- [doc/source/lfd/RofuncRL/HOTU.md](doc/source/lfd/RofuncRL/HOTU.md)
- [doc/source/lfd/RofuncRL/SAC.md](doc/source/lfd/RofuncRL/SAC.md)
- [doc/source/lfd/RofuncRL/TD3.md](doc/source/lfd/RofuncRL/TD3.md)
- [doc/source/lfd/RofuncRL/index.rst](doc/source/lfd/RofuncRL/index.rst)
- [doc/source/lfd/index.rst](doc/source/lfd/index.rst)
- [rofunc/config/learning/rl/task/HumanoidASEGetupSwordShield.yaml](rofunc/config/learning/rl/task/HumanoidASEGetupSwordShield.yaml)
- [rofunc/config/learning/rl/task/HumanoidASEHeadingSwordShield.yaml](rofunc/config/learning/rl/task/HumanoidASEHeadingSwordShield.yaml)
- [rofunc/config/learning/rl/task/HumanoidASEPerturbSwordShield.yaml](rofunc/config/learning/rl/task/HumanoidASEPerturbSwordShield.yaml)

</details>



## Purpose and Scope

This document provides detailed information about the advanced reinforcement learning algorithms implemented in the RofuncRL framework. Specifically, we focus on "mixline" approaches that combine elements of both online and offline reinforcement learning. For information about basic online RL algorithms (PPO, SAC, TD3, A2C), see [RL Trainers and Agents](#2.1.1). For information about general task configuration, see [RL Tasks](#2.1.2).

## Mixline Reinforcement Learning

RofuncRL categorizes reinforcement learning algorithms into three main types:

1. **Online RL**: Algorithms that learn through direct interaction with the environment (A2C, PPO, TD3, SAC)
2. **Offline RL**: Algorithms that learn from pre-collected datasets without direct environment interaction (CQL, BCQ, DTrans, TD3-BC, EDAC)
3. **Mixline RL**: Hybrid approaches that combine online learning with offline demonstration data (AMP, ASE, ODTrans, HOTU)

### Mixline Algorithm Architecture

```mermaid
graph TD
    subgraph "RofuncRL Algorithms"
        OnlineRL["Online RL"]
        OfflineRL["Offline RL"]
        MixlineRL["Mixline RL"]
    end
    
    subgraph "Online Algorithms"
        A2C["A2C"]
        PPO["PPO"]
        TD3["TD3"]
        SAC["SAC"]
    end
    
    subgraph "Offline Algorithms"
        CQL["CQL"]
        BCQ["BCQ"]
        DTrans["DTrans"]
        TD3BC["TD3-BC"]
        EDAC["EDAC"]
    end
    
    subgraph "Mixline Algorithms"
        AMP["AMP"]
        ASE["ASE"]
        ODTrans["ODTrans"]
        HOTU["HOTU"]
    end
    
    OnlineRL --- OnlineAlgorithms
    OfflineRL --- OfflineAlgorithms
    MixlineRL --- MixlineAlgorithms
    
    DemonstrationData["Demonstration Data"] -->|"informs"| OfflineRL
    DemonstrationData -->|"informs"| MixlineRL
    Environment["Environment Interaction"] -->|"informs"| OnlineRL
    Environment -->|"informs"| MixlineRL
```

Sources: `doc/source/lfd/RofuncRL/index.rst`

## Decision Transformer (DTrans)

Decision Transformer (DTrans) is an offline reinforcement learning method implemented in RofuncRL. As described in the documentation:

> Decision Transfer is an offline reinforcement learning method that learns a policy from a dataset of expert demonstrations. Unlike prior approaches to RL that fit value functions or compute policy gradients, Decision Transformer simply outputs the optimal actions by leveraging a causally masked Transformer. By conditioning an autoregressive model on the desired return (reward), past states, and actions, Decision Transformer model can generate future actions that achieve the desired return.

### DTrans Architecture

```mermaid
graph LR
    subgraph "Decision Transformer"
        ReturnTokens["Return-to-go Tokens"]
        StateTokens["State Tokens"]
        ActionTokens["Action Tokens"]
        TransformerModel["Causally Masked Transformer"]
        PredictedActions["Predicted Actions"]
    end
    
    ReturnTokens -->|"input"| TransformerModel
    StateTokens -->|"input"| TransformerModel
    ActionTokens -->|"input"| TransformerModel
    TransformerModel -->|"outputs"| PredictedActions
```

The ODTrans algorithm (Online Decision Transformer) extends DTrans to incorporate online learning components, creating a mixline approach that can adapt to new situations while leveraging the sequence modeling capabilities of the transformer architecture.

Sources: `doc/source/lfd/RofuncRL/DTrans.md`

## Adversarial Motion Priors (AMP)

AMP is a mixline reinforcement learning approach in RofuncRL that uses adversarial training to ensure that generated motions match the statistics of reference motion data. The key concept in AMP is to use a discriminator network that distinguishes between reference motions and policy-generated motions.

### AMP Component Architecture

```mermaid
graph TD
    subgraph "AMP Architecture"
        PolicyNetwork["Policy Network"]
        Discriminator["Motion Discriminator"]
        RewardFunction["Composite Reward"]
    end
    
    subgraph "Training Process"
        PolicyLoss["Policy Loss"]
        DiscriminatorLoss["Discriminator Loss"]
    end
    
    ReferenceMotions["Reference Motions"] -->|"trains"| Discriminator
    PolicyNetwork -->|"generates"| GeneratedMotions["Generated Motions"]
    GeneratedMotions -->|"evaluated by"| Discriminator
    Discriminator -->|"provides style reward"| RewardFunction
    TaskObjective["Task Objective"] -->|"provides task reward"| RewardFunction
    RewardFunction -->|"informs"| PolicyLoss
    
    PolicyLoss -->|"updates"| PolicyNetwork
    DiscriminatorLoss -->|"updates"| Discriminator
```

Sources: `doc/source/lfd/RofuncRL/index.rst`

## Adversarial Skill Embeddings (ASE)

ASE is a mixline reinforcement learning approach that extends AMP by organizing motion skills into a latent embedding space. This allows for more structured control over motion generation and skill transfer. Based on the configuration files, ASE is used primarily for humanoid control tasks, including:

- HumanoidASEGetupSwordShield - Getting up while holding a sword and shield
- HumanoidASEPerturbSwordShield - Handling perturbations while holding items
- HumanoidASEHeadingSwordShield - Moving in specific directions with equipped items

### ASE Task Configuration

ASE tasks use several key components configured in YAML files:

- PD (Proportional-Derivative) control for the humanoid
- Tracking of key body parts (hands, feet, and held items)
- Multi-step temporal observations
- Various initialization strategies (default, hybrid, recovery episodes)

```mermaid
graph TD
    subgraph "ASE Task Configuration"
        PDControl["pdControl: True"]
        ControlFreq["controlFrequencyInv: 2 (30Hz)"]
        KeyBodies["keyBodies: hands, feet, items"]
        ContactBodies["contactBodies: feet"]
        StateInit["stateInit: Hybrid/Default"]
        AMPObsSteps["numAMPObsSteps: 10"]
    end
    
    subgraph "Initialization Strategies"
        HybridInit["hybridInitProb: 0.5"]
        RecoveryEpisode["recoveryEpisodeProb: 0.2"]
        FallInit["fallInitProb: 0.1"]
    end
    
    StateInit --- HybridInit
    StateInit --- RecoveryEpisode
    StateInit --- FallInit
```

### ASE Algorithm Architecture

```mermaid
graph TD
    subgraph "ASE Components"
        SkillEncoder["Skill Encoder"]
        SkillDiscriminator["Skill Discriminator"]
        PolicyNetwork["Policy Network"]
        LatentSpace["Skill Latent Space"]
    end
    
    DemonstrationMotions["Demonstration Motions"] -->|"encoded into"| SkillEncoder
    SkillEncoder -->|"populates"| LatentSpace
    LatentSpace -->|"conditions"| PolicyNetwork
    PolicyNetwork -->|"generates actions"| GeneratedMotions["Generated Motions"]
    GeneratedMotions -->|"evaluated by"| SkillDiscriminator
    DemonstrationMotions -->|"compared with"| SkillDiscriminator
```

Sources: `rofunc/config/learning/rl/task/HumanoidASEGetupSwordShield.yaml`, `rofunc/config/learning/rl/task/HumanoidASEPerturbSwordShield.yaml`, `rofunc/config/learning/rl/task/HumanoidASEHeadingSwordShield.yaml`

## Human-Humanoid Transfer (HOTU)

HOTU (Human-Humanoid Robots Cross-Embodiment Behavior-Skill Transfer) focuses on transferring human motion and skills to humanoid robots with different embodiments. It uses decomposed adversarial learning from demonstration to bridge the gap between human and robot capabilities.

While detailed implementation information is limited in the available documentation, HOTU builds on the adversarial learning approaches like AMP and ASE, but specifically targets cross-embodiment transfer between humans and robots.

Sources: `doc/source/lfd/RofuncRL/HOTU.md`

## Comparison of Advanced Algorithms

The following table compares the key characteristics and use cases of the advanced RL algorithms in RofuncRL:

| Algorithm | Type | Key Characteristics | Primary Use Cases |
|-----------|------|---------------------|------------------|
| AMP | Mixline | Adversarial motion matching, task-oriented policy | Character animation, natural locomotion |
| ASE | Mixline | Skill embedding space, structured motion generation | Multi-skill tasks, motion style transfer |
| DTrans/ODTrans | Offline/Mixline | Transformer-based sequence modeling | Long-horizon sequential tasks |
| HOTU | Mixline | Cross-embodiment transfer, decomposed adversarial learning | Human-to-robot skill transfer |

## Integration in RofuncRL Framework

These advanced algorithms are integrated into the RofuncRL framework, sharing the same trainer-agent-task architecture as the standard algorithms:

```mermaid
graph TB
    subgraph "RofuncRL Framework"
        subgraph "Advanced Algorithm Components"
            MixlineTrainers["Trainers (AMPTrainer, ASETrainer, etc.)"]
            MixlineAgents["Agents (AMPAgent, ASEAgent, etc.)"]
            Tasks["Tasks (Humanoid tasks, etc.)"]
            Models["Models (Actors, Critics, Discriminators)"]
        end
        
        MixlineTrainers -->|"trains"| MixlineAgents
        MixlineAgents -->|"act in"| Tasks
        MixlineAgents -->|"uses"| Models
        Tasks -->|"provides feedback to"| MixlineTrainers
    end
```

Sources: `doc/source/lfd/RofuncRL/index.rst`

## Summary

The advanced reinforcement learning algorithms in RofuncRL provide powerful approaches for combining demonstration data with online learning. These mixline approaches are particularly valuable for complex robotics tasks where pure online learning might be sample-inefficient, and pure offline learning might lack adaptability.

The implementation of AMP, ASE, DTrans/ODTrans, and HOTU within the consistent RofuncRL framework makes these advanced techniques accessible and compatible with the broader ecosystem of tools and utilities in the Rofunc repository.

Sources: `doc/source/lfd/RofuncRL/index.rst`, `doc/source/lfd/RofuncRL/DTrans.md`

---

# Page: Machine Learning Methods

# Machine Learning Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/source/lfd/RofuncRL/AMP.md](doc/source/lfd/RofuncRL/AMP.md)
- [doc/source/lfd/RofuncRL/ASE.md](doc/source/lfd/RofuncRL/ASE.md)
- [doc/source/lfd/RofuncRL/PPO.md](doc/source/lfd/RofuncRL/PPO.md)
- [examples/learning_rl/IsaacGym_RofuncRL/example_DexterousHands_RofuncRL.py](examples/learning_rl/IsaacGym_RofuncRL/example_DexterousHands_RofuncRL.py)
- [examples/learning_rl/README.rst](examples/learning_rl/README.rst)
- [rofunc/config/learning/model_zoo.json](rofunc/config/learning/model_zoo.json)
- [rofunc/config/learning/rl/task/CURIQbSoftHandSynergyGrasp.yaml](rofunc/config/learning/rl/task/CURIQbSoftHandSynergyGrasp.yaml)
- [rofunc/utils/visualab/trajectory.py](rofunc/utils/visualab/trajectory.py)
- [rofunc/utils/visualab/utils.py](rofunc/utils/visualab/utils.py)
- [scripts/utils/gif_cropping.sh](scripts/utils/gif_cropping.sh)
- [scripts/utils/gif_watermark.sh](scripts/utils/gif_watermark.sh)
- [scripts/utils/mp4_to_gif.sh](scripts/utils/mp4_to_gif.sh)
- [scripts/utils/zed_record.sh](scripts/utils/zed_record.sh)
- [scripts/utils/zed_setup.sh](scripts/utils/zed_setup.sh)
- [tests/test_tpgmm.py](tests/test_tpgmm.py)
- [tests/test_tpgmm_bi.py](tests/test_tpgmm_bi.py)
- [tests/test_tpgmr.py](tests/test_tpgmr.py)

</details>



This page documents the machine learning methods available in Rofunc, focusing on trajectory learning approaches such as Task-Parameterized Gaussian Mixture Models (TPGMM), Gaussian Mixture Regression (GMR), and their variants. These methods are particularly useful for Learning from Demonstration (LfD) applications, where robots learn to reproduce tasks from human demonstrations. For information about reinforcement learning methods, see [Reinforcement Learning (RofuncRL)](#2.1).

## Overview of Machine Learning Methods

Rofunc provides several machine learning methods focused on trajectory learning and reproduction, which enable robots to learn from demonstrations and generalize to new situations. These methods are primarily based on probabilistic approaches that model demonstration data and allow for flexible reproduction under varying task conditions.

### Machine Learning Methods Hierarchy

```mermaid
graph TB
    RofuncML["RofuncML"]
    RofuncML --> TPGMM["Task-Parameterized Gaussian Mixture Models (TPGMM)"]
    RofuncML --> GMR["Gaussian Mixture Regression (GMR)"]
    
    TPGMM --> BasicTPGMM["TPGMM - Unimanual"]
    TPGMM --> TPGMMBi["TPGMMBi - Bimanual"]
    TPGMM --> TPGMM_RPCtrl["TPGMM_RPCtrl - Relative Position Control"]
    
    GMR --> BasicGMR["GMR - Unimanual"]
    GMR --> TPGMR["TPGMR - Task-Parameterized GMR"]
```

Sources: [tests/test_tpgmm.py](), [tests/test_tpgmr.py](), [tests/test_tpgmm_bi.py]()

## Task-Parameterized Gaussian Mixture Models (TPGMM)

Task-Parameterized Gaussian Mixture Models (TPGMM) are probabilistic models used for encoding demonstration data in a way that allows for adaptation to different task parameters. In Rofunc, TPGMM is used to learn and reproduce trajectories for robot manipulation tasks.

### Basic TPGMM (Unimanual)

The basic TPGMM approach is used for learning trajectories for a single arm (unimanual tasks). It takes demonstration data and associated task parameters (like start and end positions) and builds a model that can reproduce trajectories for the same or new task parameters.

#### Example workflow:

```mermaid
sequenceDiagram
    participant User
    participant DataGen as "Data Generator"
    participant TPGMM as "RofuncML.TPGMM"
    participant Visual as "Visualab.trajectory"
    
    User->>DataGen: Generate demonstration data
    DataGen->>User: Return demonstrations (demos_x)
    User->>User: Extract task parameters (start/end points)
    User->>TPGMM: Initialize with demos_x and task_params
    User->>TPGMM: Call fit() method
    TPGMM->>User: Return fitted model
    User->>TPGMM: Call reproduce() with model
    TPGMM->>User: Return reproduced trajectory
    User->>Visual: Visualize original and reproduced trajectories
```

#### Basic Usage Example:

```python
# Generate or load demonstration data
demos_x = rf.data_generator.multi_bezier_demos(demo_points)

# Define task parameters (start and end points)
start_points = [demos_x[i][0] for i in range(len(demos_x))]
end_points = [demos_x[i][-1] for i in range(len(demos_x))]
task_params = {'frame_origins': [start_points, end_points], 
               'frame_names': ['start', 'end']}

# Create TPGMM instance and fit model
tpgmm = rf.RofuncML.TPGMM(demos_x, task_params, plot=True)
model = tpgmm.fit()

# Reproduce trajectory
traj, _ = tpgmm.reproduce(model, show_demo_idx=2)
```

Sources: [tests/test_tpgmm.py:6-20]()

### TPGMMBi (Bimanual)

TPGMMBi extends the basic TPGMM to handle bimanual tasks, where trajectories for both left and right arms need to be learned and reproduced. It takes demonstration data for both arms and associated task parameters.

#### Example Usage:

```python
# Generate or load demonstration data for both arms
demos_left_x = rf.data_generator.multi_bezier_demos(left_demo_points) 
demos_right_x = rf.data_generator.multi_bezier_demos(right_demo_points)

# Define task parameters for both arms
start_points_l = [demos_left_x[i][0] for i in range(len(demos_left_x))]
end_points_l = [demos_left_x[i][-1] for i in range(len(demos_left_x))]
start_points_r = [demos_right_x[i][0] for i in range(len(demos_right_x))]
end_points_r = [demos_right_x[i][-1] for i in range(len(demos_right_x))]

task_params = {
    'left': {'frame_origins': [start_points_l, end_points_l], 
             'frame_names': ['start', 'end']},
    'right': {'frame_origins': [start_points_r, end_points_r], 
              'frame_names': ['start', 'end']}
}

# Create TPGMMBi instance and fit models
tpgmm_bi = rf.RofuncML.TPGMMBi(demos_left_x, demos_right_x, task_params, plot=True)
model_l, model_r = tpgmm_bi.fit()

# Reproduce trajectories for both arms
traj_l, traj_r, _, _ = tpgmm_bi.reproduce([model_l, model_r], show_demo_idx=2)
```

Sources: [tests/test_tpgmm.py:22-42]()

### TPGMM_RPCtrl (Relative Position Control)

TPGMM_RPCtrl is an extension of TPGMMBi that adds relative position control between the two arms. This is particularly useful for bimanual coordination tasks where the relative position between the arms is important.

#### Example Usage:

```python
# Generate or load demonstration data for both arms
demos_left_x = rf.data_generator.multi_bezier_demos(left_demo_points)
demos_right_x = rf.data_generator.multi_bezier_demos(right_demo_points)

# Define task parameters for both arms (similar to TPGMMBi)
# ...

# Create TPGMM_RPCtrl instance and fit models
tpgmm_rpctrl = rf.RofuncML.TPGMM_RPCtrl(demos_left_x, demos_right_x, task_params, plot=True)
model_l, model_r, model_c = tpgmm_rpctrl.fit()

# Reproduce trajectories with relative position control
tpgmm_rpctrl.reproduce([model_l, model_r, model_c], show_demo_idx=2)
```

Sources: [tests/test_tpgmm_bi.py:8-30](), [tests/test_tpgmm_bi.py:32-60]()

## Gaussian Mixture Regression (GMR)

Gaussian Mixture Regression (GMR) is a technique used for trajectory retrieval and generalization. It complements the Gaussian Mixture Models by providing a way to recover a desired output (e.g., positions) from an input (e.g., time). In Rofunc, GMR is often used in conjunction with TPGMM for trajectory generation.

### Task-Parameterized GMR (TPGMR)

TPGMR extends GMR to handle task parameters, similar to how TPGMM extends GMM. It allows for the generation of trajectories that adapt to specific task parameters.

#### Example Usage:

```python
# Generate or load demonstration data
demos_x = rf.data_generator.multi_bezier_demos(demo_points)

# Define task parameters (start and end points)
start_points = [demos_x[i][0] for i in range(len(demos_x))]
end_points = [demos_x[i][-1] for i in range(len(demos_x))]
task_params = {'frame_origins': [start_points, end_points], 
               'frame_names': ['start', 'end']}

# Create TPGMR instance and fit model
tpgmr = rf.RofuncML.TPGMR(demos_x, task_params, plot=True)
model = tpgmr.fit()

# Reproduce trajectory
traj, _ = tpgmr.reproduce(model, show_demo_idx=2)
```

Sources: [tests/test_tpgmr.py:6-18]()

## Integration with Rofunc Framework

The machine learning methods in Rofunc are designed to be integrated seamlessly with the rest of the framework, from data collection to trajectory execution on robots.

### Integration Workflow

```mermaid
graph TD
    DataCollection["Data Collection"] --> DataProcessing["Data Processing"]
    DataProcessing --> MLModels["RofuncML Models"]
    MLModels --> Reproduction["Trajectory Reproduction"]
    Reproduction --> PlanningControl["Planning and Control"]
    PlanningControl --> Execution["Robot Execution"]
    
    XsensDevice["Xsens Motion Capture"] --> DataCollection
    OptiTrackDevice["OptiTrack Motion Capture"] --> DataCollection
    ZEDDevice["ZED Cameras"] --> DataCollection
    
    Datalab["rf.datalab"] --> DataProcessing
    
    TPGMM["rf.RofuncML.TPGMM"] --> MLModels
    TPGMMBi["rf.RofuncML.TPGMMBi"] --> MLModels
    TPGMM_RPCtrl["rf.RofuncML.TPGMM_RPCtrl"] --> MLModels
    TPGMR["rf.RofuncML.TPGMR"] --> MLModels
    
    Visualab["rf.visualab.trajectory"] --> Reproduction
    
    LQT["rf.planning_control.LQT"] --> PlanningControl
    LQR["rf.planning_control.LQR"] --> PlanningControl
    
    Simulator["rf.simulator"] --> Execution
    RealRobots["Real Robot Hardware"] --> Execution
```

Sources: [README.md:30-36]()

## Visualization Tools

Rofunc provides visualization tools for displaying and analyzing trajectories, which are particularly useful when working with the machine learning methods.

### Trajectory Visualization

The `visualab.trajectory` module offers functions for plotting 2D and 3D trajectories, with support for displaying the original demonstration data alongside the reproduced trajectories.

#### Key Visualization Functions:

- `traj_plot2d`: Plot multiple 2D trajectories
- `traj_plot3d`: Plot multiple 3D trajectories (with optional orientation)
- `traj_plot`: General-purpose trajectory plotting function that can handle both 2D and 3D data

#### Example Usage:

```python
# Plot 2D trajectories
fig = rf.visualab.traj_plot2d([demo_traj, reproduced_traj], legend='Trajectory Comparison')
plt.show()

# Plot 3D trajectories
fig = rf.visualab.traj_plot3d([demo_traj, reproduced_traj], legend='Trajectory Comparison', ori=True)
plt.show()
```

Sources: [rofunc/utils/visualab/trajectory.py:30-193]()

## Data Processing Utilities

Rofunc includes utilities for processing and transforming trajectory data, which are essential for preparing demonstrations for the machine learning methods.

### Key Data Processing Components:

- **Coordinate transformations**: Convert between different coordinate frames
- **Data generation utilities**: Create synthetic demonstration data (e.g., Bezier curves)
- **Data visualization**: Plot and analyze demonstration data

These utilities facilitate the workflow from raw demonstration data to trained machine learning models.

Sources: [rofunc/utils/visualab/utils.py:28-276]()

## Example Applications

The machine learning methods in Rofunc can be applied to various robot learning tasks:

1. **Single-arm manipulation**: Learning and reproducing single-arm reaching or manipulation trajectories
2. **Dual-arm coordination**: Learning coordinated movements for bimanual tasks
3. **Variable task parameters**: Adapting learned trajectories to new starting or ending positions
4. **Temporal synchronization**: Coordinating multiple trajectory parts with proper timing

### Common Workflow

1. **Collect demonstrations**: Record human demonstrations using motion capture systems
2. **Process data**: Clean and prepare the demonstration data
3. **Learn model**: Train a TPGMM, TPGMR, or other model on the data
4. **Generate trajectories**: Use the model to generate trajectories for new task conditions
5. **Execute on robot**: Transfer the generated trajectories to a robot for execution

This workflow enables efficient learning from demonstration for robotic applications, with the flexibility to adapt to different task conditions.

## Summary

Rofunc provides a comprehensive set of machine learning methods for robot learning from demonstration, centered around Task-Parameterized Gaussian Mixture Models (TPGMM) and Gaussian Mixture Regression (GMR). These methods support both unimanual and bimanual tasks, with options for relative position control and task parameterization. The integration with the rest of the Rofunc framework enables a complete workflow from demonstration data collection to trajectory execution on robots.

---

# Page: Simulation

# Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/simulator/example_LLM_robotics.py](examples/simulator/example_LLM_robotics.py)
- [examples/simulator/example_humanoid_track_traj.py](examples/simulator/example_humanoid_track_traj.py)
- [examples/simulator/example_robot_play.py](examples/simulator/example_robot_play.py)
- [examples/simulator/example_walker_track_traj.py](examples/simulator/example_walker_track_traj.py)
- [rofunc/config/simulator/Bruce.yaml](rofunc/config/simulator/Bruce.yaml)
- [rofunc/config/simulator/CURI.yaml](rofunc/config/simulator/CURI.yaml)
- [rofunc/config/simulator/CURI_LLM.yaml](rofunc/config/simulator/CURI_LLM.yaml)
- [rofunc/config/simulator/Humanoid.yaml](rofunc/config/simulator/Humanoid.yaml)
- [rofunc/config/simulator/QbSoftHand.yaml](rofunc/config/simulator/QbSoftHand.yaml)
- [rofunc/config/simulator/UnitreeH1.yaml](rofunc/config/simulator/UnitreeH1.yaml)
- [rofunc/config/simulator/Walker.yaml](rofunc/config/simulator/Walker.yaml)
- [rofunc/config/simulator/ZJUHumanoid.yaml](rofunc/config/simulator/ZJUHumanoid.yaml)
- [rofunc/simulator/__init__.py](rofunc/simulator/__init__.py)
- [rofunc/simulator/base_sim.py](rofunc/simulator/base_sim.py)
- [rofunc/simulator/curi_sim.py](rofunc/simulator/curi_sim.py)
- [rofunc/simulator/gluon_sim.py](rofunc/simulator/gluon_sim.py)
- [rofunc/simulator/humanoid_sim.py](rofunc/simulator/humanoid_sim.py)
- [rofunc/simulator/multirobot_sim.py](rofunc/simulator/multirobot_sim.py)
- [rofunc/simulator/qbsofthand_sim.py](rofunc/simulator/qbsofthand_sim.py)
- [rofunc/simulator/walker_sim.py](rofunc/simulator/walker_sim.py)
- [rofunc/utils/datalab/poselib/robot_utils/CURI/generate_curi_tpose.py](rofunc/utils/datalab/poselib/robot_utils/CURI/generate_curi_tpose.py)
- [rofunc/utils/datalab/poselib/robot_utils/CURI/optitrack_fbx_to_curi_npy.py](rofunc/utils/datalab/poselib/robot_utils/CURI/optitrack_fbx_to_curi_npy.py)

</details>



The Simulation system in Rofunc provides a framework for creating and running physics-based robot simulations using the Isaac Gym backend. It enables users to create simulated environments where robots can be controlled, trajectories can be executed, and various physical interactions can be simulated. The system serves as a foundation for robot learning algorithms, allowing them to interact with realistic physics simulations for training and evaluation.

## Architecture Overview

The Simulation system is built around a hierarchical architecture with base simulation classes that are extended by robot-specific implementations:

```mermaid
graph TD
    subgraph "Core Components"
        BaseSim["PlaygroundSim"]
        RobotSim["RobotSim"]
        Config["Configuration (YAML)"]
    end

    subgraph "Robot Implementations"
        CURISim["CURISim"]
        HumanoidSim["HumanoidSim"]
        WalkerSim["WalkerSim"]
        QbSoftHandSim["QbSoftHandSim"]
        GluonSim["GluonSim"]
        FrankaSim["FrankaSim"]
        MultiRobotSim["MultiRobotSim"]
    end

    subgraph "Simulation Features"
        TrajExec["Trajectory Execution"]
        Interference["Interference Simulation"]
        Retargeting["Motion Retargeting"]
        CollisionDetection["Collision Detection"]
        Visualization["Visualization"]
    end

    BaseSim --> RobotSim
    RobotSim --> CURISim
    RobotSim --> HumanoidSim
    RobotSim --> WalkerSim
    RobotSim --> QbSoftHandSim
    RobotSim --> GluonSim
    RobotSim --> FrankaSim
    
    Config --> BaseSim
    
    CURISim --> TrajExec
    CURISim --> Interference
    CURISim --> Visualization
    
    HumanoidSim --> TrajExec
    HumanoidSim --> Retargeting
    
    IsaacGym["Isaac Gym API"] --> BaseSim
```

Sources: [rofunc/simulator/base_sim.py:29-139](), [rofunc/simulator/base_sim.py:140-690](), [rofunc/simulator/__init__.py:1-12]()

## Core Simulation Classes

The simulation system is built on two fundamental classes:

### PlaygroundSim

`PlaygroundSim` sets up the basic simulation environment using Isaac Gym:

```mermaid
graph TD
    subgraph "PlaygroundSim Methods"
        init_sim["init_sim()"]
        init_viewer["init_viewer()"]
        init_plane["init_plane()"]
        init_terrain["init_terrain()"]
        init_light["init_light()"]
    end
    
    subgraph "Isaac Gym Components"
        gym["gym (Isaac Gym Instance)"]
        sim["sim (Simulation Instance)"]
        sim_params["sim_params (Physics Properties)"]
        viewer["viewer (Visualization)"]
    end
    
    init_sim --> gym
    init_sim --> sim
    init_sim --> sim_params
    init_viewer --> viewer
    init_terrain --> sim
    init_light --> sim
```

`PlaygroundSim` handles:
- Initializing the Isaac Gym environment
- Configuring simulation parameters (gravity, time step, etc.)
- Setting up the viewer for visualization
- Creating terrain and lighting

Sources: [rofunc/simulator/base_sim.py:29-139]()

### RobotSim

`RobotSim` extends `PlaygroundSim` to provide robot-specific functionality:

```mermaid
graph TD
    subgraph "RobotSim Methods"
        create_env["create_env()"]
        setup_robot_dof_prop["setup_robot_dof_prop()"]
        run_traj_multi_rigid_bodies["run_traj_multi_rigid_bodies()"]
        _setup_attractors["_setup_attractors()"]
        _init_attractor["_init_attractor()"]
        update_robot["update_robot()"]
        add_object["add_object()"]
        add_table["add_table()"]
        show["show()"]
        get_robot_state["get_robot_state()"]
    end
    
    subgraph "Robot Components"
        robot_asset["robot_asset"]
        robot_handles["robot_handles"]
        envs["environments"]
        attractors["attractors"]
        objects["objects"]
    end
    
    create_env --> robot_asset
    create_env --> robot_handles
    create_env --> envs
    setup_robot_dof_prop --> robot_handles
    _init_attractor --> attractors
    _setup_attractors --> _init_attractor
    run_traj_multi_rigid_bodies --> _setup_attractors
    update_robot --> attractors
    add_object --> objects
```

`RobotSim` handles:
- Loading robot assets from URDF/MJCF files
- Creating environments with robot instances
- Setting up robot DOF properties
- Executing trajectories with attractors
- Adding objects for manipulation
- Monitoring and reporting robot states

Sources: [rofunc/simulator/base_sim.py:140-690]()

## Robot-Specific Simulators

The framework provides several specialized robot simulators that extend the base `RobotSim` class:

### CURISim

`CURISim` is designed for the CURI robot with dual arms and mobile base:

```mermaid
graph TD
    subgraph "CURISim Specific Features"
        setup_robot_dof_prop["setup_robot_dof_prop()"]
        add_head_embedded_camera["add_head_embedded_camera()"]
        control_ik["control_ik()"]
        control_osc["control_osc()"]
        run_with_interference["run_traj_multi_rigid_bodies_with_interference()"]
        run_with_text_commands["run_with_text_commands()"]
    end
    
    subgraph "CURI Components"
        left_arm["left_arm_dof_indices"]
        right_arm["right_arm_dof_indices"]
        wheels["summit_wheel_dof_indices"]
        torso["torso_dof_indices"]
        grippers["gripper_dof_indices"]
        softhand["softhand_dof_indices"]
    end
    
    setup_robot_dof_prop --> left_arm
    setup_robot_dof_prop --> right_arm
    setup_robot_dof_prop --> wheels
    setup_robot_dof_prop --> torso
    setup_robot_dof_prop --> grippers
    setup_robot_dof_prop --> softhand
    
    control_ik --> "Inverse Kinematics"
    control_osc --> "Operational Space Control"
    run_with_interference --> "External Force Testing"
    run_with_text_commands --> "Interactive Control"
```

Key features:
- Specialized DOF properties for different robot parts
- Support for both inverse kinematics and operational space control
- Interference simulation for robustness testing
- Head-embedded camera for visual observation
- Text command interface for interactive control

Sources: [rofunc/simulator/curi_sim.py:38-568](), [rofunc/config/simulator/CURI.yaml:1-73]()

### HumanoidSim

`HumanoidSim` provides simulation for humanoid robots:

```mermaid
graph TD
    subgraph "HumanoidSim Features"
        setup_robot_dof_prop["setup_robot_dof_prop()"]
        _get_humanoid_info["_get_humanoid_info()"]
        set_colors_for_parts["set_colors_for_parts()"]
        run_traj["run_traj()"]
    end
    
    subgraph "Humanoid Components"
        body_parts["body parts (hands, upper_body, lower_body)"]
        rb_dict["rigid body dictionary"]
        tpose["T-pose configuration"]
    end
    
    _get_humanoid_info --> rb_dict
    set_colors_for_parts --> body_parts
    run_traj --> "Motion Execution"
```

Key features:
- Full-body motion control
- Custom visualization with different colors for body parts
- Motion retargeting from human motion capture data
- Support for different humanoid models (HOTU, ZJU)

Sources: [rofunc/simulator/humanoid_sim.py:23-122](), [rofunc/config/simulator/Humanoid.yaml:1-72](), [rofunc/config/simulator/ZJUHumanoid.yaml:1-72]()

### WalkerSim

`WalkerSim` provides simulation for Walker robots:

```mermaid
graph TD
    subgraph "WalkerSim Features"
        update_robot["update_robot()"]
        run_traj["run_traj()"]
        show["show()"]
    end
    
    run_traj --> "Trajectory Execution"
    update_robot --> "Pose Updates"
    show --> "Visualization"
```

Key features:
- Simplified control for walker robots
- Trajectory execution for limbs
- Visual observation capabilities

Sources: [rofunc/simulator/walker_sim.py:21-79](), [rofunc/config/simulator/Walker.yaml:1-64]()

## Configuration System

Simulation environments are configured using YAML files:

```mermaid
graph TD
    subgraph "Configuration System"
        YAMLFiles["YAML Config Files"]
        get_sim_config["get_sim_config()"]
        SimulatorInstance["Simulator Instance"]
    end
    
    subgraph "Configuration Sections"
        PhysicsEngine["physics_engine: 'physx'/'flex'"]
        Environment["env: numEnvs, envSpacing, etc."]
        RobotAsset["asset: assetFile, init_pose, etc."]
        ObjectAsset["object_asset: object definitions"]
        SimParams["sim: dt, gravity, physx settings"]
    end
    
    YAMLFiles --> get_sim_config
    get_sim_config --> SimulatorInstance
    YAMLFiles --> PhysicsEngine
    YAMLFiles --> Environment
    YAMLFiles --> RobotAsset
    YAMLFiles --> ObjectAsset
    YAMLFiles --> SimParams
```

Key configuration files:
- `CURI.yaml` - Configuration for CURI robot simulation
- `Humanoid.yaml` - Configuration for humanoid robot simulation
- `Walker.yaml` - Configuration for walker robot simulation
- `ZJUHumanoid.yaml` - Configuration for ZJU humanoid robot
- `UnitreeH1.yaml` - Configuration for Unitree H1 robot

Each configuration file includes:
- Physics engine selection (PhysX or Flex)
- Device settings (CUDA, graphics)
- Environment parameters (number of environments, spacing)
- Robot asset information (file paths, initial poses)
- Object and table properties
- Simulation parameters (time step, gravity, collision settings)

Sources: [rofunc/config/simulator/CURI.yaml:1-73](), [rofunc/config/simulator/Humanoid.yaml:1-72](), [rofunc/config/simulator/Walker.yaml:1-64](), [rofunc/config/simulator/ZJUHumanoid.yaml:1-72](), [rofunc/config/simulator/UnitreeH1.yaml:1-69]()

## Trajectory Execution

The simulation system provides a robust framework for executing trajectories:

```mermaid
graph TD
    subgraph "Trajectory Execution"
        run_traj_multi_rigid_bodies["run_traj_multi_rigid_bodies()"]
        _setup_attractors["_setup_attractors()"]
        _init_attractor["_init_attractor()"]
        update_robot["update_robot()"]
    end
    
    subgraph "Components"
        traj["trajectory data"]
        attr_rbs["attracted rigid bodies"]
        attr_types["attractor types"]
        attractor_handles["attractor handles"]
        geometry["visualization geometry"]
    end
    
    traj --> run_traj_multi_rigid_bodies
    attr_rbs --> run_traj_multi_rigid_bodies
    attr_types --> run_traj_multi_rigid_bodies
    run_traj_multi_rigid_bodies --> _setup_attractors
    _setup_attractors --> _init_attractor
    _init_attractor --> attractor_handles
    _init_attractor --> geometry
    update_robot --> attractor_handles
```

Key methods:
- `_init_attractor()` - Creates an attractor for a specific rigid body
- `_setup_attractors()` - Sets up attractors for multiple rigid bodies
- `update_robot()` - Updates robot pose based on the trajectory
- `run_traj_multi_rigid_bodies()` - Main method for running trajectories

Key capabilities:
- Precise control of multiple rigid bodies simultaneously
- Support for different attractor types (position, rotation, or both)
- Visualization of trajectory paths with axes and spheres
- Object manipulation during trajectory execution

Sources: [rofunc/simulator/base_sim.py:318-373](), [rofunc/simulator/base_sim.py:649-672](), [rofunc/simulator/base_sim.py:692-768]()

## Interference Simulation

The system allows testing robot robustness by applying external forces:

```mermaid
graph TD
    subgraph "Interference Simulation"
        run_with_interference["run_traj_multi_rigid_bodies_with_interference()"]
        apply_forces["apply_rigid_body_force_tensors()"]
        apply_efforts["apply_actor_dof_efforts()"]
        monitor_response["get_robot_state()"]
    end
    
    subgraph "Interference Modes"
        actor_dof_efforts["actor_dof_efforts"]
        body_forces["body_forces"]
        body_force_at_pos["body_force_at_pos"]
    end
    
    run_with_interference --> apply_forces
    run_with_interference --> apply_efforts
    run_with_interference --> monitor_response
    
    actor_dof_efforts --> apply_efforts
    body_forces --> apply_forces
```

Key capabilities:
- Applying controlled forces to specific robot bodies
- Applying torques to specific joints
- Different interference modes (DOF efforts, body forces)
- Monitoring and recording robot responses to interferences

Sources: [rofunc/simulator/curi_sim.py:270-364](), [rofunc/simulator/gluon_sim.py:81-168]()

## Motion Capture Integration

The simulation system integrates with motion capture data:

```mermaid
graph TD
    subgraph "Motion Capture Integration"
        motion_from_fbx["motion_from_fbx()"]
        motion_retargeting["motion_retargeting()"]
        _run_sim["_run_sim()"]
    end
    
    subgraph "Motion Components"
        fbx_file["OptiTrack FBX file"]
        skeleton_motion["SkeletonMotion"]
        retarget_config["retargeting configuration"]
        target_motion["retargeted motion"]
        dof_states["robot DOF states"]
    end
    
    fbx_file --> motion_from_fbx
    motion_from_fbx --> skeleton_motion
    skeleton_motion --> motion_retargeting
    retarget_config --> motion_retargeting
    motion_retargeting --> target_motion
    target_motion --> _run_sim
    _run_sim --> dof_states
```

Key features:
- Importing motion capture data from OptiTrack and Xsens
- Converting to SkeletonMotion format
- Retargeting motion to different robot skeletons
- Executing retargeted motion in simulation

Sources: [rofunc/utils/datalab/poselib/robot_utils/CURI/optitrack_fbx_to_curi_npy.py:36-190]()

## Usage Examples

Here's a basic example of how to use the simulation system to execute a trajectory:

```python
import numpy as np
import rofunc as rf

# Load trajectories
traj_l = np.load('path/to/trajectory_left.npy')
traj_r = np.load('path/to/trajectory_right.npy')

# Initialize simulator
args = rf.config.get_sim_config("Walker")
walker_sim = rf.sim.WalkerSim(args)

# Execute trajectory
walker_sim.run_traj(
    traj=[traj_r, traj_l],
    attracted_rigid_bodies=["left_limb_l7", "right_limb_l7"],
    update_freq=0.001
)
```

For more complex interactions, such as LLM-controlled robotics:

```python
import rofunc as rf

# Load configuration for CURI robot
args = rf.config.get_sim_config("CURI_LLM")
curi_sim = rf.sim.CURISim(args)

# Run interactive text command mode
curi_sim.run_with_text_commands()
```

Sources: [examples/simulator/example_walker_track_traj.py:1-28](), [examples/simulator/example_LLM_robotics.py:1-24]()

## Integration with Other Rofunc Systems

The Simulation system integrates with other components in the Rofunc framework:

```mermaid
graph TD
    subgraph "Rofunc Systems"
        Simulation["Simulation"]
        Learning["Learning (RL/IL)"]
        DataCollection["Data Collection"]
        Planning["Planning & Control"]
    end
    
    DataCollection -->|"Motion Capture Data"| Simulation
    Learning -->|"Training Environments"| Simulation
    Simulation -->|"Physics-based Evaluation"| Learning
    Simulation -->|"Trajectory Execution"| Planning
```

Key integrations:
- Reinforcement learning algorithms use simulation for training and evaluation
- Motion capture data is processed and retargeted to simulated robots
- Imitation learning can utilize demonstrations recorded in simulation
- Planning algorithms can test trajectories in physics-based simulation

Sources: [rofunc/simulator/__init__.py:1-12]()

---

# Page: Simulator Framework

# Simulator Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/simulator/example_LLM_robotics.py](examples/simulator/example_LLM_robotics.py)
- [examples/simulator/example_humanoid_track_traj.py](examples/simulator/example_humanoid_track_traj.py)
- [examples/simulator/example_robot_play.py](examples/simulator/example_robot_play.py)
- [examples/simulator/example_walker_track_traj.py](examples/simulator/example_walker_track_traj.py)
- [rofunc/config/simulator/Bruce.yaml](rofunc/config/simulator/Bruce.yaml)
- [rofunc/config/simulator/CURI.yaml](rofunc/config/simulator/CURI.yaml)
- [rofunc/config/simulator/CURI_LLM.yaml](rofunc/config/simulator/CURI_LLM.yaml)
- [rofunc/config/simulator/Humanoid.yaml](rofunc/config/simulator/Humanoid.yaml)
- [rofunc/config/simulator/QbSoftHand.yaml](rofunc/config/simulator/QbSoftHand.yaml)
- [rofunc/config/simulator/UnitreeH1.yaml](rofunc/config/simulator/UnitreeH1.yaml)
- [rofunc/config/simulator/Walker.yaml](rofunc/config/simulator/Walker.yaml)
- [rofunc/config/simulator/ZJUHumanoid.yaml](rofunc/config/simulator/ZJUHumanoid.yaml)
- [rofunc/simulator/__init__.py](rofunc/simulator/__init__.py)
- [rofunc/simulator/base_sim.py](rofunc/simulator/base_sim.py)
- [rofunc/simulator/curi_sim.py](rofunc/simulator/curi_sim.py)
- [rofunc/simulator/gluon_sim.py](rofunc/simulator/gluon_sim.py)
- [rofunc/simulator/humanoid_sim.py](rofunc/simulator/humanoid_sim.py)
- [rofunc/simulator/multirobot_sim.py](rofunc/simulator/multirobot_sim.py)
- [rofunc/simulator/qbsofthand_sim.py](rofunc/simulator/qbsofthand_sim.py)
- [rofunc/simulator/walker_sim.py](rofunc/simulator/walker_sim.py)
- [rofunc/utils/datalab/poselib/robot_utils/CURI/generate_curi_tpose.py](rofunc/utils/datalab/poselib/robot_utils/CURI/generate_curi_tpose.py)
- [rofunc/utils/datalab/poselib/robot_utils/CURI/optitrack_fbx_to_curi_npy.py](rofunc/utils/datalab/poselib/robot_utils/CURI/optitrack_fbx_to_curi_npy.py)

</details>



The Simulator Framework provides the core infrastructure for simulating robots and their environments within Rofunc. Built on top of Isaac Gym, it offers a flexible foundation for robot simulation, supporting various robot models, trajectory execution, and interaction with virtual environments.

## Purpose and Components

This document covers the base simulation architecture, configuration options, and key functionality of the Simulator Framework. For information on specific robot implementations, see [Robot Simulators](#3.2).

```mermaid
graph TD
    subgraph "Simulator Framework"
        PlaygroundSim["PlaygroundSim"]
        RobotSim["RobotSim"]
        
        PlaygroundSim -->|extends| RobotSim
    end
    
    subgraph "Specific Robot Simulators"
        CURISim["CURISim"]
        HumanoidSim["HumanoidSim"]
        WalkerSim["WalkerSim"]
        OtherSims["Other Simulators"]
        
        RobotSim -->|extends| CURISim
        RobotSim -->|extends| HumanoidSim
        RobotSim -->|extends| WalkerSim
        RobotSim -->|extends| OtherSims
    end
    
    subgraph "Configuration"
        YAMLConfigs["YAML Configuration Files"]
    end
    
    YAMLConfigs -->|configures| PlaygroundSim
    YAMLConfigs -->|configures| RobotSim
```

Sources: [rofunc/simulator/__init__.py](), [rofunc/simulator/base_sim.py:29-648]()

## Core Architecture

The Simulator Framework is built around two primary classes:

1. **PlaygroundSim**: Initializes the fundamental simulation environment
2. **RobotSim**: Extends PlaygroundSim to add robot-specific capabilities

### PlaygroundSim Class

`PlaygroundSim` establishes the simulation environment by:

- Initializing Isaac Gym
- Configuring simulation parameters
- Setting up the viewer
- Creating the ground plane or terrain
- Configuring lighting

```mermaid
graph LR
    subgraph "PlaygroundSim"
        init_sim["init_sim()"]
        init_viewer["init_viewer()"]
        init_terrain["init_terrain()"]
        init_light["init_light()"]
        
        init_sim -->|creates| gym[["gym (Isaac Gym instance)"]]
        init_sim -->|creates| sim[["sim (Simulation instance)"]]
        init_viewer -->|creates| viewer[["viewer (Visualization)"]]
        init_terrain -->|adds| terrain[["terrain (Ground surface)"]]
        init_light -->|sets| lighting[["lighting"]]
    end
```

Sources: [rofunc/simulator/base_sim.py:29-137]()

### RobotSim Class

`RobotSim` builds upon `PlaygroundSim` and adds robot-specific functionality:

- Loading robot assets
- Creating robot environments
- Configuring robot degrees of freedom (DOF) properties
- Managing robot state
- Running trajectories
- Adding objects and tables
- Handling trajectory execution

```mermaid
graph TB
    subgraph "RobotSim"
        create_env["create_env()"]
        setup_robot_dof_prop["setup_robot_dof_prop()"]
        run_traj_methods["run_traj_multi_rigid_bodies()"]
        monitor_methods["monitor_methods"]
        add_methods["add_methods"]
        
        create_env -->|creates| envs[["envs (Simulation environments)"]]
        create_env -->|creates| robot_handles[["robot_handles (Robot instances)"]]
        setup_robot_dof_prop -->|configures| robot_dofs[["robot DOFs"]]
        
        subgraph "monitor_methods"
            monitor_rigid_body_states
            monitor_actor_root_states
            monitor_dof_states
            monitor_robot_jacobian
            monitor_robot_mass_matrix
        end
        
        subgraph "add_methods"
            add_object
            add_table
            add_marker
            add_body_attached_camera
        end
    end
```

Sources: [rofunc/simulator/base_sim.py:140-648]()

## Configuration System

The Simulator Framework uses YAML files for configuration. These files define physics engine settings, robot properties, environment parameters, and simulation characteristics.

### Configuration Structure

```
name: <Robot Name>                # Name of the robot
physics_engine: 'physx'           # 'physx' or 'flex'
graphics_device_id: 0             # Graphics device ID
sim_device: 'cuda:0'              # Simulation device

env:                              # Environment settings
  numEnvs: 16                     # Number of environments
  envSpacing: 1.5                 # Spacing between environments
  numEnvPerRow: 1                 # Number of environments per row
  controller_type: "ik"           # "ik" or "osc"
  collision_mode: -1              # Collision filter mode
  
  asset:                          # Robot asset settings
    robot_name: "ROBOT"           # Robot name
    assetRoot: ""                 # Asset root directory
    assetFile: "path/to/file"     # Asset file path
    init_pose: [x,y,z,qx,qy,qz,qw] # Initial pose
    fix_base_link: true           # Whether to fix the base link
    
sim:                              # Simulation settings
  dt: 0.0166                      # Time step
  substeps: 1                     # Physics substeps
  up_axis: "Z"                    # Up axis ("Y" or "Z")
  gravity: [0, 0, -9.81]          # Gravity vector
  physx:                          # PhysX settings
    # Various PhysX parameters
```

Sources: [rofunc/config/simulator/CURI.yaml](), [rofunc/config/simulator/Humanoid.yaml](), [rofunc/config/simulator/Walker.yaml]()

## Loading and Initializing Simulators

To create a simulator, you first load a configuration and then initialize the appropriate simulator class:

```python
import rofunc as rf

# Load configuration
args = rf.config.get_sim_config("CURI")  # Load CURI robot configuration

# Create simulator instance
sim = rf.sim.CURISim(args)  # Initialize CURI simulator

# Visualize the robot
sim.show()  # Show interactive viewer
```

Sources: [examples/simulator/example_robot_play.py]()

## Key Features

### Trajectory Execution

The framework provides robust trajectory execution capabilities through attractors:

```mermaid
graph TD
    subgraph "Trajectory Execution Components"
        setup["_setup_attractors()"]
        init["_init_attractor()"]
        update["update_robot()"]
        run["run_traj_multi_rigid_bodies()"]
        
        setup -->|creates| attractors[["attractors"]]
        init -->|initializes| attractor_handles[["attractor_handles"]]
        update -->|updates| attractor_target[["attractor_target"]]
        run -->|uses| setup
        run -->|uses| update
    end
```

Key trajectory execution methods:

1. `run_traj_multi_rigid_bodies`: Executes trajectories on multiple rigid bodies
   - Supports multiple robot parts tracking different trajectories
   - Can track root state (position/orientation)
   - Provides visualization of target positions

2. `run_traj`: Robot-specific implementation that calls `run_traj_multi_rigid_bodies`

3. `run_traj_multi_rigid_bodies_with_interference`: Executes trajectories while applying external forces

Sources: [rofunc/simulator/base_sim.py:318-373](), [rofunc/simulator/base_sim.py:692-734]()

### Object Management

The simulator can add and manage various objects in the environment:

- `add_object`: Adds objects to the environment
- `add_table`: Adds a table to the environment
- `add_marker`: Adds marker objects
- `update_object`: Updates object poses

Sources: [rofunc/simulator/base_sim.py:399-458](), [rofunc/simulator/base_sim.py:673-690]()

### State Monitoring

The simulator provides methods for monitoring various aspects of the robot state:

- `monitor_rigid_body_states`: Monitors rigid body states
- `monitor_actor_root_states`: Monitors actor root states
- `monitor_dof_states`: Monitors DOF states
- `monitor_robot_jacobian`: Monitors robot Jacobian
- `monitor_robot_mass_matrix`: Monitors robot mass matrix

Sources: [rofunc/simulator/base_sim.py:501-530]()

### Robot State Retrieval

The `get_robot_state` method allows retrieving different aspects of the robot state:

- `dof_force`: Joint forces
- `dof_state`: Joint positions, velocities, and forces
- `dof_pose_vel`: Joint positions and velocities
- `dof_pose`: Joint positions
- `dof_vel`: Joint velocities

Sources: [rofunc/simulator/base_sim.py:607-647]()

## Robot-Specific Extensions

The base `RobotSim` class is extended by robot-specific simulators that implement specialized behavior:

### CURISim

Extends `RobotSim` with CURI robot-specific functionality:
- IK and OSC controllers
- Arm DOF configuration
- Gripper control
- Head camera implementation

Sources: [rofunc/simulator/curi_sim.py:38-467]()

### HumanoidSim

Extends `RobotSim` with humanoid-specific functionality:
- Body part color coding
- Humanoid DOF configuration

Sources: [rofunc/simulator/humanoid_sim.py:23-121]()

### WalkerSim

Extends `RobotSim` with walker robot-specific functionality.

Sources: [rofunc/simulator/walker_sim.py:21-79]()

### QbSoftHandSim

Extends `RobotSim` with QbSoftHand-specific functionality.

Sources: [rofunc/simulator/qbsofthand_sim.py:21-126]()

## Example Usage

### Basic Visualization

```python
import rofunc as rf

# Load configuration
args = rf.config.get_sim_config("CURI")

# Create simulator
sim = rf.sim.CURISim(args)

# Show the robot with visual observation
sim.show(visual_obs_flag=True)
```

### Trajectory Execution

```python
import numpy as np
import rofunc as rf

# Load trajectory data
traj_l = np.load('left_trajectory.npy')
traj_r = np.load('right_trajectory.npy')

# Load configuration
args = rf.config.get_sim_config("Walker")

# Create simulator
sim = rf.sim.WalkerSim(args)

# Run trajectory on both hands
sim.run_traj(
    traj=[traj_r, traj_l],
    attracted_rigid_bodies=["left_limb_l7", "right_limb_l7"],
    update_freq=0.001
)
```

Sources: [examples/simulator/example_walker_track_traj.py]()

### Advanced Control with Text Commands

```python
import rofunc as rf

# Load configuration
args = rf.config.get_sim_config("CURI_LLM")

# Create simulator
sim = rf.sim.CURISim(args)

# Run with text commands interface
sim.run_with_text_commands()
```

Sources: [examples/simulator/example_LLM_robotics.py]()

## Integration with Motion Data

The Simulator Framework integrates with the motion data system to enable retargeting captured motion to robots:

```python
# Load motion from file
motion = SkeletonMotion.from_file("motion_file.npy")

# Set up body parts to control
body_links = {"left_hand": gymapi.AXIS_ALL, "right_hand": gymapi.AXIS_ALL}
body_ids = [motion.skeleton_tree._node_indices[link] for link in body_links.keys()]

# Convert motion to simulation-compatible format
motion_rb_states_pos = motion.global_translation
motion_rb_states_rot = motion.global_rotation
motion_rb_states = torch.cat([motion_rb_states_pos, motion_rb_states_rot], dim=-1)

# Run simulation with motion
args = rf.config.get_sim_config("Humanoid")
sim = rf.sim.HumanoidSim(args)
sim.run_traj_multi_rigid_bodies(
    traj=[motion_rb_states[:, id] for id in body_ids],
    attr_rbs=list(body_links.keys()),
    attr_types=list(body_links.values()),
    update_freq=0.001
)
```

Sources: [rofunc/utils/datalab/poselib/robot_utils/CURI/optitrack_fbx_to_curi_npy.py:36-90]()

## Summary

The Simulator Framework in Rofunc provides a comprehensive foundation for robot simulation. By extending the base classes, it's easy to create new robot simulators with specialized behavior. The configuration system makes it flexible and adaptable to different robots and environments, while the trajectory execution capabilities enable complex motion simulation.

---

# Page: Robot Simulators

# Robot Simulators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/learning_rl/IsaacGym_RofuncRL/example_HumanoidHOTU_RofuncRL.py](examples/learning_rl/IsaacGym_RofuncRL/example_HumanoidHOTU_RofuncRL.py)
- [examples/learning_rl/IsaacGym_RofuncRL/example_HumanoidHOTU_ViewMotion.py](examples/learning_rl/IsaacGym_RofuncRL/example_HumanoidHOTU_ViewMotion.py)
- [examples/simulator/example_LLM_robotics.py](examples/simulator/example_LLM_robotics.py)
- [examples/simulator/example_humanoid_track_traj.py](examples/simulator/example_humanoid_track_traj.py)
- [examples/simulator/example_robot_show.py](examples/simulator/example_robot_show.py)
- [examples/simulator/example_walker_track_traj.py](examples/simulator/example_walker_track_traj.py)
- [rofunc/config/learning/rl/task/HumanoidHOTUGetup.yaml](rofunc/config/learning/rl/task/HumanoidHOTUGetup.yaml)
- [rofunc/config/learning/rl/task/HumanoidHOTUViewMotion.yaml](rofunc/config/learning/rl/task/HumanoidHOTUViewMotion.yaml)
- [rofunc/config/simulator/CURI_LLM.yaml](rofunc/config/simulator/CURI_LLM.yaml)
- [rofunc/config/simulator/Humanoid_info.yaml](rofunc/config/simulator/Humanoid_info.yaml)
- [rofunc/config/simulator/QbSoftHand.yaml](rofunc/config/simulator/QbSoftHand.yaml)
- [rofunc/config/view_motion/HOTUBruce.yaml](rofunc/config/view_motion/HOTUBruce.yaml)
- [rofunc/config/view_motion/HOTUH1WQbhand.yaml](rofunc/config/view_motion/HOTUH1WQbhand.yaml)
- [rofunc/config/view_motion/HOTUH1WQbhandNew.yaml](rofunc/config/view_motion/HOTUH1WQbhandNew.yaml)
- [rofunc/config/view_motion/HOTUHumanoidWQbhand.yaml](rofunc/config/view_motion/HOTUHumanoidWQbhand.yaml)
- [rofunc/config/view_motion/HOTUHumanoidWQbhandNew.yaml](rofunc/config/view_motion/HOTUHumanoidWQbhandNew.yaml)
- [rofunc/config/view_motion/HOTUWalker.yaml](rofunc/config/view_motion/HOTUWalker.yaml)
- [rofunc/config/view_motion/HOTUZJUHumanoid.yaml](rofunc/config/view_motion/HOTUZJUHumanoid.yaml)
- [rofunc/config/view_motion/HOTUZJUHumanoidWQbhandNew.yaml](rofunc/config/view_motion/HOTUZJUHumanoidWQbhandNew.yaml)
- [rofunc/learning/RofuncRL/tasks/isaacgymenv/base/vec_task.py](rofunc/learning/RofuncRL/tasks/isaacgymenv/base/vec_task.py)
- [rofunc/simulator/__init__.py](rofunc/simulator/__init__.py)
- [rofunc/simulator/curi_sim.py](rofunc/simulator/curi_sim.py)
- [rofunc/simulator/gluon_sim.py](rofunc/simulator/gluon_sim.py)
- [rofunc/simulator/multirobot_sim.py](rofunc/simulator/multirobot_sim.py)
- [rofunc/simulator/qbsofthand_sim.py](rofunc/simulator/qbsofthand_sim.py)
- [rofunc/simulator/walker_sim.py](rofunc/simulator/walker_sim.py)

</details>



This page documents the robot simulator framework within Rofunc, which provides physics-based simulation environments for various robot platforms. These simulators serve as virtual testbeds for algorithm development, motion planning, and reinforcement learning. This documentation covers the supported robot types, core features, configuration options, and usage patterns.

For information about the overall simulation framework architecture, see [Simulator Framework](#3.1). For specific details on humanoid simulation, refer to [Humanoid Simulation](#3.3).

## Simulator Architecture

The Robot Simulators in Rofunc follow a hierarchical class structure with a common base class that provides shared functionality, while robot-specific classes implement unique capabilities for each platform.

```mermaid
classDiagram
    class PlaygroundSim {
        +sim
        +gym
        +viewer
        +setup_physics()
    }
    class RobotSim {
        +robot_asset
        +robot_handles
        +run_traj()
        +show()
        +setup_robot_dof_prop()
    }
    class CURISim {
        +update_robot()
        +run_with_text_commands()
        +control_ik()
        +control_osc()
    }
    class WalkerSim {
        +update_robot()
        +run_traj()
    }
    class FrankaSim
    class GluonSim
    class QbSoftHandSim
    class HumanoidSim
    class MultiRobotSim {
        +robot_sims
        +multi_robot_handles
        +show()
    }

    PlaygroundSim <|-- RobotSim
    RobotSim <|-- CURISim
    RobotSim <|-- WalkerSim
    RobotSim <|-- FrankaSim
    RobotSim <|-- GluonSim
    RobotSim <|-- QbSoftHandSim
    RobotSim <|-- HumanoidSim
    PlaygroundSim --> MultiRobotSim : uses
    RobotSim --> MultiRobotSim : contains
```

Sources:
- [rofunc/simulator/__init__.py:1-12]()
- [rofunc/simulator/curi_sim.py]()
- [rofunc/simulator/walker_sim.py]()
- [rofunc/simulator/qbsofthand_sim.py]()
- [rofunc/simulator/multirobot_sim.py]()

The simulator architecture is built on top of NVIDIA's Isaac Gym physics engine, providing GPU-accelerated simulation capabilities. Each robot simulator shares common functionality through the `RobotSim` base class while implementing robot-specific behaviors in derived classes.

## Supported Robot Types

Rofunc provides simulation support for a diverse set of robot platforms:

| Robot Type | Description | Key Features |
|------------|-------------|--------------|
| CURI | Dual-arm robot platform with optional soft hands | Bimanual manipulation, mobile base, IK/OSC control |
| Walker | Bipedal walking robot | Locomotion, arm manipulation |
| Franka | Single-arm robotic manipulator | Precise manipulation |
| Humanoid | Various humanoid robots (HOTU, ZJU, H1, Bruce) | Full-body control, motion retargeting |
| QbSoftHand | Soft robotic hand | Dexterous manipulation |
| Gluon | Robot manipulator | Trajectory execution |

Each robot simulator can be configured and instantiated through the Rofunc configuration system, which loads parameters from YAML files.

```python
# Example of instantiating a robot simulator
args = rf.config.get_sim_config("CURI")  # Load configuration
curi_sim = rf.sim.CURISim(args)          # Create simulator
curi_sim.show()                          # Visualize the robot
```

Sources:
- [examples/simulator/example_robot_show.py:12-14]()
- [examples/simulator/example_robot_show.py:16-69]()

## Configuration System

Robot simulators are configured through YAML files that specify parameters for physics properties, asset loading, and robot-specific settings.

```mermaid
flowchart TD
    subgraph "Configuration Flow"
        config["rf.config.get_sim_config()"] --> |robot_name| yaml_files["YAML Configuration Files"]
        yaml_files --> |loads| sim_params["Simulation Parameters"]
        yaml_files --> |loads| robot_params["Robot Parameters"]
        sim_params --> simulator["RobotSim Instance"]
        robot_params --> simulator
    end

    subgraph "YAML Configuration Files"
        curi_config["CURI.yaml"]
        walker_config["Walker.yaml"]
        humanoid_config["Humanoid.yaml"]
        humanoid_info["Humanoid_info.yaml"]
    end

    config --> curi_config
    config --> walker_config
    config --> humanoid_config
```

Sources:
- [rofunc/config/simulator/CURI_LLM.yaml]()
- [rofunc/config/simulator/Humanoid_info.yaml]()
- [rofunc/config/view_motion/HOTUHumanoidWQbhandNew.yaml]()

The configuration files define:
- Physics parameters (gravity, collision settings, etc.)
- Robot assets (URDFs, MJCFs)
- Initial poses
- Controller types
- Environment settings

## Humanoid Robot Simulators

Rofunc provides extensive support for humanoid robot simulation, with several different models available:

```mermaid
flowchart LR
    subgraph "Humanoid Robot Types"
        hotu["HOTU Humanoid"]
        h1["Unitree H1"]
        bruce["Bruce"]
        zju["ZJU Humanoid"]
        walker["Walker"]
    end

    subgraph "Configuration Files"
        hotu_config["HOTUHumanoid.yaml"]
        h1_config["HOTUH1WQbhand.yaml"]
        bruce_config["HOTUBruce.yaml"]
        zju_config["HOTUZJUHumanoid.yaml"]
        walker_config["HOTUWalker.yaml"]
    end

    hotu --- hotu_config
    h1 --- h1_config
    bruce --- bruce_config
    zju --- zju_config
    walker --- walker_config

    subgraph "Usage Examples"
        view_motion["HumanoidHOTUViewMotion"]
        getup["HumanoidHOTUGetup"]
    end

    hotu --> view_motion
    h1 --> view_motion
    zju --> view_motion
    bruce --> view_motion
    walker --> view_motion
```

Sources:
- [rofunc/config/view_motion/HOTUHumanoidWQbhandNew.yaml]()
- [rofunc/config/view_motion/HOTUH1WQbhand.yaml]()
- [rofunc/config/view_motion/HOTUBruce.yaml]()
- [rofunc/config/view_motion/HOTUZJUHumanoid.yaml]()
- [rofunc/config/view_motion/HOTUWalker.yaml]()
- [examples/learning_rl/IsaacGym_RofuncRL/example_HumanoidHOTU_ViewMotion.py]()

The humanoid robots support:
- Motion retargeting from motion capture data
- Whole body control and decomposition
- Hand synergies for dexterous manipulation
- Integration with reinforcement learning tasks

## Core Features

### Trajectory Execution

All robot simulators support trajectory execution through the `run_traj` method. This allows robots to follow pre-defined paths:

```python
# Example of trajectory execution
traj_l = np.load('path/to/trajectory.npy')  # Load trajectory data
walker_sim = rf.sim.WalkerSim(args)
walker_sim.run_traj(traj=[traj_l], attracted_rigid_bodies=["left_limb_l7"], update_freq=0.001)
```

Sources:
- [examples/simulator/example_walker_track_traj.py:17-26]()
- [rofunc/simulator/walker_sim.py:76-79]()
- [rofunc/simulator/curi_sim.py:264-268]()

### Robot Visualization

The `show` method provides an interactive visualization of the robot:

```python
# Example of robot visualization
args = rf.config.get_sim_config("CURI")
curi_sim = rf.sim.CURISim(args)
curi_sim.show(visual_obs_flag=True)  # With camera view
```

The visualization includes:
- Interactive 3D rendering of the robot
- Optional camera views from robot-mounted cameras
- Debug visualization of forces, trajectories, etc.

Sources:
- [rofunc/simulator/curi_sim.py:197-208]()
- [rofunc/simulator/walker_sim.py:25-52]()
- [rofunc/simulator/qbsofthand_sim.py:87-98]()

### Multiple Robot Simulation

The `MultiRobotSim` class enables simulation of multiple robots in the same environment:

```python
# Example of multi-robot simulation
curi_args = rf.config.get_sim_config("CURI")
curi_sim = rf.sim.CURISim(curi_args)
walker_args = rf.config.get_sim_config("Walker")
walker_sim = rf.sim.WalkerSim(walker_args)

mr_sim = rf.sim.MultiRobotSim(args, robot_sims={"CURI": curi_sim, "walker": walker_sim})
mr_sim.show()
```

Sources:
- [rofunc/simulator/multirobot_sim.py:27-132]()
- [examples/simulator/example_robot_show.py:77-83]()

### Interactive Control

CURI robot provides interactive text-based control capabilities:

```python
# Example of interactive control
args = rf.config.get_sim_config("CURI_LLM")
curi_sim = rf.sim.CURISim(args)
curi_sim.run_with_text_commands()
```

This enables:
- Keyboard control of robot joints
- Attaching/manipulating objects
- Querying robot state information
- Moving the mobile base

Sources:
- [examples/simulator/example_LLM_robotics.py:13-24]()
- [rofunc/simulator/curi_sim.py:470-916]()

## Integration with Learning Systems

The robot simulators integrate with Rofunc's reinforcement learning (RofuncRL) framework to enable training of policies:

```mermaid
flowchart TB
    subgraph "Robot Simulator Integration"
        robot_sim["RobotSim"]
        isaac_gym["Isaac Gym / NVIDIA PhysX"]
        vec_task["VecTask (RL Environment)"]
        tasks["RL Tasks (HumanoidHOTUGetup, etc.)"]
        trainers["RL Trainers (HOTU Trainer, etc.)"]
    end

    isaac_gym --> robot_sim
    robot_sim --> vec_task
    vec_task --> tasks
    tasks --> trainers

    subgraph "Example Usage"
        config_file["Task Configuration YAML"]
        train_script["Training Script"]
        inference_script["Inference Script"]
    end

    config_file --> tasks
    train_script --> trainers
    trainers --> inference_script
```

Sources:
- [rofunc/learning/RofuncRL/tasks/isaacgymenv/base/vec_task.py:192-1104]()
- [examples/learning_rl/IsaacGym_RofuncRL/example_HumanoidHOTU_RofuncRL.py:19-64]()
- [examples/learning_rl/IsaacGym_RofuncRL/example_HumanoidHOTU_ViewMotion.py:17-70]()

The integration enables:
- Training RL agents within the simulator
- Motion imitation from motion capture data
- Skill transfer between different robot morphologies
- Inference using trained policies

## Usage Examples

### Visualizing a Robot

```python
# Basic robot visualization
args = rf.config.get_sim_config("CURI")  # Load configuration for CURI robot
curi_sim = rf.sim.CURISim(args)          # Create simulator
curi_sim.show()                          # Show interactive visualization
```

### Executing a Trajectory

```python
# Load and execute a trajectory
traj_l = np.load('path/to/trajectory.npy')  # Left arm trajectory
traj_r = np.load('path/to/trajectory.npy')  # Right arm trajectory

args = rf.config.get_sim_config("Walker")
walker_sim = rf.sim.WalkerSim(args)
walker_sim.run_traj(
    traj=[traj_r, traj_l],
    attracted_rigid_bodies=["left_limb_l7", "right_limb_l7"],
    update_freq=0.001
)
```

### Viewing Motion Capture Data on a Humanoid

```python
# View motion capture data on a humanoid robot
import argparse
from omegaconf import OmegaConf

from rofunc.config.utils import omegaconf_to_dict, get_config, get_view_motion_config
from rofunc.learning.RofuncRL.tasks import Tasks
from rofunc.learning.RofuncRL.trainers import Trainers

# Configure task with motion data
args_overrides = [
    "task=HumanoidHOTUViewMotion",
    "train=HumanoidHOTUViewMotionRofuncRL",
    "device_id=0",
    "rl_device=cuda:0",
    "headless=False",
    "num_envs=16",
]
cfg = get_config("./learning/rl", "config", args=args_overrides)
cfg_view_motion = get_view_motion_config("HOTUHumanoidWQbhandNew")
cfg.task.env = OmegaConf.merge(cfg.task.env, cfg_view_motion["env"])
cfg.task.task = OmegaConf.merge(cfg.task.task, cfg_view_motion["task"])
cfg_dict = omegaconf_to_dict(cfg.task)

# Create environment and trainer for viewing motion
env = Tasks().task_map["HumanoidHOTUViewMotion"](
    cfg=cfg_dict,
    rl_device=cfg.rl_device,
    sim_device=f'cuda:{cfg.device_id}',
    graphics_device_id=cfg.device_id,
    headless=cfg.headless,
    virtual_screen_capture=cfg.capture_video,
    force_render=cfg.force_render
)

trainer = Trainers().trainer_map["hotu"](
    cfg=cfg,
    env=env,
    device=cfg.rl_device,
    env_name="HumanoidHOTUViewMotion_HOTUHumanoidWQbhandNew",
    mode="LLC",
    inference=True
)

# Execute the motion viewer
trainer.inference()
```

Sources:
- [examples/learning_rl/IsaacGym_RofuncRL/example_HumanoidHOTU_ViewMotion.py:17-70]()

## Conclusion

The Robot Simulators in Rofunc provide a comprehensive framework for simulating various robot platforms with realistic physics. They integrate closely with reinforcement learning components and support advanced features like motion retargeting, trajectory execution, and interactive control.

The modular design allows for easy extension to new robot types, and the configuration system enables flexible setup of simulation parameters. Whether you're developing control algorithms, training reinforcement learning agents, or visualizing motion data, the robot simulators provide the necessary tools to support your robotics research and development.

---

# Page: Humanoid Simulation

# Humanoid Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/learning_rl/IsaacGym_RofuncRL/example_HumanoidHOTU_RofuncRL.py](examples/learning_rl/IsaacGym_RofuncRL/example_HumanoidHOTU_RofuncRL.py)
- [examples/learning_rl/IsaacGym_RofuncRL/example_HumanoidHOTU_ViewMotion.py](examples/learning_rl/IsaacGym_RofuncRL/example_HumanoidHOTU_ViewMotion.py)
- [examples/simulator/example_robot_show.py](examples/simulator/example_robot_show.py)
- [rofunc/config/learning/rl/task/HumanoidASEGetupSwordShield.yaml](rofunc/config/learning/rl/task/HumanoidASEGetupSwordShield.yaml)
- [rofunc/config/learning/rl/task/HumanoidASEHeadingSwordShield.yaml](rofunc/config/learning/rl/task/HumanoidASEHeadingSwordShield.yaml)
- [rofunc/config/learning/rl/task/HumanoidASEPerturbSwordShield.yaml](rofunc/config/learning/rl/task/HumanoidASEPerturbSwordShield.yaml)
- [rofunc/config/learning/rl/task/HumanoidHOTUGetup.yaml](rofunc/config/learning/rl/task/HumanoidHOTUGetup.yaml)
- [rofunc/config/learning/rl/task/HumanoidHOTUViewMotion.yaml](rofunc/config/learning/rl/task/HumanoidHOTUViewMotion.yaml)
- [rofunc/config/simulator/Humanoid_info.yaml](rofunc/config/simulator/Humanoid_info.yaml)
- [rofunc/config/view_motion/HOTUBruce.yaml](rofunc/config/view_motion/HOTUBruce.yaml)
- [rofunc/config/view_motion/HOTUH1WQbhand.yaml](rofunc/config/view_motion/HOTUH1WQbhand.yaml)
- [rofunc/config/view_motion/HOTUH1WQbhandNew.yaml](rofunc/config/view_motion/HOTUH1WQbhandNew.yaml)
- [rofunc/config/view_motion/HOTUHumanoidWQbhand.yaml](rofunc/config/view_motion/HOTUHumanoidWQbhand.yaml)
- [rofunc/config/view_motion/HOTUHumanoidWQbhandNew.yaml](rofunc/config/view_motion/HOTUHumanoidWQbhandNew.yaml)
- [rofunc/config/view_motion/HOTUWalker.yaml](rofunc/config/view_motion/HOTUWalker.yaml)
- [rofunc/config/view_motion/HOTUZJUHumanoid.yaml](rofunc/config/view_motion/HOTUZJUHumanoid.yaml)
- [rofunc/config/view_motion/HOTUZJUHumanoidWQbhandNew.yaml](rofunc/config/view_motion/HOTUZJUHumanoidWQbhandNew.yaml)
- [rofunc/learning/RofuncRL/tasks/isaacgymenv/base/vec_task.py](rofunc/learning/RofuncRL/tasks/isaacgymenv/base/vec_task.py)

</details>



## Purpose and Scope

This document provides technical documentation for the humanoid simulation capabilities within the Rofunc framework. It covers the available humanoid robot models, their configuration, motion visualization, and integration with reinforcement learning algorithms. The humanoid simulation system serves as a foundation for research in human-like robot control, motion imitation, and skill transfer.

For information about other robot simulations such as CURI or Walker robots, see [Robot Simulators](#3.2).

## Humanoid Models Overview

Rofunc supports several humanoid robot models with varying degrees of complexity, articulation, and capabilities. These models are implemented using the Isaac Gym physics simulation engine.

```mermaid
graph TD
    subgraph "Humanoid Models"
        HOTU["HOTU Humanoid"]
        HOTUQBHand["HOTU Humanoid w/ QBHand"]
        H1["Unitree H1"]
        Bruce["Bruce Humanoid"]
        ZJU["ZJU Humanoid"]
        Walker["Walker Humanoid"]
    end

    subgraph "Model Features"
        RigidBodies["Rigid Bodies"]
        Joints["Joints/DOFs"]
        BodyParts["Body Part Groups"]
        Hands["Hand Capabilities"]
    end

    HOTU --- RigidBodies
    HOTUQBHand --- RigidBodies
    HOTUQBHand --- Hands
    H1 --- RigidBodies
    Bruce --- RigidBodies
    ZJU --- RigidBodies
    Walker --- RigidBodies

    HOTU --- Joints
    HOTUQBHand --- Joints
    H1 --- Joints
    Bruce --- Joints
    ZJU --- Joints
    Walker --- Joints

    HOTU --- BodyParts
    HOTUQBHand --- BodyParts
    H1 --- BodyParts
    Bruce --- BodyParts
    ZJU --- BodyParts
    Walker --- BodyParts
```

Sources:
- [rofunc/config/simulator/Humanoid_info.yaml:1-1014]()
- [examples/simulator/example_robot_show.py:51-69]()

### Model Structure and Components

Each humanoid model is defined by a set of rigid bodies (links) connected by joints with specific degrees of freedom (DOFs). The models can be grouped into functional body parts for easier control and observation.

The basic HOTU humanoid model structure:

```mermaid
graph TD
    subgraph "HOTU Humanoid Structure"
        Pelvis["pelvis (root)"]

        Torso["torso"]
        Head["head"]
        
        RUpperArm["right_upper_arm"]
        RLowerArm["right_lower_arm"]
        RHand["right_hand"]
        
        LUpperArm["left_upper_arm"]
        LLowerArm["left_lower_arm"]
        LHand["left_hand"]
        
        RThigh["right_thigh"]
        RShin["right_shin"]
        RFoot["right_foot"]
        
        LThigh["left_thigh"]
        LShin["left_shin"]
        LFoot["left_foot"]
    end

    Pelvis --> Torso
    Torso --> Head
    
    Torso --> RUpperArm
    RUpperArm --> RLowerArm
    RLowerArm --> RHand
    
    Torso --> LUpperArm
    LUpperArm --> LLowerArm
    LLowerArm --> LHand
    
    Pelvis --> RThigh
    RThigh --> RShin
    RShin --> RFoot
    
    Pelvis --> LThigh
    LThigh --> LShin
    LShin --> LFoot
```

Sources:
- [rofunc/config/simulator/Humanoid_info.yaml:1-111]()

## Humanoid Configuration

Humanoid models are configured through YAML files that define their physical properties, degrees of freedom, and how they interact with the environment.

### Key Configuration Parameters

The humanoid configuration includes:

| Parameter | Description |
|-----------|-------------|
| `rigid_bodies` | Definition of links in the robot |
| `dofs` | Degrees of freedom (joints) |
| `dof_offsets` | Indexing offsets for DOFs |
| `parts` | Logical grouping of rigid bodies (e.g., upper_body, lower_body) |
| `keyBodies` | Important bodies for motion tracking |
| `contactBodies` | Bodies that can make contact with the environment |
| `terminationHeight` | Minimum height before simulation termination |
| `charHeight` | Character height for scaling |

Sources:
- [rofunc/config/simulator/Humanoid_info.yaml:4-110]()
- [rofunc/config/view_motion/HOTUHumanoidWQbhandNew.yaml:1-37]()

### Body Part Decomposition

Humanoids can be decomposed into logical body parts for hierarchical control or observation. This is controlled via the `wb_decompose` configuration parameter:

```mermaid
graph TD
    subgraph "Body Decomposition"
        WB["Whole Body"]
        
        Body["body"]
        Head["head"]
        Torso["torso"]
        UpperBody["upper_body"]
        LowerBody["lower_body"]
        LeftArm["left_arm"]
        RightArm["right_arm"]
        Hands["hands (with QBhand)"]
    end
    
    WB --> Body
    WB --> Head
    WB --> Torso
    WB --> UpperBody
    WB --> LowerBody
    WB --> LeftArm
    WB --> RightArm
    WB --> Hands
```

Sources:
- [rofunc/config/simulator/Humanoid_info.yaml:56-764]()
- [rofunc/config/view_motion/HOTUHumanoidWQbhandNew.yaml:33-37]()
- [rofunc/config/learning/rl/task/HumanoidHOTUGetup.yaml:156-177]()

## Motion Simulation and Visualization

The framework provides functionality to visualize humanoid motions, either predefined or captured from motion capture systems.

### Motion Visualization

Motion can be visualized using the `HumanoidHOTUViewMotion` task, which loads motion files and plays them through the humanoid model.

```mermaid
flowchart LR
    subgraph "Motion Visualization Process"
        direction LR
        MotionFile["Motion File (YAML/NPY)"] --> Config["Motion Config"]
        Config --> Init["Initialize Simulation"]
        Init --> Visualize["Visualize Motion"]
    end
```

Sources:
- [examples/learning_rl/IsaacGym_RofuncRL/example_HumanoidHOTU_ViewMotion.py:1-70]()
- [rofunc/config/view_motion/HOTUHumanoidWQbhandNew.yaml:9-13]()

### Available Motion Types

Rofunc supports various motion file formats for humanoid animation:

| Motion Type | File Format | Description |
|-------------|-------------|-------------|
| Multi-motion collection | YAML | Collection of multiple motion clips |
| Single motion capture | NPY | Single motion capture sequence |
| Retargeted motions | NPY | Motion retargeted to specific humanoid |

The motion files can be configured with additional parameters:

```yaml
motion_file: "examples/data/hotu2/demo_2_test_chenzui_only_optitrack2hotu.npy"
use_extra_dof_states_motion: False
motion_file_asset: "mjcf/hotu/hotu_humanoid.xml"
```

Sources:
- [rofunc/config/view_motion/HOTUHumanoidWQbhandNew.yaml:9-17]()
- [rofunc/config/view_motion/HOTUZJUHumanoidWQbhandNew.yaml:12-24]()
- [rofunc/config/view_motion/HOTUH1WQbhandNew.yaml:11-28]()

## Humanoid Learning Tasks

Rofunc provides several tasks for training humanoid robots using reinforcement learning, particularly through the HOTU (Humanoid Object-centric Embodiment Skill Transfer) framework.

### HOTU Tasks Architecture

The HOTU framework defines several tasks for humanoid robot learning:

```mermaid
graph TD
    subgraph "HOTU Tasks"
        ViewMotion["HumanoidHOTUViewMotion<br>(Motion Visualization)"]
        Getup["HumanoidHOTUGetup<br>(Learning to Stand Up)"]
        Perturb["HumanoidHOTUPerturb<br>(Recovery from Perturbations)"]
        Heading["HumanoidHOTUHeading<br>(Direction Control)"]
        Location["HumanoidHOTULocation<br>(Position Control)"]
        Style["HumanoidHOTUStyle<br>(Stylized Motion)"]
    end

    subgraph "Training Methods"
        LLC["Low-Level Controller (LLC)"]
        HRL["Hierarchical Reinforcement Learning (HRL)"]
    end

    ViewMotion --> LLC
    Getup --> LLC
    Perturb --> LLC
    Heading --> LLC
    Location --> LLC
    Style --> LLC

    LLC --> HRL

    subgraph "Humanoid Types"
        HOTUHumanoid["HOTUHumanoid"]
        HOTUQBHand["HOTUHumanoidWQbhandNew"]
        H1["HOTUH1WQbhandNew"]
        CURI["HOTUCURIWQbhand"]
        Walker["HOTUWalker"]
        Bruce["HOTUBruce"]
        ZJU["HOTUZJUHumanoid"]
        ZJUQBHand["HOTUZJUHumanoidWQbhandNew"]
    end

    LLC --> HOTUHumanoid
    LLC --> HOTUQBHand
    LLC --> H1
    LLC --> CURI
    LLC --> Walker
    LLC --> Bruce
    LLC --> ZJU
    LLC --> ZJUQBHand
```

Sources:
- [examples/learning_rl/IsaacGym_RofuncRL/example_HumanoidHOTU_RofuncRL.py:110-115]()
- [examples/learning_rl/IsaacGym_RofuncRL/example_HumanoidHOTU_RofuncRL.py:122-129]()

### Training Process

The training process for humanoids involves:

1. Configuration of the task and environment
2. Initialization of the IsaacGym simulator
3. Creation of a trainer (e.g., HOTU Trainer)
4. Training using reinforcement learning algorithms

```mermaid
flowchart TD
    subgraph "Humanoid Training Process"
        direction TB
        Config["Configure Task & Environment"] --> InitSim["Initialize Isaac Gym Simulator"]
        InitSim --> CreateTrainer["Create HOTU Trainer"]
        CreateTrainer --> Train["Train Agent"]
        Train --> Inference["Inference/Deployment"]
    end

    subgraph "Configuration Components"
        direction LR
        TaskConfig["Task Configuration<br>(e.g., HumanoidHOTUGetup)"]
        RobotConfig["Robot Configuration<br>(e.g., HOTUBruce)"]
        MotionConfig["Motion Configuration"]
        
        TaskConfig --- Config
        RobotConfig --- Config
        MotionConfig --- Config
    end
```

Sources:
- [examples/learning_rl/IsaacGym_RofuncRL/example_HumanoidHOTU_RofuncRL.py:19-64]()
- [examples/learning_rl/IsaacGym_RofuncRL/example_HumanoidHOTU_RofuncRL.py:67-102]()

## Using the Humanoid Simulation

This section provides practical examples for working with humanoid simulations in Rofunc.

### Visualizing a Humanoid Model

To simply visualize a humanoid model in the simulator:

```python
import rofunc as rf

# Load the humanoid configuration
args = rf.config.get_sim_config("Humanoid")
# Create the humanoid simulation
humanoid_sim = rf.sim.HumanoidSim(args)
# Show the humanoid in the viewer
humanoid_sim.show()
```

Alternative humanoid models:

```python
# Bruce humanoid
args = rf.config.get_sim_config("Bruce")
bruce_sim = rf.sim.RobotSim(args)
bruce_sim.show()

# ZJU humanoid
args = rf.config.get_sim_config("ZJUHumanoid")
zju_humanoid_sim = rf.sim.RobotSim(args)
zju_humanoid_sim.show()
```

Sources:
- [examples/simulator/example_robot_show.py:51-69]()

### Running Motion Visualization

To visualize captured motion on a humanoid:

```python
# Using command line
python example_HumanoidHOTU_ViewMotion.py --humanoid_robot_type HOTUHumanoidWQbhandNew
```

The `humanoid_robot_type` parameter can be set to any of the available humanoid types, including:
- HOTUHumanoid
- HOTUHumanoidWQbhandNew
- HOTUH1WQbhandNew
- HOTUCURIWQbhand
- HOTUWalker
- HOTUBruce
- HOTUZJUHumanoid
- HOTUZJUHumanoidWQbhandNew

Sources:
- [examples/learning_rl/IsaacGym_RofuncRL/example_HumanoidHOTU_ViewMotion.py:53-70]()

### Training a Humanoid with HOTU

To train a humanoid using the HOTU framework:

```python
# Using command line
python example_HumanoidHOTU_RofuncRL.py --task HumanoidHOTUGetup --humanoid_robot_type HOTUBruce --mode LLC
```

Available tasks:
- HumanoidHOTUGetup
- HumanoidHOTUViewMotion
- HumanoidHOTUPerturb
- HumanoidHOTUHeading
- HumanoidHOTULocation
- HumanoidHOTUStyle

Training modes:
- LLC (Low-Level Controller)
- HRL (Hierarchical Reinforcement Learning with an existing LLC)

Sources:
- [examples/learning_rl/IsaacGym_RofuncRL/example_HumanoidHOTU_RofuncRL.py:105-155]()

## Detailed Model Specifications

### HOTU Humanoid Model

The base HOTU humanoid model contains:
- 15 rigid bodies (including the pelvis as root)
- 34 degrees of freedom (DOFs)
- Configurable body parts for hierarchical control

Key body parts include:
- Head, torso, and limbs
- Upper and lower body groupings
- Arm and leg groups

With the QBhand extension, the model includes:
- Additional finger joints (thumb, index, middle, ring, little)
- Virtual joints for realistic hand movements
- Palm and fingertip contacts

Sources:
- [rofunc/config/simulator/Humanoid_info.yaml:1-111]()
- [rofunc/config/simulator/Humanoid_info.yaml:206-764]()

### ZJU and H1 Humanoid Models

The ZJU humanoid uses different naming conventions and body structures:
- Uses "HAND_R", "FOOT_L" naming format
- Has different contact body definitions
- Requires explicit DOF name mapping for motion retargeting

The Unitree H1 model:
- Uses robot-specific joint names ("left_hip_yaw_joint", etc.)
- Has different physical proportions
- Requires special motion retargeting parameters

Sources:
- [rofunc/config/view_motion/HOTUZJUHumanoidWQbhandNew.yaml:1-40]()
- [rofunc/config/view_motion/HOTUH1WQbhandNew.yaml:1-45]()

## Integration with Reinforcement Learning

The humanoid simulation integrates with Rofunc's reinforcement learning system (RofuncRL) to enable training of advanced control policies.

```mermaid
flowchart LR
    subgraph "Humanoid Simulation + RL Pipeline"
        direction LR
        Config["Task & Env Config"] --> Environment["Isaac Gym Environment"]
        Environment --> Task["HOTU Tasks"]
        Task --> Trainer["HOTU Trainer"]
        Trainer --> Agent["RL Agent (PPO/SAC)"]
        Agent --> Policy["Learned Policy"]
        Policy --> Environment
    end
```

The integration involves:
1. Task definition in YAML config files
2. Environment setup with Isaac Gym
3. Training with specialized trainers (HOTU, ASE)
4. Policy deployment and evaluation

Sources:
- [examples/learning_rl/IsaacGym_RofuncRL/example_HumanoidHOTU_RofuncRL.py:19-64]()
- [rofunc/learning/RofuncRL/tasks/isaacgymenv/base/vec_task.py:192-368]()
- [rofunc/config/learning/rl/task/HumanoidHOTUGetup.yaml:1-179]()

---

# Page: Data Collection

# Data Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/source/lfd/RofuncRL/AMP.md](doc/source/lfd/RofuncRL/AMP.md)
- [doc/source/lfd/RofuncRL/ASE.md](doc/source/lfd/RofuncRL/ASE.md)
- [doc/source/lfd/RofuncRL/PPO.md](doc/source/lfd/RofuncRL/PPO.md)
- [examples/learning_rl/IsaacGym_RofuncRL/example_DexterousHands_RofuncRL.py](examples/learning_rl/IsaacGym_RofuncRL/example_DexterousHands_RofuncRL.py)
- [examples/learning_rl/README.rst](examples/learning_rl/README.rst)
- [rofunc/config/learning/model_zoo.json](rofunc/config/learning/model_zoo.json)
- [rofunc/config/learning/rl/task/CURIQbSoftHandSynergyGrasp.yaml](rofunc/config/learning/rl/task/CURIQbSoftHandSynergyGrasp.yaml)
- [rofunc/devices/optitrack/process.py](rofunc/devices/optitrack/process.py)
- [rofunc/devices/optitrack/visualize.py](rofunc/devices/optitrack/visualize.py)
- [scripts/utils/gif_cropping.sh](scripts/utils/gif_cropping.sh)
- [scripts/utils/gif_watermark.sh](scripts/utils/gif_watermark.sh)
- [scripts/utils/mp4_to_gif.sh](scripts/utils/mp4_to_gif.sh)
- [scripts/utils/zed_record.sh](scripts/utils/zed_record.sh)
- [scripts/utils/zed_setup.sh](scripts/utils/zed_setup.sh)

</details>



The Data Collection system in Rofunc provides tools for capturing, processing, and visualizing data from various sensors and devices. This data serves as the foundation for robot learning from demonstration (LfD), reinforcement learning (RL), and other machine learning approaches in the Rofunc framework. For information about how this data is used in learning algorithms, see [Learning Framework](#2).

## Overview

Rofunc supports multiple data collection devices, each with capabilities for recording, exporting, and visualizing data. The system is designed to be modular, allowing users to collect data from different sources based on their specific requirements.

```mermaid
graph TD
    subgraph "Data Collection System"
        direction LR
        
        subgraph "Motion Capture"
            Optitrack["Optitrack"]
            Xsens["Xsens"]
        end
        
        subgraph "Visual"
            ZED["ZED Cameras"]
        end
        
        subgraph "Physiological"
            EMG["EMG Sensors"]
        end
        
        MModal["Multi-Modal Synchronization"]
        
        subgraph "Data Processing"
            Record["Recording"]
            Export["Exporting"]
            Visualize["Visualization"]
            Process["Processing"]
        end
        
        Optitrack --> Record
        Xsens --> Record
        ZED --> Record
        EMG --> Record
        
        Record --> Export
        Export --> Visualize
        Export --> Process
        
        MModal -.-> |"Synchronizes"| Record
    end
```

Sources: [rofunc/devices/optitrack/process.py](), [rofunc/devices/optitrack/visualize.py](), [README.md:105-119]()

## Supported Data Collection Devices

### Optitrack Motion Capture

Optitrack is a motion capture system that tracks the position and orientation of objects in 3D space. Rofunc provides comprehensive tools for working with Optitrack data:

#### Data Structure

Optitrack data in Rofunc is organized around objects tracked in the capture volume. Each object has:

- Position and rotation data
- Associated markers (if applicable)
- Unique identifiers

```mermaid
classDiagram
    class "OptitrackObject" {
        type: string
        pose: dict
        markers: dict
        id: set
    }
    
    class "Pose" {
        Position: {X, Y, Z}
        Rotation: {X, Y, Z, W}
    }
    
    class "Marker" {
        pose: {Position: {X, Y, Z}}
    }
    
    "OptitrackObject" --> "Pose" : has
    "OptitrackObject" --> "Marker" : has many
```

Sources: [rofunc/devices/optitrack/process.py:38-100]()

#### Data Processing

Rofunc provides functions for extracting and processing Optitrack data:

- `get_objects()`: Extracts the structure of objects from CSV files
- `data_clean()`: Processes raw data into usable formats
- `export()`: Exports rigid body motion data in a standard format

The processed data can be used for robot learning, motion analysis, or visualization.

```mermaid
flowchart TD
    A["Raw CSV File"] --> B["get_objects()"]
    B --> C["Dictionary of Objects"]
    A --> D["data_clean()"]
    D --> E["Cleaned Data (Pandas DataFrame or Numpy Array)"]
    A --> F["export()"]
    F --> G["Motion Data Array [frames, bodies, 7]"]
```

Sources: [rofunc/devices/optitrack/process.py:102-243]()

#### Visualization

The `visualize_objects()` function provides 3D visualization of Optitrack data, with options for:

- Displaying object markers
- Saving animations as GIFs
- Different scaling modes
- Customizing the up axis

Sources: [rofunc/devices/optitrack/visualize.py:27-151]()

### Xsens Motion Capture

Xsens is an inertial motion capture system that provides full-body motion data. Rofunc supports:

- Recording data from Xsens MVN system
- Exporting data to standard formats
- Visualizing motion data

Sources: [README.md:107]()

### ZED Cameras

ZED cameras are stereoscopic cameras that provide depth information alongside RGB images. Rofunc includes tools for:

- Setting up ZED SDK
- Recording synchronized RGB and depth data
- Exporting data to standard formats
- Visualizing the captured data

Sources: [scripts/utils/zed_record.sh](), [scripts/utils/zed_setup.sh]()

### EMG Sensors

Electromyography (EMG) sensors measure electrical activity produced by skeletal muscles. Rofunc provides:

- Recording tools for EMG data
- Export functions to convert raw data to usable formats

Sources: [README.md:113-114]()

### Multi-Modal Synchronization

For experiments requiring multiple sensors, Rofunc offers tools to synchronize data from different sources, ensuring temporal alignment for analysis and learning.

Sources: [README.md:115-116]()

## Integration with Learning Pipeline

The data collected through these tools serves as input to the learning components of Rofunc. The diagram below illustrates how data flows from collection to learning and eventually to robot control.

```mermaid
graph LR
    subgraph "Data Collection"
        MoCap["Motion Capture<br>(Optitrack/Xsens)"]
        ZED["ZED Cameras"]
        EMG["EMG Sensors"]
    end
    
    subgraph "Data Processing"
        Clean["Data Cleaning"]
        Format["Formatting"]
        Feature["Feature Extraction"]
    end
    
    subgraph "Learning"
        RofuncRL["Reinforcement Learning<br>(RofuncRL)"]
        RofuncML["Machine Learning<br>(TPGMM, GMR)"]
        RofuncIL["Imitation Learning"]
    end
    
    subgraph "Deployment"
        Planning["Planning"]
        Control["Control"]
        Sim["Simulation"]
        Robot["Real Robot"]
    end
    
    MoCap --> Clean
    ZED --> Clean
    EMG --> Clean
    
    Clean --> Format
    Format --> Feature
    
    Feature --> RofuncRL
    Feature --> RofuncML
    Feature --> RofuncIL
    
    RofuncRL --> Planning
    RofuncML --> Planning
    RofuncIL --> Planning
    
    Planning --> Control
    Control --> Sim
    Control --> Robot
```

Sources: [README.md:31-35](), [README.md:105-119]()

## Example Use Cases

### Robot Grasping with qbSoftHand

Data collected from motion capture systems can be used to train grasping policies for soft robotic hands. The `CURIQbSoftHandSynergyGrasp` task in Rofunc demonstrates this:

```mermaid
flowchart TD
    A["Motion Capture<br>Data Collection"] --> B["Data Processing"]
    B --> C["Training with RofuncRL<br>(PPO Algorithm)"]
    C --> D["Trained Grasping Policy"]
    D --> E["Deployment to<br>CURI Robot with qbSoftHand"]
```

Sources: [examples/learning_rl/IsaacGym_RofuncRL/example_DexterousHands_RofuncRL.py](), [rofunc/config/learning/rl/task/CURIQbSoftHandSynergyGrasp.yaml]()

### Humanoid Motion Learning

Motion capture data can be used with algorithms like AMP (Adversarial Motion Priors) and ASE (Adversarial Skill Embeddings) to teach humanoid robots complex movements:

```mermaid
flowchart LR
    A["Human Motion Capture<br>(Optitrack/Xsens)"] --> B["Motion Processing"]
    B --> C["Learning Algorithms<br>(AMP, ASE)"]
    C --> D["Motion Style<br>and Skills"]
    D --> E["Humanoid Robot<br>Motion Control"]
```

Sources: [doc/source/lfd/RofuncRL/AMP.md](), [doc/source/lfd/RofuncRL/ASE.md]()

## API Reference

### Optitrack Functions

| Function | Description |
|----------|-------------|
| `get_objects(input_path)` | Returns a dictionary of objects from Optitrack data |
| `data_clean(input_path, legacy, objs, no_unlabeled, save)` | Cleans and processes Optitrack data |
| `data_clean_legacy(input_path, demo_csv, out_path)` | Legacy version of data cleaning function |
| `data_clean_batch(input_dir)` | Process multiple Optitrack datasets |
| `export(input_dir)` | Export rigid body motion data |
| `visualize_objects(parent_dir, objs, meta, show_markers, save_gif, scale, up_axis)` | Visualize Optitrack data in 3D |

Sources: [rofunc/devices/optitrack/process.py](), [rofunc/devices/optitrack/visualize.py]()

## Summary

The Data Collection system in Rofunc provides a comprehensive set of tools for capturing, processing, and visualizing data from various sensors and devices. This data forms the foundation for robot learning from demonstration, reinforcement learning, and other machine learning approaches. The modular design allows users to collect data from different sources based on their specific requirements, while integration with the learning pipeline ensures seamless flow from data collection to robot control.

---

# Page: Motion Capture Processing

# Motion Capture Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rofunc/devices/optitrack/process.py](rofunc/devices/optitrack/process.py)
- [rofunc/devices/optitrack/visualize.py](rofunc/devices/optitrack/visualize.py)
- [rofunc/utils/datalab/poselib/poselib/skeleton/skeleton3d.py](rofunc/utils/datalab/poselib/poselib/skeleton/skeleton3d.py)
- [rofunc/utils/datalab/poselib/robot_utils/Bruce/optitrack_fbx_to_bruce_npy.py](rofunc/utils/datalab/poselib/robot_utils/Bruce/optitrack_fbx_to_bruce_npy.py)
- [rofunc/utils/datalab/poselib/robot_utils/HOTU/optitrack_fbx_to_hotu_npy.py](rofunc/utils/datalab/poselib/robot_utils/HOTU/optitrack_fbx_to_hotu_npy.py)
- [rofunc/utils/datalab/poselib/robot_utils/UnitreeH1/optitrack_fbx_to_h1_npy.py](rofunc/utils/datalab/poselib/robot_utils/UnitreeH1/optitrack_fbx_to_h1_npy.py)
- [rofunc/utils/datalab/poselib/robot_utils/Walker/optitrack_fbx_to_walker_npy.py](rofunc/utils/datalab/poselib/robot_utils/Walker/optitrack_fbx_to_walker_npy.py)
- [rofunc/utils/datalab/poselib/robot_utils/ZJU/optitrack_fbx_to_zju_npy.py](rofunc/utils/datalab/poselib/robot_utils/ZJU/optitrack_fbx_to_zju_npy.py)

</details>



## Purpose and Scope

This document explains Rofunc's tools and utilities for processing motion capture (MoCap) data from different sources, specifically focusing on OptiTrack and Xsens systems. It covers data import, processing, transformation, visualization, and retargeting to various robot platforms. For information about using processed motion data in reinforcement learning, see [Advanced RL Algorithms](#2.1.3).

## Core Components and Workflow

```mermaid
flowchart TD
    subgraph Input["Motion Capture Data Sources"]
        FBX["FBX Files"]
        CSV["OptiTrack CSV"]
    end

    subgraph Processing["Processing Components"]
        OP_PROC["OptiTrack Processor"]
        SKELETON["Skeleton Representation"]
        RETARGET["Motion Retargeting"]
    end

    subgraph Output["Output Formats"]
        NPY["Numpy Motion Files (.npy)"]
        DOF["Robot DOF States"]
        VIZ["Visualization"]
    end

    FBX --> SKELETON
    CSV --> OP_PROC
    OP_PROC --> SKELETON
    SKELETON --> RETARGET
    SKELETON --> VIZ
    RETARGET --> NPY
    RETARGET --> DOF
```

Sources: [rofunc/devices/optitrack/process.py:1-244](), [rofunc/utils/datalab/poselib/poselib/skeleton/skeleton3d.py:41-868](), [rofunc/utils/datalab/poselib/robot_utils/HOTU/optitrack_fbx_to_hotu_npy.py:1-493]()

## Skeleton Data Structures

The foundation of MoCap processing in Rofunc is a set of core data structures that represent skeletal information.

```mermaid
classDiagram
    class SkeletonTree {
        +node_names: List[str]
        +parent_indices: Tensor
        +local_translation: Tensor
        +local_orientation: Tensor
        +from_mjcf(path): SkeletonTree
        +drop_nodes_by_names(node_names): SkeletonTree
        +keep_nodes_by_names(node_names): SkeletonTree
    }
    
    class SkeletonState {
        +skeleton_tree: SkeletonTree
        +tensor: Tensor
        +local_rotation: Tensor
        +root_translation: Tensor
        +global_rotation: Tensor
        +global_translation: Tensor
        +from_rotation_and_root_translation(): SkeletonState
        +zero_pose(skeleton_tree): SkeletonState
        +global_repr(): SkeletonState
        +local_repr(): SkeletonState
    }
    
    class SkeletonMotion {
        +skeleton_tree: SkeletonTree
        +local_rotation: Tensor
        +root_translation: Tensor
        +fps: float
        +from_skeleton_state(): SkeletonMotion
        +from_fbx(): SkeletonMotion
        +retarget_to_hotu_qbhand_by_tpose(): SkeletonMotion
        +to_file()
    }
    
    SkeletonTree <-- SkeletonState
    SkeletonState <-- SkeletonMotion
```

Sources: [rofunc/utils/datalab/poselib/poselib/skeleton/skeleton3d.py:41-317](), [rofunc/utils/datalab/poselib/poselib/skeleton/skeleton3d.py:319-867]()

### SkeletonTree

`SkeletonTree` represents the hierarchical structure of a skeleton with joint information:

- `node_names`: List of joint names
- `parent_indices`: Represents the tree structure with parent indices for each node 
- `local_translation`: Translation vector from parent to child joint
- `local_orientation`: Orientation quaternion for each joint

The class provides methods to manipulate the tree structure, such as `drop_nodes_by_names()` and `keep_nodes_by_names()`, which are useful for simplifying complex skeletons.

Sources: [rofunc/utils/datalab/poselib/poselib/skeleton/skeleton3d.py:41-317]()

### SkeletonState

`SkeletonState` represents a static pose of a skeleton at a specific moment:

- Contains both local and global rotations and translations
- Can be represented in either local or global coordinate frames
- Provides transformation methods between local and global representations
- Includes utility methods for common operations like zero pose creation

Sources: [rofunc/utils/datalab/poselib/poselib/skeleton/skeleton3d.py:319-802]()

### SkeletonMotion

`SkeletonMotion` represents a temporal sequence of skeleton states:

- Contains rotation and translation data for each frame
- Stores frames per second (fps) information
- Provides methods for importing from FBX files
- Supports retargeting motion to different skeletal structures

Sources: [rofunc/utils/datalab/poselib/poselib/skeleton/skeleton3d.py:804-867]()

## OptiTrack Data Processing

Rofunc provides specialized tools for processing OptiTrack motion capture data, which typically comes in CSV format.

```mermaid
flowchart LR
    subgraph OptiTrack["OptiTrack Processing Pipeline"]
        direction LR
        CSV["OptiTrack CSV"] --> GetObjects["get_objects()"]
        GetObjects --> ObjsDict["Objects Dictionary\n(markers, rigid bodies)"]
        CSV --> DataClean["data_clean()"]
        ObjsDict --> DataClean
        DataClean --> ProcessedData["Processed Data\n(frames, positions, rotations)"]
        ProcessedData --> Visualization["visualize_objects()"]
    end
```

Sources: [rofunc/devices/optitrack/process.py:38-199](), [rofunc/devices/optitrack/visualize.py:27-151]()

### Importing OptiTrack Data

The main functions for processing OptiTrack data are:

- `get_objects(input_path)`: Parses OptiTrack CSV files and returns a dictionary of objects (markers and rigid bodies) with their properties and indices.

- `data_clean(input_path, legacy=True, objs=None, no_unlabeled=True, save=False)`: Processes the raw CSV data into a more usable format, optionally filtering out specific objects or unlabeled markers.

Example usage:
```python
from rofunc.devices.optitrack import get_objects, data_clean

input_path = "/path/to/optitrack/data"
objs, meta = get_objects(input_path)
data = data_clean(input_path, legacy=False, objs=objs)[0]
```

Sources: [rofunc/devices/optitrack/process.py:38-102](), [rofunc/devices/optitrack/process.py:103-169]()

### Visualizing OptiTrack Data

Rofunc provides visualization tools for OptiTrack data:

- `visualize_objects(parent_dir, objs, meta, show_markers=True, save_gif=False, scale='', up_axis='Y')`: Creates an interactive 3D visualization of the motion capture data, showing both rigid bodies and markers.

The visualization is interactive, allowing for pause/resume with keyboard input and supports different scaling options to properly display the data.

Sources: [rofunc/devices/optitrack/visualize.py:27-151]()

## Motion Retargeting

Motion retargeting is the process of transferring motion from one skeleton structure to another, which is crucial for applying human motion capture to robotic systems.

```mermaid
flowchart TD
    subgraph RetargetProcess["Motion Retargeting Process"]
        Source["Source Motion\n(Human MoCap)"] --> Config["Retargeting Config"]
        Source --> Retargeting["motion_retargeting()"]
        Config --> Retargeting
        Retargeting --> ProjectJoints["Joint Projection\nProcess DOFs"]
        ProjectJoints --> AdjustRoot["Root Position\nAdjustment"] 
        AdjustRoot --> Output["Target Motion\n(Robot-specific)"]
        Output --> SimRun["_run_sim()\nVerification"]
    end
```

Sources: [rofunc/utils/datalab/poselib/robot_utils/HOTU/optitrack_fbx_to_hotu_npy.py:262-360](), [rofunc/utils/datalab/poselib/robot_utils/UnitreeH1/optitrack_fbx_to_h1_npy.py:103-200]()

### Retargeting Workflow

The typical workflow for motion retargeting includes:

1. **Import FBX Motion**: Convert FBX motion capture data into a `SkeletonMotion` object
2. **Configure Retargeting**: Set up joint mapping, scaling, and rotation offset
3. **Perform Retargeting**: Apply mapping to transform source motion to target skeleton
4. **Process Joints**: Handle special cases like 1-DOF joints (elbows, knees)
5. **Adjust Root Position**: Ensure the skeleton is properly positioned (e.g., feet on ground)
6. **Simulation Verification**: Run the motion in a physics simulator to verify

Sources: [rofunc/utils/datalab/poselib/robot_utils/HOTU/optitrack_fbx_to_hotu_npy.py:202-360]()

### Robot-Specific Retargeting

Rofunc supports retargeting to various robot platforms, each with customized joint mappings:

| Robot Platform | Key Features | Source File |
|----------------|--------------|-------------|
| HOTU Humanoid | Full humanoid with optional QB Hand | [optitrack_fbx_to_hotu_npy.py]() |
| Unitree H1 | Humanoid with specific joint structure | [optitrack_fbx_to_h1_npy.py]() |
| Bruce | Specialized humanoid platform | [optitrack_fbx_to_bruce_npy.py]() |
| ZJU Humanoid | ZJU's humanoid robot structure | [optitrack_fbx_to_zju_npy.py]() |
| Walker | Non-humanoid walker configuration | [optitrack_fbx_to_walker_npy.py]() |

Each retargeting script follows a similar pattern but contains platform-specific joint mappings and post-processing steps.

Example of a joint mapping configuration:
```python
"joint_mapping": {  # Left: Optitrack, Right: MJCF
    "Skeleton_Hips": "pelvis",
    "Skeleton_LeftUpLeg": "left_thigh",
    "Skeleton_LeftLeg": "left_shin",
    "Skeleton_LeftFoot": "left_foot",
    "Skeleton_RightUpLeg": "right_thigh",
    "Skeleton_RightLeg": "right_shin",
    "Skeleton_RightFoot": "right_foot",
    # ... more joints ...
}
```

Sources: [rofunc/utils/datalab/poselib/robot_utils/HOTU/optitrack_fbx_to_hotu_npy.py:384-441](), [rofunc/utils/datalab/poselib/robot_utils/UnitreeH1/optitrack_fbx_to_h1_npy.py:219-283](), [rofunc/utils/datalab/poselib/robot_utils/Bruce/optitrack_fbx_to_bruce_npy.py:194-258]()

### Joint Projection for 1-DOF Joints

A critical step in retargeting is handling joints that have fewer degrees of freedom in the target system than the source. For example, converting 3-DOF joints from motion capture to 1-DOF joints in robots:

```mermaid
flowchart LR
    subgraph ProjectJoints["Joint Projection Process"]
        ElbowCalc["Calculate\nElbow Angle"] --> Decompose["Decompose\nRotation"]
        Decompose --> OneDOF["Extract 1-DOF\nComponent"]
        OneDOF --> Propagate["Propagate Remaining\nRotation to Parent"]
    end
```

This process is handled by functions like `_project_joints()` which:
1. Calculates joint angles based on relative positions of parent, joint, and child
2. Creates a simplified rotation representing just the 1-DOF movement
3. Propagates any remaining rotation to parent joints with more DOFs

Sources: [rofunc/utils/datalab/poselib/robot_utils/HOTU/optitrack_fbx_to_hotu_npy.py:35-197]()

## Simulation Verification

After retargeting, motion is verified in a physics simulator:

```mermaid
flowchart TD
    subgraph SimProcess["Simulation Verification Process"]
        Motion["Retargeted Motion\n(SkeletonMotion)"] --> ExtractStates["Extract Global Positions\nand Rotations"]
        ExtractStates --> RootState["Prepare Root State\n(position, rotation, velocity)"]
        ExtractStates --> LinkStates["Prepare Link States"]
        RootState --> RunSim["RobotSim.run_traj_multi_rigid_bodies()"]
        LinkStates --> RunSim
        RunSim --> DOFStates["DOF States\n(.npy file)"]
    end
```

The simulation verification:
1. Extracts global positions and rotations from the retargeted motion
2. Prepares root state including position, rotation, and velocities
3. Sets up link states for all robot parts
4. Runs a physics simulation using `RobotSim.run_traj_multi_rigid_bodies()`
5. Captures and saves resulting DOF states

The output DOF states can be used directly for robot control or as reference for learning algorithms.

Sources: [rofunc/utils/datalab/poselib/robot_utils/HOTU/optitrack_fbx_to_hotu_npy.py:36-129](), [rofunc/utils/datalab/poselib/robot_utils/UnitreeH1/optitrack_fbx_to_h1_npy.py:36-100]()

## Complete Workflow Example

Below is an example of the complete motion capture processing workflow from import to robot execution:

```mermaid
flowchart LR
    subgraph MoCapWorkflow["Complete MoCap Processing Workflow"]
        FBX["FBX File\nImport"] --> MotionObj["SkeletonMotion\nObject"] 
        MotionObj --> SourceTPose["Source TPose\nReference"]
        TargetTPose["Target TPose\nReference"] --> Retarget["motion_retargeting()"]
        SourceTPose --> Retarget
        JointMap["Joint Mapping\nConfiguration"] --> Retarget
        MotionObj --> Retarget
        Retarget --> Project["Joint Projection\n(_project_joints())"]
        Project --> AdjustPose["Pose Adjustment\n(ground contact, etc.)"]
        AdjustPose --> SaveMotion["Save Motion\n(.npy file)"]
        AdjustPose --> SimVerify["Simulation\nVerification"]
        SimVerify --> SaveDOF["Save DOF States\n(.npy file)"]
        SaveMotion --> RLTraining["RL Training\nReference"]
        SaveDOF --> RobotControl["Robot Control\nExecution"]
    end
```

This workflow shows the entire process from importing FBX motion capture files to generating robot control signals, highlighting how the motion data can be used both for reinforcement learning and direct robot control.

Sources: [rofunc/utils/datalab/poselib/robot_utils/HOTU/optitrack_fbx_to_hotu_npy.py:363-442]()

---

# Page: ZED Camera Tools

# ZED Camera Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/data_collection/bob_visualize.py](examples/data_collection/bob_visualize.py)
- [examples/data_collection/emg_record.py](examples/data_collection/emg_record.py)
- [rofunc/devices/zed/__init__.py](rofunc/devices/zed/__init__.py)
- [rofunc/devices/zed/export.py](rofunc/devices/zed/export.py)
- [rofunc/devices/zed/playback.py](rofunc/devices/zed/playback.py)
- [rofunc/devices/zed/record.py](rofunc/devices/zed/record.py)

</details>



This page documents the ZED Camera tools within Rofunc, which provide functionality for recording, exporting, and playing back data from Stereolabs ZED stereo cameras. These tools are essential for collecting visual and depth data that can be used for robot learning, particularly in multi-modal data collection scenarios. For information about other data collection methods like Motion Capture or EMG, see [Motion Capture Processing](#4.1) and [EMG Data Collection](#4.3).

## Overview

The ZED Camera Tools module consists of three main components:

1. **Record** - Tools for recording data from multiple ZED cameras simultaneously
2. **Export** - Utilities for converting SVO files to various formats
3. **Playback** - Functions for viewing and extracting frames from SVO recordings

### System Architecture

```mermaid
flowchart TD
    User["User"] --> |"record(root_dir, exp_name)"| RecordModule["record.py"]
    User --> |"export(filepath, mode)"| ExportModule["export.py"]
    User --> |"playback(filepath)"| PlaybackModule["playback.py"]
    
    RecordModule --> |creates| SVOFiles["SVO Files (.svo)"]
    SVOFiles --> ExportModule
    SVOFiles --> PlaybackModule
    
    ExportModule --> |"mode 0,1"| AVIVideos["AVI Videos"]
    ExportModule --> |"mode 2,3,4"| ImageSequences["Image Sequences (.png)"]
    ExportModule --> |creates| TimeTable["Time Table (.txt)"]
    
    PlaybackModule --> |displays| LiveView["Live View Window"]
    PlaybackModule --> |"key='s'"| SavedFrames["Saved Frames (.png)"]
    PlaybackModule --> |"key='q'"| ExitPlayback["Exit Playback"]
```

Sources: [rofunc/devices/zed/__init__.py](), [rofunc/devices/zed/record.py](), [rofunc/devices/zed/export.py](), [rofunc/devices/zed/playback.py]()

## Recording with ZED Cameras

The recording module enables capturing data from multiple ZED cameras simultaneously, saving the output in SVO format (Stereolabs' proprietary video format).

### Recording Process Flow

```mermaid
sequenceDiagram
    participant User
    participant RecordModule as "record.py"
    participant ZEDCamera as "ZED Camera SDK"
    participant FileSystem as "File System"
    
    User->>RecordModule: Call record(root_dir, exp_name)
    RecordModule->>RecordModule: Check if folder exists
    RecordModule->>ZEDCamera: Get device list
    ZEDCamera-->>RecordModule: Return camera list
    loop For each camera
        RecordModule->>ZEDCamera: Open camera
        RecordModule->>ZEDCamera: Get intrinsic parameters
        RecordModule->>FileSystem: Log parameters to parameter.log
        RecordModule->>RecordModule: Create recording thread
    end
    loop For each camera thread
        RecordModule->>ZEDCamera: enable_recording
        loop Until interrupted
            RecordModule->>ZEDCamera: grab frame
            ZEDCamera->>FileSystem: Write frame to SVO
        end
    end
    User->>RecordModule: Send interrupt signal (Ctrl+C)
    RecordModule->>ZEDCamera: disable_recording and close
```

Sources: [rofunc/devices/zed/record.py]()

### Usage

To record data from ZED cameras, use the `record` function with the following parameters:

- `root_dir`: The root directory where recordings will be saved
- `exp_name`: The name of the experiment (folder will be created)

Example:
```python
import rofunc as rf

root_dir = '/path/to/recordings'
exp_name = 'experiment_001'

rf.zed.record(root_dir, exp_name)
```

The function automatically:
1. Creates a directory structure
2. Detects all connected ZED cameras
3. Logs intrinsic parameters for each camera
4. Records data from all cameras in parallel
5. Saves the recordings as SVO files

Sources: [rofunc/devices/zed/record.py:68-143]()

### Camera Intrinsic Parameters

During recording, the system logs the following camera parameters:

| Parameter | Description |
|-----------|-------------|
| Serial Number | Unique identifier for the camera |
| Focal Length | Focal length in pixels (fx, fy) |
| Principal Point | Principal point in pixels (cx, cy) |
| Radial Distortion | Radial distortion coefficients (k1, k2, k3) |
| Tangential Distortion | Tangential distortion coefficients (p1, p2) |
| Translation | Translation vector between stereo cameras |

These parameters are essential for accurate 3D reconstruction and are stored in a `parameter.log` file alongside the recordings.

Sources: [rofunc/devices/zed/record.py:11-36](), [rofunc/devices/zed/record.py:121-128]()

## Exporting ZED Camera Data

The export module provides utilities for converting SVO files to more commonly used formats including AVI videos and image sequences.

### Export Modes

The `export` function supports five different export modes:

| Mode | Value | Description | Output |
|------|-------|-------------|--------|
| LEFT_AND_RIGHT (video) | 0 | Export left and right camera views as video | Single AVI file |
| LEFT_AND_DEPTH (video) | 1 | Export left camera view and depth map as video | Single AVI file |
| LEFT_AND_RIGHT (images) | 2 | Export left and right camera views as image sequence | PNG files |
| LEFT_AND_DEPTH (images) | 3 | Export left camera view and depth map as image sequence | PNG files |
| LEFT_AND_DEPTH_16 (images) | 4 | Export left camera view and 16-bit depth map as image sequence | PNG files |

Sources: [rofunc/devices/zed/export.py:11-15](), [rofunc/devices/zed/export.py:46-62]()

### Export Process Flow

```mermaid
flowchart TD
    Start["export(filepath, mode)"] --> SetupParams["Set up export parameters"]
    SetupParams --> OpenSVO["Open SVO file"]
    OpenSVO --> CheckVideoMode{"Output as video?"}
    
    CheckVideoMode -->|"Yes (mode 0,1)"| SetupVideo["Setup video writer"]
    CheckVideoMode -->|"No (mode 2,3,4)"| CreateDir["Create output directory"]
    
    SetupVideo --> GrabLoop["Grab frame loop"]
    CreateDir --> GrabLoop
    
    GrabLoop --> RetrieveImage["Retrieve left image"]
    RetrieveImage --> RetrieveSecond{"Retrieve second image"}
    
    RetrieveSecond -->|"LEFT_AND_RIGHT"| GetRightImage["Get right image"]
    RetrieveSecond -->|"LEFT_AND_DEPTH"| GetDepthImage["Get depth view"]
    RetrieveSecond -->|"LEFT_AND_DEPTH_16"| GetDepthMeasure["Get depth measure"]
    
    GetRightImage --> SaveData["Save data"]
    GetDepthImage --> SaveData
    GetDepthMeasure --> SaveData
    
    SaveData --> CheckVideo{"Is video output?"}
    CheckVideo -->|"Yes"| WriteVideo["Write to video"]
    CheckVideo -->|"No"| SaveImages["Save as PNG images"]
    
    WriteVideo --> Continue{"End of SVO?"}
    SaveImages --> TimeTable["Save timestamp data"]
    TimeTable --> Continue
    
    Continue -->|"No"| GrabLoop
    Continue -->|"Yes"| CleanUp["Close resources"]
    CleanUp --> End["Return"]
```

Sources: [rofunc/devices/zed/export.py:24-193]()

### Usage

To export a single SVO file:

```python
import rofunc as rf

filepath = '/path/to/recording.svo'
mode = 1  # LEFT_AND_DEPTH video mode

rf.zed.export(filepath, mode)
```

For batch processing multiple SVO files:

```python
import rofunc as rf

directory = '/path/to/recordings'
mode_list = [0, 3]  # Export as LEFT_AND_RIGHT video and LEFT_AND_DEPTH images
core_num = 4  # Number of parallel processes

rf.zed.export_batch(directory, all_mode=False, mode_lst=mode_list, core_num=core_num)
```

Sources: [rofunc/devices/zed/export.py:200-222]()

### Output Structure

When exporting an SVO file (e.g., `recording.svo`), the system creates:

1. A directory named `recording_export/`
2. Depending on the mode:
   - AVI file (e.g., `left_and_depth.avi`)
   - Or subdirectory (e.g., `left_and_depth_img_seq/`) containing image sequences
3. A `time_table.txt` file with timestamp information for each frame

Sources: [rofunc/devices/zed/export.py:42-72](), [rofunc/devices/zed/export.py:183-186]()

## Playback and Review

The playback module provides functionality for viewing SVO recordings and extracting individual frames.

### Playback Controls

During playback, the following controls are available:

| Key | Action |
|-----|--------|
| s | Save the current frame as a PNG image |
| q | Quit the playback |

Sources: [rofunc/devices/zed/playback.py:27-29]()

### Playback Process Flow

```mermaid
flowchart TD
    Start["playback(filepath)"] --> OpenSVO["Open SVO file"]
    OpenSVO --> GrabLoop["Grab frame loop"]
    GrabLoop --> RetrieveImage["Retrieve image"]
    RetrieveImage --> DisplayImage["Display image using OpenCV"]
    DisplayImage --> CheckKey["Check keyboard input"]
    
    CheckKey -->|"key = 's'"| SaveFrame["Save current frame"]
    CheckKey -->|"key = 'q'"| EndLoop["End loop"]
    CheckKey -->|"other key"| GrabLoop
    
    SaveFrame --> GrabLoop
    EndLoop --> DisplayInfo["Offer to display camera info"]
    DisplayInfo --> End["Return"]
```

Sources: [rofunc/devices/zed/playback.py:8-43]()

### Usage

To play back an SVO recording:

```python
import rofunc as rf

filepath = '/path/to/recording.svo'
rf.zed.playback(filepath)
```

When saving frames during playback, they are stored in a directory named `recording_saving_img/` with sequential numbering.

Sources: [rofunc/devices/zed/playback.py:8-43](), [rofunc/devices/zed/playback.py:72-89]()

## Integration with Rofunc Workflow

The ZED Camera Tools are designed to integrate with other Rofunc components, particularly in multi-modal data collection scenarios.

### Typical Data Collection Workflow

```mermaid
flowchart LR
    RecordZED["ZED Camera Recording"] --> SVOFiles["SVO Files"]
    RecordMotionCapture["Motion Capture"] --> MCAPFiles["Motion Files"]
    RecordEMG["EMG Sensors"] --> EMGFiles["EMG Data"]
    
    SVOFiles --> ExportZED["ZED Export"]
    ExportZED --> ImageSequences["Image Sequences"]
    
    ImageSequences --> DataFusion["Multi-Modal Data Fusion"]
    MCAPFiles --> DataFusion
    EMGFiles --> DataFusion
    
    DataFusion --> Training["Learning Algorithms (RofuncML/RL/IL)"]
    Training --> Deployment["Robot Deployment"]
```

Sources: [rofunc/devices/zed/__init__.py]()

## Technical Implementation Details

The ZED Camera Tools are built on top of the Stereolabs ZED SDK (imported as `pyzed.sl`). The main classes and methods from the SDK used include:

| SDK Component | Description |
|---------------|-------------|
| `sl.Camera` | Main camera interface |
| `sl.InitParameters` | Camera initialization parameters |
| `sl.RuntimeParameters` | Parameters for runtime grabbing |
| `sl.RecordingParameters` | Parameters for recording to SVO |
| `sl.Mat` | Container for image data |
| `sl.VIEW` | Enum for different view types (LEFT, RIGHT, DEPTH) |
| `sl.MEASURE` | Enum for measurement data types (DEPTH) |

The implementation uses multi-threading to handle multiple cameras simultaneously and multiprocessing for batch export operations.

Sources: [rofunc/devices/zed/record.py:48-65](), [rofunc/devices/zed/export.py:196-199]()

---

# Page: EMG Data Collection

# EMG Data Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rofunc/devices/emg/__init__.py](rofunc/devices/emg/__init__.py)
- [rofunc/devices/emg/record.py](rofunc/devices/emg/record.py)
- [rofunc/devices/emg/record_and_process_online.py](rofunc/devices/emg/record_and_process_online.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Electromyography (EMG) data collection capabilities in the Rofunc framework. It covers the tools and methods available for interfacing with Delsys Trigno wireless EMG systems, recording EMG signals, and processing the data. For information about other data collection methods such as motion capture or camera-based approaches, see [Motion Capture Processing](#4.1) and [ZED Camera Tools](#4.2).

## System Overview

Electromyography (EMG) is a technique for evaluating and recording the electrical activity produced by skeletal muscles. In the context of robot learning, EMG data can be valuable for understanding human muscle activation patterns during demonstrations, which can then be used to improve robot motion generation or control.

```mermaid
graph TD
    subgraph "EMG Data Collection System"
        TrignoHardware["Delsys Trigno\nWireless EMG System"]
        TrignoEMG["TrignoEMG Interface\n(pytrigno)"]
        Recording["Recording Module\n(record.py)"]
        Processing["Processing Module\n(export.py)"]
        RealTimeSystem["Real-time Processing\n(record_and_process_online.py)"]
        StoredData["Stored EMG Data\n(.npy files)"]
    end
    
    TrignoHardware -->|"Raw EMG signals"| TrignoEMG
    TrignoEMG -->|"Digital EMG data"| Recording
    TrignoEMG -->|"Digital EMG data"| RealTimeSystem
    Recording -->|"Save raw data"| StoredData
    RealTimeSystem -->|"Producer thread"| Processing
    Processing -->|"Filtered data"| RobotControl["Robot Control\n(optional)"]
```

Sources: [rofunc/devices/emg/record.py](), [rofunc/devices/emg/record_and_process_online.py]()

## Core Components

### TrignoEMG Interface

The `TrignoEMG` class provided by the `pytrigno` module serves as the interface between the Python code and the Delsys Trigno hardware. It handles the communication protocol and data acquisition from the EMG sensors.

### Recording Module

The recording module provides functionality to capture and save EMG data from multiple channels simultaneously.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant RecordFunc as "record() function"
    participant TrignoEMG as "TrignoEMG Interface"
    participant Storage as "File Storage"
    
    User->>RecordFunc: "Call with host, channels, duration"
    RecordFunc->>TrignoEMG: "Initialize(channel_range, samples_per_read)"
    RecordFunc->>TrignoEMG: "set_channel_range()"
    RecordFunc->>TrignoEMG: "start()"
    loop For each batch
        RecordFunc->>TrignoEMG: "read()"
        TrignoEMG-->>RecordFunc: "Raw EMG data"
        RecordFunc->>RecordFunc: "Add timestamp"
        RecordFunc->>RecordFunc: "Append to data_sensor"
    end
    RecordFunc->>TrignoEMG: "stop()"
    RecordFunc->>RecordFunc: "Reshape data"
    RecordFunc->>Storage: "Save as .npy file"
```

Sources: [rofunc/devices/emg/record.py:9-43]()

### Real-time Processing System

The real-time processing system uses a producer-consumer pattern to continuously record and process EMG data without interruptions.

```mermaid
graph TD
    subgraph "Producer-Consumer Architecture"
        Producer["Producer Thread\n(Device Interface)"]
        Queue["Shared Queue"]
        Consumer["Consumer Thread\n(Data Processing)"]
    end
    
    TrignoEMG["TrignoEMG\nInterface"] -->|"raw EMG data"| Producer
    Producer -->|"put data"| Queue
    Queue -->|"get data"| Consumer
    Consumer -->|"process_all_channels()"| ProcessedData["Processed EMG Data\n(filtered, cleaned, normalized)"]
```

Sources: [rofunc/devices/emg/record_and_process_online.py:17-53]()

## Recording EMG Data

The primary function for recording EMG data is the `record()` function in [rofunc/devices/emg/record.py:9-43](). This function handles communication with the Delsys Trigno wireless EMG system and provides a straightforward way to acquire and save EMG data.

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| host | str | IP address of the machine running Delsys Trigno Control Utility |
| n | int | Number of EMG channels to record from |
| samples_per_read | int | Number of samples to read in each batch |
| t | int | Number of batches to read (total samples = t × samples_per_read) |
| root_path | str | Directory path for saving the data |
| exp_name | str | Filename for the saved data (without extension) |

### Recording Process

1. Initialize the `TrignoEMG` interface with the specified host and samples_per_read
2. Set the channel range to record from (0 to n-1)
3. Start the data acquisition
4. For each batch:
   - Read raw EMG data and convert to microvolts (×1e6)
   - Add a timestamp to the data
   - Append to the data collection array
5. Stop the data acquisition
6. Reshape the data to a consistent format
7. Save the data as a NumPy (.npy) file

The saved data array has dimensions (total_samples, n+1) where the first column contains the timestamps and the remaining n columns contain the EMG data from each channel.

Sources: [rofunc/devices/emg/record.py:9-43]()

## Real-time EMG Processing

For applications that require real-time EMG data processing, the framework provides a producer-consumer architecture implemented in [rofunc/devices/emg/record_and_process_online.py]().

### Producer Thread

The producer thread:
- Connects to the Delsys Trigno EMG system
- Continuously reads data from the specified channels
- Places the raw data into a shared queue

### Consumer Thread

The consumer thread:
- Takes data from the shared queue
- Processes the data using the `process_all_channels()` function
- The processing includes:
  - Filtering the data
  - Cleaning the data
  - Normalizing by Maximum Voluntary Contraction (MVC)
  - Computing absolute values

This architecture allows for continuous recording and processing of EMG data without delays or data loss.

Sources: [rofunc/devices/emg/record_and_process_online.py:17-53]()

## Example Usage

### Basic EMG Recording

```python
from rofunc.devices.emg import record

# Parameters
host = '192.168.1.100'  # IP address of the Trigno system
n_channels = 4          # Number of EMG channels
samples_per_read = 200  # Samples per read batch
duration = 100          # Number of batches to record
save_path = '/path/to/save/directory'
experiment_name = 'my_emg_recording'

# Record EMG data
record(host, n_channels, samples_per_read, duration, save_path, experiment_name)
```

### Real-time Processing

To use the real-time processing system, you would run the `record_and_process_online.py` script:

```bash
python -m rofunc.devices.emg.record_and_process_online -a 192.168.1.100
```

This will start both the producer and consumer threads, continuously recording and processing EMG data from the specified host.

Sources: [rofunc/devices/emg/record.py:9-43](), [rofunc/devices/emg/record_and_process_online.py:56-65]()

## Integration with Other Systems

The EMG data collection system is designed to be used alongside other data collection methods in the Rofunc framework, such as motion capture and camera-based systems. The collected EMG data can be used for:

1. Analyzing human muscle activation patterns during demonstrations
2. Developing models that map EMG signals to robot actions
3. Creating more natural human-robot interaction systems
4. Validating robot motion generation by comparing muscle activations

For multimodal data collection combining EMG with other sensor types, the data can be synchronized using the timestamps included in the recorded EMG data.

Sources: [rofunc/devices/emg/record.py:31-34]()

## Technical Requirements

To use the EMG data collection functionality in Rofunc, you need:

1. A Delsys Trigno wireless EMG system connected to a computer
2. Delsys Trigno Control Utility software installed and running on the computer
3. Network connectivity between your code and the computer running the Trigno Control Utility
4. The Python NumPy library installed

The system has been designed to work with remote EMG hardware, allowing the code to run on a different machine than the one connected to the EMG system.

Sources: [rofunc/devices/emg/record.py:10-14]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [examples/robolab/example_ergo_manip.py](examples/robolab/example_ergo_manip.py)
- [requirements.txt](requirements.txt)
- [rofunc/__init__.py](rofunc/__init__.py)
- [rofunc/config/utils.py](rofunc/config/utils.py)
- [rofunc/utils/oslab/path.py](rofunc/utils/oslab/path.py)
- [rofunc/utils/robolab/kinematics/kinpy_utils.py](rofunc/utils/robolab/kinematics/kinpy_utils.py)
- [rofunc/utils/robolab/kinematics/pytorch_kinematics_utils.py](rofunc/utils/robolab/kinematics/pytorch_kinematics_utils.py)
- [rofunc/utils/visualab/trajectory.py](rofunc/utils/visualab/trajectory.py)
- [rofunc/utils/visualab/utils.py](rofunc/utils/visualab/utils.py)
- [setup.py](setup.py)
- [tests/test_tpgmm.py](tests/test_tpgmm.py)
- [tests/test_tpgmm_bi.py](tests/test_tpgmm_bi.py)
- [tests/test_tpgmr.py](tests/test_tpgmr.py)

</details>



## Purpose and Scope

The Utilities system in Rofunc provides a comprehensive set of supporting modules and functions that enable robot learning, data processing, visualization, and manipulation. This system serves as the foundation for many core functionalities in the Rofunc framework, offering reusable components across different parts of the framework.

The main modules in the Utilities system include:

1. `visualab` - Visualization tools for trajectories, frames, and data
2. `robolab` - Robotics utilities for kinematics, coordinate transformations, and ergonomics
3. `datalab` - Data processing utilities for generation and manipulation of data
4. `logger` - Logging utilities for tracking and debugging
5. `oslab` - Operating system utilities for path management and package handling
6. `maniplab` - Manipulation utilities for robot manipulation tasks

For information about specific learning methods implemented using these utilities, see [Learning Framework](#2).

## System Architecture

The following diagram illustrates the main components of the Utilities system and their relationships:

```mermaid
graph TD
    subgraph "Utils"["Utilities System"]
        Visualab["visualab"]
        Robolab["robolab"]
        Datalab["datalab"]
        Logger["logger"]
        OSlab["oslab"]
        Maniplab["maniplab"]
    end

    Visualab --> |"provides"| VisFunctions["Trajectory plotting\nFrame visualization"]
    Robolab --> |"provides"| KinematicsUtils["IK solvers\nCoordinate transforms\nErgonomics"]
    Datalab --> |"provides"| DataUtils["Data generators\nPrimitives"]
    OSlab --> |"provides"| PathUtils["Path management\nPackage utilities"]
    Logger --> |"provides"| LogUtils["Formatted logging"]
    Maniplab --> |"provides"| ManipUtils["FK calculation\nManipulability analysis"]

    Visualab -.-> |"uses"| Robolab
    Robolab -.-> |"uses"| OSlab
    Datalab -.-> |"uses"| Visualab
    Maniplab -.-> |"uses"| Visualab
    Maniplab -.-> |"uses"| Robolab
```

Sources: [rofunc/__init__.py:18-26](), [rofunc/utils/visualab/trajectory.py:15-193](), [rofunc/utils/visualab/utils.py:15-276](), [rofunc/utils/oslab/path.py:15-89]()

## Integration with Rofunc Framework

The Utilities system integrates with other components of the Rofunc framework:

```mermaid
graph TD
    subgraph "RofuncFramework"["Rofunc Framework"]
        Learning["Learning Algorithms"]
        Simulation["Simulation"]
        DataCollection["Data Collection"]
        PlanningControl["Planning & Control"]
        Utils["Utilities"]
    end
    
    Learning --> |"uses"| Utils
    Simulation --> |"uses"| Utils
    DataCollection --> |"uses"| Utils
    PlanningControl --> |"uses"| Utils
    
    subgraph "Utils"["Utilities"]
        Visualab["visualab"]
        Robolab["robolab"]
        Datalab["datalab"]
        Logger["logger"]
        OSlab["oslab"]
        Maniplab["maniplab"]
    end
    
    Learning --> |"visualizes results"| Visualab
    Learning --> |"processes data"| Datalab
    Learning --> |"logs progress"| Logger
    
    Simulation --> |"uses kinematics"| Robolab
    Simulation --> |"visualizes state"| Visualab
    
    DataCollection --> |"processes data"| Datalab
    DataCollection --> |"visualizes data"| Visualab
    
    PlanningControl --> |"uses kinematics"| Robolab
    PlanningControl --> |"visualizes trajectories"| Visualab
```

Sources: [rofunc/__init__.py:18-28](), [setup.py:14-60]()

## Visualization Tools (visualab)

The `visualab` module provides tools for visualizing trajectories, coordinate frames, and other data. It is used throughout the Rofunc framework for debugging, analysis, and presentation of results.

### Trajectory Visualization

The primary trajectory visualization components include:

| Function | Description |
|----------|-------------|
| `traj_plot()` | High-level function that automatically selects between 2D and 3D plotting based on input data |
| `traj_plot2d()` | Plots 2D trajectories with start/end points and optional legends |
| `traj_plot3d()` | Plots 3D trajectories with optional orientation visualization |

Example usage:
```python
import rofunc as rf
import numpy as np

# 2D trajectory
data_2d = [np.array([[0, 0], [1, 1], [2, 3]]), 
           np.array([[0, 0], [1, 2], [4, 2]])]
fig = rf.visualab.traj_plot(data_2d, legend='2D Trajectory')

# 3D trajectory with orientation
data_3d = [np.array([[0, 0, 0, 1, 0, 0, 0], [1, 1, 1, 0, 1, 0, 0]])]
fig = rf.visualab.traj_plot(data_3d, legend='3D Trajectory', ori=True)
```

Sources: [rofunc/utils/visualab/trajectory.py:30-193]()

### Frame Visualization

The module also provides utilities for visualizing coordinate frames:

| Function/Class | Description |
|----------------|-------------|
| `set_axis()` | Configures a matplotlib 3D axis with appropriate ranges and labels |
| `plot_basis()` | Plots coordinate frame (basis vectors) at a specified position with a given rotation |
| `Frame` | Class representing a coordinate frame for visualization |
| `make_3d_axis()` | Creates a new 3D axis with configurable parameters |

Sources: [rofunc/utils/visualab/utils.py:28-276]()

## Robotics Utilities (robolab)

The `robolab` module provides utilities for robotics applications, including kinematics, coordinate transformations, and ergonomics.

### Kinematics

```mermaid
graph TD
    subgraph "Kinematics"["Kinematics Framework"]
        BuildChain["build_chain_from_model()"]
        IK["InverseKinematics"]
        PseudoInvIK["PseudoInverseIK"]
        PseudoInvSVDIK["PseudoInverseIKWithSVD"]
        LineSearch["LineSearch"]
        BacktrackLS["BacktrackingLineSearch"]
        IKSolution["IKSolution"]
    end
    
    BuildChain --> |"creates"| Chain["Robot Kinematic Chain"]
    IK --> |"parent class of"| PseudoInvIK
    PseudoInvIK --> |"parent class of"| PseudoInvSVDIK
    LineSearch --> |"parent class of"| BacktrackLS
    IK --> |"uses"| LineSearch
    IK --> |"returns"| IKSolution
    Chain --> |"used by"| IK
```

The kinematics utilities include:

- `build_chain_from_model()`: Creates a kinematic chain from URDF or MuJoCo XML files
- `InverseKinematics`: Base class for inverse kinematics solvers
- `PseudoInverseIK`: Implementation using the pseudo-inverse method
- `PseudoInverseIKWithSVD`: Enhanced implementation using SVD for better numerical stability

Sources: [rofunc/utils/robolab/kinematics/pytorch_kinematics_utils.py:1-476](), [rofunc/utils/robolab/kinematics/kinpy_utils.py:1-29]()

### Coordinate Transformations

The coordinate transformation utilities provide tools for working with different coordinate representations including:

- Homogeneous transformation matrix conversions
- Rotation matrix validation
- Quaternion operations

Sources: [rofunc/utils/visualab/trajectory.py:124-133]()

### Ergonomics

The ergonomics utilities provide tools for assessing human or robot postures:

```mermaid
graph TD
    subgraph "Ergonomics"["Ergonomics Framework"]
        UADegree["UpperArmDegree"]
        LADegree["LADegrees"]
        TrunkDegree["TrunkDegree"]
        UAREBA["UAREBA"]
        LAREBA["LAREBA"]
        TrunkREBA["TrunkREBA"]
    end
    
    UADegree --> |"calculates"| UAAngles["Upper Arm Angles"]
    LADegree --> |"calculates"| LAAngles["Lower Arm Angles"]
    TrunkDegree --> |"calculates"| TrunkAngles["Trunk Angles"]
    
    UAAngles --> |"assessed by"| UAREBA
    LAAngles --> |"assessed by"| LAREBA
    TrunkAngles --> |"assessed by"| TrunkREBA
    
    UAREBA --> |"produces"| REBAScores["REBA Scores"]
    LAREBA --> |"produces"| REBAScores
    TrunkREBA --> |"produces"| REBAScores
```

As shown in the example code, these tools can evaluate ergonomic metrics from skeleton positions.

Sources: [examples/robolab/example_ergo_manip.py:34-69]()

## Data Processing Utilities (datalab)

The `datalab` module provides utilities for generating and processing data for machine learning:

```mermaid
graph LR
    subgraph "Datalab"["Data Processing"]
        DataGen["data_generator"]
        Primitive["primitive"]
    end
    
    subgraph "DataGen"["Data Generation"]
        BezierDemo["multi_bezier_demos()"]
        DrawArc["draw_arc()"]
    end
    
    subgraph "ML"["Machine Learning"]
        TPGMM["TPGMM"]
        TPGMR["TPGMR"]
        TPGMMBi["TPGMMBi"]
        TPGMM_RPCtrl["TPGMM_RPCtrl"]
    end
    
    DataGen --> |"feeds"| ML
    Primitive --> |"used by"| ML
```

Key components include:

- Data generation functions (`multi_bezier_demos()`, `draw_arc()`) for creating synthetic demonstration data
- Machine learning classes for Task-Parameterized Gaussian Mixture Models (TPGMM) and related methods

Sources: [tests/test_tpgmm.py:1-102](), [tests/test_tpgmr.py:1-39](), [tests/test_tpgmm_bi.py:1-65]()

## OS Utilities (oslab)

The `oslab` module provides utilities for operating system related tasks:

| Function | Description |
|----------|-------------|
| `get_rofunc_path()` | Returns the path to the Rofunc package or a specific subdirectory |
| `check_package_exist()` | Checks if a Python package is installed and installs it if not |
| `is_absl_path()` | Determines if a path is absolute |
| `check_ckpt_exist()` | Checks if a checkpoint file exists in the pre-trained models directory |

Sources: [rofunc/utils/oslab/path.py:16-89]()

## Configuration Utilities (config)

The configuration utilities provide tools for loading and managing configuration files using Hydra:

| Function | Description |
|----------|-------------|
| `get_config()` | Loads configuration files for various Rofunc components |
| `get_sim_config()` | Loads simulator-specific configuration files |
| `print_config()` | Displays configuration in a readable format |
| `omegaconf_to_dict()` | Converts OmegaConf configurations to Python dictionaries |
| `dict_to_omegaconf()` | Converts Python dictionaries to OmegaConf configurations |

Sources: [rofunc/config/utils.py:16-708]()

## Example Use Cases

### Trajectory Visualization and Analysis

```python
import rofunc as rf
import numpy as np
import matplotlib.pyplot as plt

# Create 3D trajectory data
trajectory = np.array([
    [0, 0, 0, 1, 0, 0, 0],  # x,y,z,qw,qx,qy,qz
    [1, 1, 1, 0.9, 0.1, 0, 0],
    [2, 2, 2, 0.8, 0.2, 0, 0]
])

# Plot trajectory with orientation frames
fig = rf.visualab.traj_plot3d([trajectory], legend="Robot Path", ori=True)
plt.show()

# Save the figure
rf.visualab.save_img(fig, save_dir="./figures", fig_name="robot_trajectory")
```

### Inverse Kinematics Solving

```python
import rofunc as rf
import torch
import numpy as np

# Load robot model
chain = rf.robolab.kinematics.build_chain_from_model("robot.urdf")

# Create IK solver with regularization and line search
line_search = rf.robolab.kinematics.BacktrackingLineSearch(max_lr=0.5)
ik_solver = rf.robolab.kinematics.PseudoInverseIK(
    chain, 
    pos_tolerance=1e-3,
    rot_tolerance=1e-2,
    num_retries=5,
    line_search=line_search,
    regularlization=1e-6
)

# Define target pose as a homogeneous transformation matrix
target_pose = torch.tensor([
    [1, 0, 0, 0.5],
    [0, 1, 0, 0.3],
    [0, 0, 1, 0.7],
    [0, 0, 0, 1]
], dtype=torch.float32).unsqueeze(0)  # Add batch dimension

# Solve IK
solution = ik_solver.solve(target_pose)

# Check if solution converged
if solution.converged_any.any():
    best_solution_idx = solution.err_pos.argmin(dim=1)
    joint_angles = solution.solutions[0, best_solution_idx]
    print(f"Solution found: {joint_angles}")
else:
    print("No solution found")
```

### Task-Parameterized Learning from Demonstration

```python
import rofunc as rf
import numpy as np

# Generate demonstration data
demo_points = np.array([
    [[0, 0], [1, 2], [3, 1], [4, 3]],
    [[0, 1], [1, 3], [3, 2], [4, 3]],
    [[0, -1], [1, 1], [3, 0], [4, 3]]
])
demos = rf.datalab.data_generator.multi_bezier_demos(demo_points)

# Define task parameters
start_frames = [demo[0] for demo in demos]
end_frames = [demo[-1] for demo in demos]
task_params = {
    'frame_origins': [start_frames, end_frames], 
    'frame_names': ['start', 'end']
}

# Create and fit TP-GMM model
model = rf.RofuncML.TPGMM(demos, task_params)
tpgmm_model = model.fit()

# Reproduce trajectory for a new situation
reproduced_traj, _ = model.reproduce(tpgmm_model, show_demo_idx=2)

# Visualize results
rf.visualab.traj_plot(demos + [reproduced_traj], 
                    legend="TP-GMM Reproduction")
```

## Conclusion

The Utilities system in Rofunc provides a comprehensive set of tools that support various aspects of robot learning and manipulation. These modular components enable researchers and developers to efficiently implement and test complex robotics algorithms while providing robust visualization, data processing, and mathematical tools.

For more information about specific utility subsystems, see:
- [Visualization Tools](#5.1)
- [Kinematics and Dynamics](#5.2) 
- [Coordinate Transformations](#5.3)

---

# Page: Visualization Tools

# Visualization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rofunc/utils/visualab/trajectory.py](rofunc/utils/visualab/trajectory.py)
- [rofunc/utils/visualab/utils.py](rofunc/utils/visualab/utils.py)
- [tests/test_tpgmm.py](tests/test_tpgmm.py)
- [tests/test_tpgmm_bi.py](tests/test_tpgmm_bi.py)
- [tests/test_tpgmr.py](tests/test_tpgmr.py)

</details>



Rofunc provides a suite of visualization tools primarily focused on trajectory visualization and coordinate frame representation. These tools enable users to visualize robot trajectories, demonstration data, and coordinate frames in both 2D and 3D space, which is essential for debugging, analysis, and result presentation in robot learning applications.

## Overview of Visualization Capabilities

Rofunc's visualization tools are organized in the `visualab` module and offer the following key functionalities:

```mermaid
graph TD
    subgraph "Rofunc Visualization Tools"
        TrajVis["Trajectory Visualization"]
        CoordVis["Coordinate Frame Visualization"]
        UtilVis["Visualization Utilities"]
    end

    TrajVis --> Traj2D["traj_plot2d()"]
    TrajVis --> Traj3D["traj_plot3d()"]
    TrajVis --> TrajWrapper["traj_plot()"]
    
    CoordVis --> PlotBasis["plot_basis()"]
    CoordVis --> FrameClass["Frame Class"]
    
    UtilVis --> AxisConfig["set_axis()"]
    UtilVis --> ImgSave["save_img()"]
    UtilVis --> Make3DAxis["make_3d_axis()"]
```

Sources: [rofunc/utils/visualab/trajectory.py:1-193](), [rofunc/utils/visualab/utils.py:1-276]()

## Trajectory Visualization

Trajectory visualization is essential for visualizing robot paths, demonstration data, and learned policies. Rofunc offers specialized functions for both 2D and 3D trajectory visualization.

### 2D Trajectory Plotting

The `traj_plot2d` function allows visualization of multiple 2D trajectories, with options to add legends, titles, and display start/end points.

```mermaid
sequenceDiagram
    participant User
    participant traj_plot2d
    participant Matplotlib
    
    User->>traj_plot2d: "Call with data_lst, legend, title, axis"
    traj_plot2d->>Matplotlib: "Create figure if no axis provided"
    traj_plot2d->>Matplotlib: "Plot trajectories"
    traj_plot2d->>Matplotlib: "Mark start and end points"
    traj_plot2d->>Matplotlib: "Add legend if specified"
    traj_plot2d->>Matplotlib: "Set labels and title"
    traj_plot2d->>User: "Return figure"
```

**Usage Example:**
```python
import rofunc as rf
import numpy as np
data_lst = [np.array([[0, 0], [1, 1], [2, 3]]),
           np.array([[0, 0], [1, 2], [4, 2]])]
fig = rf.visualab.traj_plot2d(data_lst, legend='test')
```

Sources: [rofunc/utils/visualab/trajectory.py:30-75]()

### 3D Trajectory Plotting

The `traj_plot3d` function provides similar functionality for 3D trajectory data, with added ability to visualize orientation information when available.

```mermaid
sequenceDiagram
    participant User
    participant traj_plot3d
    participant plot_basis
    participant Matplotlib
    
    User->>traj_plot3d: "Call with data_lst, legend, title, axis, ori"
    traj_plot3d->>Matplotlib: "Create figure if no axis provided"
    traj_plot3d->>Matplotlib: "Plot 3D trajectories"
    traj_plot3d->>Matplotlib: "Mark start and end points"
    
    alt orientation data available
        traj_plot3d->>plot_basis: "Visualize orientation frames"
        plot_basis->>Matplotlib: "Add coordinate bases"
    end
    
    traj_plot3d->>Matplotlib: "Set axis properties and labels"
    traj_plot3d->>User: "Return figure"
```

**Usage Example:**
```python
import rofunc as rf
import numpy as np
data_lst = [np.array([[0, 0, 0], [1, 1, 1], [2, 2, 2]]),
           np.array([[1, 0, 0], [1, 4, 6], [2, 4, 3]])]
fig = rf.visualab.traj_plot3d(data_lst, legend='test')
```

Sources: [rofunc/utils/visualab/trajectory.py:78-156]()

### Generic Trajectory Plotting

The `traj_plot` function serves as a wrapper that automatically determines whether to use 2D or 3D plotting based on the input data dimensions.

```mermaid
flowchart TD
    Start["traj_plot() Call"] --> CheckMode{"mode specified?"}
    CheckMode -->|"No"| CheckDims{"Input data dimensions"}
    CheckMode -->|"Yes"| UseMode{"Use specified mode"}
    
    CheckDims -->|"2D data"| Use2D["Use traj_plot2d()"]
    CheckDims -->|"3D data"| Use3D["Use traj_plot3d()"]
    
    UseMode -->|"mode='2d'"| Use2D
    UseMode -->|"mode='3d'"| Use3D
    
    Use2D --> ReturnFig["Return figure"]
    Use3D --> ReturnFig
```

**Usage Example:**
```python
import rofunc as rf
import numpy as np
# Works with both 2D and 3D data
data_lst = [np.array([[0, 0, 0], [1, 1, 1], [2, 2, 2]])]
fig = rf.visualab.traj_plot(data_lst, legend='test')
```

Sources: [rofunc/utils/visualab/trajectory.py:159-193]()

## Coordinate Frame Visualization

Rofunc provides tools to visualize coordinate frames, which is essential for understanding robot poses and spatial relationships.

### Frame Class

The `Frame` class is a Matplotlib artist that displays a coordinate frame with customizable axis lengths and labels.

```mermaid
classDiagram
    class Frame {
        +x_axis: Line3D
        +y_axis: Line3D
        +z_axis: Line3D
        +label_indicator: Line3D
        +label_text: Text3D
        +__init__(A2B, label, s)
        +set_data(A2B, label)
        +draw(renderer)
        +add_frame(axis)
    }
    
    Frame --|> artist.Artist
```

Sources: [rofunc/utils/visualab/utils.py:96-197]()

### Basis Plotting

The `plot_basis` function visualizes the basis vectors of a rotation matrix, allowing for the representation of orientation in 3D space.

```mermaid
sequenceDiagram
    participant User
    participant plot_basis
    participant Frame
    participant Matplotlib
    
    User->>plot_basis: "Call with rotation matrix R, position p"
    
    alt No axis provided
        plot_basis->>plot_basis: "Create new 3D axis"
    end
    
    plot_basis->>plot_basis: "Check rotation matrix validity"
    plot_basis->>Frame: "Create Frame object"
    Frame->>Matplotlib: "Add frame visualization to axis"
    plot_basis->>User: "Return axis"
```

**Usage Example:**
```python
import rofunc as rf
import numpy as np
import matplotlib.pyplot as plt

fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')
R = np.eye(3)  # Identity rotation matrix
p = np.array([1, 2, 3])  # Position
rf.visualab.plot_basis(ax=ax, R=R, p=p, s=0.5)
```

Sources: [rofunc/utils/visualab/utils.py:247-276]()

## Visualization Utilities

Rofunc provides several utility functions that support the main visualization capabilities.

### Axis Configuration

The `set_axis` function configures the properties of a matplotlib 3D axis, ensuring consistent and visually appealing plots.

```mermaid
flowchart TD
    Start["set_axis() Call"] --> SetView["Set view angles"]
    SetView --> SetBoxAspect["Set box aspect ratio"]
    SetBoxAspect --> SetLabels["Set axis labels"]
    
    SetLabels --> DataCheck{"Data provided?"}
    DataCheck -->|"Yes"| CalculateRange["Calculate axis range"]
    CalculateRange --> SetLimits["Set axis limits"]
    DataCheck -->|"No"| End["Return"]
    SetLimits --> End
```

Sources: [rofunc/utils/visualab/utils.py:28-70]()

### Figure Saving

The `save_img` function provides an easy way to save matplotlib figures in multiple formats with customizable parameters.

```mermaid
flowchart TD
    Start["save_img() Call"] --> CheckFormat{"Format specified?"}
    CheckFormat -->|"No"| DefaultFormat["Set default formats (eps, png)"]
    CheckFormat -->|"Yes"| UseFormat["Use specified format"]
    
    DefaultFormat --> CheckDir["Create directory if needed"]
    UseFormat --> CheckDir
    
    CheckDir --> CheckName{"Figure name specified?"}
    CheckName -->|"No"| GenerateName["Generate name based on file count"]
    CheckName -->|"Yes"| UseName["Use specified name"]
    
    GenerateName --> SaveLoop["Save in each format"]
    UseName --> SaveLoop
    
    SaveLoop --> End["Return"]
```

Sources: [rofunc/utils/visualab/utils.py:72-94]()

### 3D Axis Creation

The `make_3d_axis` function creates a new 3D axis with customizable properties, which is used internally by other visualization functions.

**Key Parameters:**
- `ax_s`: Scaling of the new matplotlib 3D axis
- `unit`: Unit to display on axis labels (e.g., 'm', 'cm')
- `n_ticks`: Number of ticks on each axis

Sources: [rofunc/utils/visualab/utils.py:199-244]()

## Integration with Learning Algorithms

The visualization tools integrate seamlessly with Rofunc's learning algorithms, particularly for visualizing demonstration data and learned trajectories in algorithms like TPGMM and TPGMR.

```mermaid
graph TD
    subgraph "Rofunc Learning Algorithms"
        TPGMM["TPGMM"]
        TPGMR["TPGMR"]
        TPGMMBi["TPGMM Bimanual"]
    end
    
    subgraph "Visualization Tools"
        TrajPlot["traj_plot()"]
    end
    
    TPGMM --> |"visualize demonstrations"| TrajPlot
    TPGMM --> |"visualize reproductions"| TrajPlot
    TPGMR --> |"visualize demonstrations"| TrajPlot
    TPGMR --> |"visualize reproductions"| TrajPlot
    TPGMMBi --> |"visualize bimanual demonstrations"| TrajPlot
    TPGMMBi --> |"visualize bimanual reproductions"| TrajPlot
```

**Example from TPGMM:**
```python
# Inside TPGMM's fit method
if self.plot:
    # Plotting the demonstrations
    fig = rf.visualab.traj_plot(self.demos_x, legend="demonstrations")
    
# Inside TPGMM's reproduce method
if self.plot:
    # Plotting the reproduced trajectory
    fig = rf.visualab.traj_plot([traj], legend="reproduction")
```

Sources: [tests/test_tpgmm.py:1-102](), [tests/test_tpgmr.py:1-39](), [tests/test_tpgmm_bi.py:1-66]()

---

# Page: Kinematics and Dynamics

# Kinematics and Dynamics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/requirements_doc.txt](doc/requirements_doc.txt)
- [examples/learning_rl/IsaacLab_RofuncRL/example_isaaclab_env.py](examples/learning_rl/IsaacLab_RofuncRL/example_isaaclab_env.py)
- [examples/robolab/example_coordinate_transform.py](examples/robolab/example_coordinate_transform.py)
- [examples/robolab/example_forward_dynamics.py](examples/robolab/example_forward_dynamics.py)
- [examples/robolab/example_forward_kinematics.py](examples/robolab/example_forward_kinematics.py)
- [examples/robolab/example_inverse_kinematics.py](examples/robolab/example_inverse_kinematics.py)
- [examples/robolab/example_jacobain.py](examples/robolab/example_jacobain.py)
- [rofunc/utils/robolab/__init__.py](rofunc/utils/robolab/__init__.py)
- [rofunc/utils/robolab/coord/__init__.py](rofunc/utils/robolab/coord/__init__.py)
- [rofunc/utils/robolab/coord/transform.py](rofunc/utils/robolab/coord/transform.py)
- [rofunc/utils/robolab/coord/transform_tensor.py](rofunc/utils/robolab/coord/transform_tensor.py)
- [rofunc/utils/robolab/dynamics/__init__.py](rofunc/utils/robolab/dynamics/__init__.py)
- [rofunc/utils/robolab/dynamics/fd.py](rofunc/utils/robolab/dynamics/fd.py)
- [rofunc/utils/robolab/dynamics/id.py](rofunc/utils/robolab/dynamics/id.py)
- [rofunc/utils/robolab/kinematics/__init__.py](rofunc/utils/robolab/kinematics/__init__.py)
- [rofunc/utils/robolab/kinematics/fk.py](rofunc/utils/robolab/kinematics/fk.py)
- [rofunc/utils/robolab/kinematics/ik.py](rofunc/utils/robolab/kinematics/ik.py)
- [rofunc/utils/robolab/kinematics/robot_class.py](rofunc/utils/robolab/kinematics/robot_class.py)
- [rofunc/utils/robolab/rdf/rdf.py](rofunc/utils/robolab/rdf/rdf.py)

</details>



This page documents the kinematics and dynamics utilities provided by Rofunc's robotics library (`robolab`). These utilities enable forward and inverse kinematics computation, coordinate transformations, jacobian calculations, and dynamics operations for robotic systems.

For coordinate transformations specifically outside the kinematics context, see [Coordinate Transformations](#5.3).

## Overview

The kinematics and dynamics components provide essential tools for robotics applications, including:

1. **Robot Model Management**: Loading and manipulating robot descriptions from URDF or MJCF files
2. **Forward Kinematics (FK)**: Calculating end-effector positions from joint configurations
3. **Inverse Kinematics (IK)**: Computing joint configurations to achieve desired end-effector poses
4. **Jacobian Calculation**: Computing the relationship between joint and end-effector velocities
5. **Dynamics Operations**: Forward and inverse dynamics for force/torque calculations

### System Architecture

```mermaid
graph TD
    subgraph "Kinematics & Dynamics System"
        RobotModel["RobotModel Class"]
        FK["Forward Kinematics"]
        IK["Inverse Kinematics"]
        Jacobian["Jacobian Computation"]
        CoordTransform["Coordinate Transformations"]
        Dynamics["Dynamics (FD/ID)"]
    end

    RobotModel --> |"uses"| FK
    RobotModel --> |"uses"| IK
    RobotModel --> |"uses"| Jacobian
    FK --> |"depends on"| CoordTransform
    IK --> |"depends on"| CoordTransform
    Jacobian --> |"informs"| Dynamics

    subgraph "External Dependencies"
        URDF["URDF Parser"]
        MJCF["MJCF Parser"]
        PyTorchKin["pytorch_kinematics"]
        Pinocchio["Pinocchio"]
    end

    RobotModel --> |"loads models from"| URDF
    RobotModel --> |"loads models from"| MJCF
    FK --> |"uses"| PyTorchKin
    IK --> |"uses"| PyTorchKin
    Dynamics --> |"uses"| Pinocchio
```

Sources:
- [rofunc/utils/robolab/kinematics/robot_class.py]()
- [rofunc/utils/robolab/kinematics/fk.py]()
- [rofunc/utils/robolab/kinematics/ik.py]()
- [rofunc/utils/robolab/dynamics/fd.py]()
- [rofunc/utils/robolab/dynamics/id.py]()

## Robot Model Class

The `RobotModel` class is the central component for working with robot kinematics and dynamics. It loads robot models from URDF or MJCF files and provides methods for forward kinematics, inverse kinematics, and Jacobian computation.

### RobotModel Initialization

```python
robot = rf.robolab.RobotModel(
    model_path,                         # Path to URDF or MJCF file
    robot_pose=None,                    # Initial robot base pose [x,y,z,qx,qy,qz,qw]
    solve_engine="pytorch_kinematics",  # Kinematics engine to use
    device="cpu",                       # Computation device
    verbose=False                       # Print detailed information
)
```

### Key Components and Methods

```mermaid
classDiagram
    class RobotModel {
        +string model_path
        +tensor robot_pose
        +tensor robot_pos
        +tensor robot_rot
        +Chain chain
        +dict link_mesh_map
        +get_fk(joint_value, export_link)
        +get_ik(ee_pose, export_link, goal_in_rob_tf)
        +get_jacobian(joint_value, export_link, locations)
        +get_trans_dict(joint_value, base_trans)
        +convert_to_serial_chain(export_link)
        +show_chain()
    }
```

Sources:
- [rofunc/utils/robolab/kinematics/robot_class.py:15-356]()

## Forward Kinematics

Forward kinematics calculates the end-effector pose given joint angles. Rofunc provides two approaches:
1. Using the `RobotModel` class
2. Direct forward kinematics functions

### Forward Kinematics Workflow

```mermaid
graph LR
    JointValues["Joint Values"] --> RobotModel["RobotModel"]
    RobotModel --> |"get_fk()"| FK["Forward Kinematics"]
    FK --> Position["End-effector Position"]
    FK --> Rotation["End-effector Rotation"]
    FK --> Transforms["Link Transformations"]
```

### Example Usage

```python
# Using RobotModel
robot = rf.robolab.RobotModel(model_path, solve_engine="pytorch_kinematics")
joint_value = [0.0, -math.pi/4.0, 0.0, math.pi/2.0, 0.0, math.pi/4.0, 0.0]
position, rotation, transformations = robot.get_fk(joint_value, export_link="end_effector")

# Direct function call
position, transformations = rf.robolab.get_fk_from_model(
    model_path, joint_value, export_link="end_effector"
)
```

Sources:
- [rofunc/utils/robolab/kinematics/fk.py:1-32]()
- [rofunc/utils/robolab/kinematics/robot_class.py:257-291]()
- [examples/robolab/example_forward_kinematics.py:11-73]()

## Inverse Kinematics

Inverse kinematics calculates joint angles to achieve a desired end-effector pose. Similar to forward kinematics, Rofunc provides two approaches:

### Inverse Kinematics Workflow

```mermaid
graph LR
    TargetPose["Target End-effector Pose"] --> RobotModel["RobotModel"]
    CurrentConfig["Current Configuration"] --> |"Optional"| RobotModel
    RobotModel --> |"get_ik()"| IK["Inverse Kinematics Solver"]
    IK --> |"PseudoInverseIK"| Solution["Joint Values Solution"]
```

### Example Usage

```python
# Using RobotModel
robot = rf.robolab.RobotModel(model_path, solve_engine="pytorch_kinematics")
ee_pose = [0.5, 0.0, 0.5, 0, 0, 0, 1]  # [x, y, z, qx, qy, qz, qw]
solution = robot.get_ik(ee_pose, export_link="end_effector")

# With current configuration for better convergence
current_config = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
solution = robot.get_ik(ee_pose, export_link="end_effector", cur_configs=current_config)
```

Sources:
- [rofunc/utils/robolab/kinematics/ik.py:1-129]()
- [rofunc/utils/robolab/kinematics/robot_class.py:340-359]()
- [examples/robolab/example_inverse_kinematics.py:1-26]()

## Coordinate Transformations

The kinematics system uses extensive coordinate transformation utilities to convert between different orientation representations. The three main rotation representations supported are:

- **Quaternions**: [x, y, z, w] format
- **Rotation Matrices**: 3x3 matrices
- **Euler Angles**: [roll, pitch, yaw] format with ZYX rotation order

### Coordinate Conversion Functions

```mermaid
graph TD
    subgraph "Coordinate Transformations"
        QM["Quaternion <-> Rotation Matrix"]
        QE["Quaternion <-> Euler Angles"]
        ME["Rotation Matrix <-> Euler Angles"]
        HM["Homogeneous Matrices"]
    end

    QM -- "quat_from_rot_matrix_tensor()" --> Quaternion["Quaternion [x,y,z,w]"]
    QM -- "rot_matrix_from_quat_tensor()" --> RotMatrix["Rotation Matrix"]
    
    QE -- "quat_from_euler_tensor()" --> Quaternion
    QE -- "euler_from_quat_tensor()" --> Euler["Euler Angles [roll,pitch,yaw]"]
    
    ME -- "rot_matrix_from_euler_tensor()" --> RotMatrix
    ME -- "euler_from_rot_matrix_tensor()" --> Euler
    
    HM -- "homo_matrix_from_quat_tensor()" --> HomoMatrix["Homogeneous Matrix"]
    
    ConvertFunc["convert_ori_format()"] --> QM
    ConvertFunc --> QE
    ConvertFunc --> ME
```

### Example Usage

```python
# Convert between different orientation representations
quat = [0.234, 0.23, 0.4, 1.3]  # Unnormalized quaternion

# Convert quaternion to other formats
rot_matrix = rf.robolab.convert_ori_format(quat, "quat", "mat")
euler = rf.robolab.convert_ori_format(quat, "quat", "euler")
homo_matrix = rf.robolab.homo_matrix_from_quat_tensor(quat, pos=[0, 2, 1])

# Convert Euler angles to other formats
euler = [0.4268, 0.2114, 0.6430]
quat = rf.robolab.convert_ori_format(euler, "euler", "quat")
rot_matrix = rf.robolab.convert_ori_format(euler, "euler", "mat")
```

Sources:
- [rofunc/utils/robolab/coord/transform_tensor.py:16-465]()
- [rofunc/utils/robolab/coord/__init__.py:1-59]()
- [examples/robolab/example_coordinate_transform.py:1-69]()

## Jacobian Computation

The Jacobian matrix maps joint velocities to end-effector velocities. It's essential for velocity-based control and dynamics calculations.

### Example Usage

```python
# Get Jacobian at the end-effector
robot = rf.robolab.RobotModel(model_path, solve_engine="pytorch_kinematics")
joint_value = [0.1 for _ in range(robot.num_joint)]
jacobian = robot.get_jacobian(joint_value, export_link="end_effector")

# Get Jacobian at a point offset from the end-effector
point = [0.1, 0.1, 0.1]  # Point in end-effector frame
jacobian = robot.get_jacobian(joint_value, export_link="end_effector", locations=point)
```

Sources:
- [rofunc/utils/robolab/kinematics/robot_class.py:303-315]()
- [examples/robolab/example_jacobain.py:1-27]()

## Dynamics

Rofunc provides forward and inverse dynamics calculations through the Pinocchio library. Forward dynamics computes accelerations from forces, while inverse dynamics computes forces from accelerations.

### Forward Dynamics (FD)

Forward dynamics calculates joint accelerations from joint torques, typically by solving:

```
M(q)·q̈ + C(q,q̇) + G(q) = τ
```

where:
- M(q) is the mass matrix
- C(q,q̇) represents Coriolis and centrifugal forces
- G(q) is gravity
- τ represents joint torques

The implementation uses Pinocchio's Articulated Body Algorithm (ABA).

```python
# Forward dynamics example (requires Pinocchio)
from rofunc.utils.robolab.dynamics.fd import fd

# Calculate joint accelerations from joint torques
accelerations = fd(model, data, joint_positions, joint_velocities, joint_torques)
```

### Inverse Dynamics (ID)

Inverse dynamics calculates joint torques from joint accelerations, typically via the Recursive Newton-Euler Algorithm (RNEA).

```python
# Inverse dynamics example (requires Pinocchio)
import pinocchio

# Calculate joint torques from joint accelerations
joint_torques = pinocchio.rnea(model, data, joint_positions, joint_velocities, joint_accelerations)
```

Sources:
- [rofunc/utils/robolab/dynamics/fd.py:1-22]()
- [rofunc/utils/robolab/dynamics/id.py:1-24]()

## Advanced Features: Robot Differential Function (RDF)

For advanced applications, Rofunc provides the Robot Differential Function (RDF), which uses Bernstein polynomials to represent the Signed Distance Function (SDF) of robots. This enables collision avoidance and advanced motion planning.

```mermaid
graph TD
    Robot["Robot Model"] --> |"Extract Meshes"| Meshes["Robot Meshes"]
    Meshes --> |"Sample Points"| SDF["Signed Distance Function"]
    SDF --> |"Bernstein Polynomial Approximation"| RDF["Robot Differential Function"]
    RDF --> |"Compute SDF"| Collision["Collision Detection"]
    RDF --> |"Compute Gradient"| Gradient["Motion Planning"]
```

Sources:
- [rofunc/utils/robolab/rdf/rdf.py:1-390]()

---

# Page: Coordinate Transformations

# Coordinate Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/requirements_doc.txt](doc/requirements_doc.txt)
- [examples/robolab/example_coordinate_transform.py](examples/robolab/example_coordinate_transform.py)
- [examples/robolab/example_forward_kinematics.py](examples/robolab/example_forward_kinematics.py)
- [rofunc/utils/robolab/coord/__init__.py](rofunc/utils/robolab/coord/__init__.py)
- [rofunc/utils/robolab/coord/transform.py](rofunc/utils/robolab/coord/transform.py)
- [rofunc/utils/robolab/coord/transform_tensor.py](rofunc/utils/robolab/coord/transform_tensor.py)
- [rofunc/utils/robolab/kinematics/robot_class.py](rofunc/utils/robolab/kinematics/robot_class.py)
- [rofunc/utils/robolab/rdf/rdf.py](rofunc/utils/robolab/rdf/rdf.py)

</details>



The Rofunc coordinate transformation system provides utilities for converting between different orientation representations and applying transformations to points and vectors. This module is essential for robotics applications, enabling operations like forward/inverse kinematics, trajectory planning, and robot mesh visualization.

For kinematics calculations, see [Kinematics and Dynamics](#5.2).

## Overview

The coordinate transformation utilities in Rofunc support the following orientation representations:

| Representation | Format | Description |
|---------------|--------|-------------|
| Quaternion | [x, y, z, w] | 4-element vector representing rotation |
| Rotation Matrix | 3×3 matrix | Orthogonal matrix with determinant 1 |
| Euler Angles | [roll, pitch, yaw] | 3-element vector of rotations around X, Y, Z axes (in radians) in ZYX order |
| Homogeneous Matrix | 4×4 matrix | Combined rotation and translation |

The system implements transformations with both PyTorch tensor and NumPy array support, allowing for efficient batched operations and gradient computation.

```mermaid
graph TD
    classDef rep fill:#f9f9f9,stroke:#333,stroke-width:1px
    
    subgraph "Orientation Representations"
        Quat["Quaternion [x,y,z,w]"]:::rep
        Euler["Euler Angles [roll,pitch,yaw]"]:::rep
        RotMat["Rotation Matrix (3×3)"]:::rep
        HomoMat["Homogeneous Matrix (4×4)"]:::rep
    end
    
    Quat --> |"quat_from_rot_matrix_tensor()"| RotMat
    RotMat --> |"rot_matrix_from_quat_tensor()"| Quat
    
    Quat --> |"euler_from_quat_tensor()"| Euler
    Euler --> |"quat_from_euler_tensor()"| Quat
    
    RotMat --> |"euler_from_rot_matrix_tensor()"| Euler
    Euler --> |"rot_matrix_from_euler_tensor()"| RotMat
    
    Quat --> |"homo_matrix_from_quat_tensor()"| HomoMat
    RotMat --> |"+ translation"| HomoMat
```

Sources: 
- [rofunc/utils/robolab/coord/transform_tensor.py:220-248]() 
- [rofunc/utils/robolab/coord/transform_tensor.py:250-289]() 
- [rofunc/utils/robolab/coord/transform_tensor.py:291-331]() 
- [rofunc/utils/robolab/coord/transform_tensor.py:333-380]() 
- [rofunc/utils/robolab/coord/transform_tensor.py:382-438]() 
- [rofunc/utils/robolab/coord/transform_tensor.py:440-464]()

## Core Transformation Functions

The module provides two versions of the transformation functions:

1. **Tensor-based** transformations (in `transform_tensor.py`): Efficient operations with PyTorch tensors, supporting batched processing and gradient flow
2. **NumPy-based** transformations (in `transform.py`): Similar functionality using NumPy arrays

### High-Level Conversion Functions

Two main helper functions simplify coordinate transformations:

```python
# Convert between orientation formats
convert_ori_format(orientation, src_format, tar_format)

# Convert quaternion order
convert_quat_order(quaternion, src_order, tar_order)
```

Sources:
- [rofunc/utils/robolab/coord/__init__.py:4-38]()
- [rofunc/utils/robolab/coord/__init__.py:40-59]()

### Format Validation Functions

Each orientation format has a corresponding validation function:

```mermaid
graph TD
    classDef func fill:#f9f9f9,stroke:#333,stroke-width:1px
    
    Input["Input Data"] --> check_quat["check_quat_tensor()"]:::func
    Input --> check_rot["check_rot_matrix_tensor()"]:::func
    Input --> check_euler["check_euler_tensor()"]:::func
    Input --> check_pos["check_pos_tensor()"]:::func
    
    check_quat --> Valid["Validated/Normalized Data"]
    check_rot --> Valid
    check_euler --> Valid
    check_pos --> Valid
```

Sources:
- [rofunc/utils/robolab/coord/transform_tensor.py:35-53]()
- [rofunc/utils/robolab/coord/transform_tensor.py:56-79]()
- [rofunc/utils/robolab/coord/transform_tensor.py:82-113]()
- [rofunc/utils/robolab/coord/transform_tensor.py:116-134]()

## Rotation Representation Transformations

### Quaternion Transformations

Quaternions (represented as [x, y, z, w]) can be converted to and from other rotation representations:

| Function | Description |
|----------|-------------|
| `quat_from_rot_matrix_tensor(rot_matrix)` | Convert rotation matrix to quaternion |
| `quat_from_euler_tensor(euler)` | Convert Euler angles to quaternion |
| `euler_from_quat_tensor(quat)` | Convert quaternion to Euler angles |
| `rot_matrix_from_quat_tensor(quat)` | Convert quaternion to rotation matrix |
| `homo_matrix_from_quat_tensor(quat, pos)` | Create homogeneous matrix from quaternion and position |

Sources:
- [rofunc/utils/robolab/coord/transform_tensor.py:222-248]()
- [rofunc/utils/robolab/coord/transform_tensor.py:251-289]()
- [rofunc/utils/robolab/coord/transform_tensor.py:384-411]()
- [rofunc/utils/robolab/coord/transform_tensor.py:292-331]()
- [rofunc/utils/robolab/coord/transform_tensor.py:441-464]()

### Euler Angle Transformations

Euler angles (represented as [roll, pitch, yaw] in radians) use the ZYX rotation order:

| Function | Description |
|----------|-------------|
| `euler_from_rot_matrix_tensor(rot_matrix)` | Convert rotation matrix to Euler angles |
| `euler_from_quat_tensor(quat)` | Convert quaternion to Euler angles |
| `rot_matrix_from_euler_tensor(euler)` | Convert Euler angles to rotation matrix |
| `quat_from_euler_tensor(euler)` | Convert Euler angles to quaternion |

Sources:
- [rofunc/utils/robolab/coord/transform_tensor.py:413-438]()
- [rofunc/utils/robolab/coord/transform_tensor.py:384-411]()
- [rofunc/utils/robolab/coord/transform_tensor.py:334-381]()
- [rofunc/utils/robolab/coord/transform_tensor.py:251-289]()

### Random Orientation Generation

The module provides functions to generate random orientations:

```python
# Generate random quaternion
random_quat_tensor(batch_size)

# Generate random rotation matrix
random_rot_matrix_tensor(batch_size)
```

Sources:
- [rofunc/utils/robolab/coord/transform_tensor.py:137-168]()
- [rofunc/utils/robolab/coord/transform_tensor.py:171-219]()

## Integration with Robotics Systems

The coordinate transformation system integrates with other Rofunc modules, particularly for robot kinematics and visualization:

```mermaid
graph TD
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px
    
    subgraph "Rofunc Robotics System"
        CoordTrans["Coordinate Transformations\n(transform_tensor.py)"]:::component
        
        ForwardKin["Forward Kinematics\n(RobotModel.get_fk())"]:::component
        InvKin["Inverse Kinematics\n(RobotModel.get_ik())"]:::component
        RobotMesh["Robot Mesh Visualization\n(RobotModel.forward())"]:::component
        RDF["Robot Differential Functions\n(RDF)"]:::component
    end
    
    CoordTrans --> ForwardKin
    CoordTrans --> InvKin
    CoordTrans --> RobotMesh
    CoordTrans --> RDF
    
    JointAngles["Joint Angles"] --> ForwardKin
    ForwardKin --> |"pos, rot, transforms"| EndEffectorPose["End-Effector Pose"]
    
    TargetPose["Target Pose"] --> InvKin
    InvKin --> |"joint_values"| JointAngles
    
    JointAngles --> RobotMesh
    RobotMesh --> |"transformed_meshes"| Visualization["3D Visualization"]
```

Sources:
- [rofunc/utils/robolab/kinematics/robot_class.py:257-301]()
- [rofunc/utils/robolab/kinematics/robot_class.py:340-359]()
- [rofunc/utils/robolab/kinematics/robot_class.py:221-255]()
- [rofunc/utils/robolab/rdf/rdf.py:261-345]()

### Forward and Inverse Kinematics

The coordinate transformation module is used extensively in forward and inverse kinematics:

- **Forward Kinematics**: Converting joint angles to end-effector position and orientation
- **Inverse Kinematics**: Computing joint angles needed to achieve a desired end-effector pose

```python
# Forward kinematics with PyTorch
pos, rot, transforms = robot.get_fk(joint_values, export_link)

# Converting orientation representation
rot = convert_ori_format(rot, "mat", "quat")  # Convert from matrix to quaternion
```

Sources:
- [rofunc/utils/robolab/kinematics/robot_class.py:257-301]()
- [examples/robolab/example_forward_kinematics.py:36-41]()

## Usage Examples

### Converting Between Orientation Formats

```python
# Using the high-level conversion function
quat = [0.234, 0.23, 0.4, 1.3]  # Unnormalized quaternion
mat = rf.robolab.convert_ori_format(quat, "quat", "mat")  # Convert to rotation matrix
euler = rf.robolab.convert_ori_format(quat, "quat", "euler")  # Convert to Euler angles

# Creating a homogeneous matrix
homo_mat = rf.robolab.homo_matrix_from_quat_tensor(quat, pos=[0, 2, 1])
```

Sources:
- [examples/robolab/example_coordinate_transform.py:10-30]()

### Converting Between Euler Angles and Quaternions

```python
# Convert Euler angles to quaternion and rotation matrix
euler = [0.4268, 0.2114, 0.6430]  # [roll, pitch, yaw] in radians
quat = rf.robolab.convert_ori_format(euler, "euler", "quat")
mat = rf.robolab.convert_ori_format(euler, "euler", "mat")
```

Sources:
- [examples/robolab/example_coordinate_transform.py:48-60]()

### Quaternion Multiplication

```python
# Multiply two quaternions
quat1 = [[-0.436865, 0.49775, 0.054428, 0.747283], [0, 0, 1, 0]]  # Batch of quaternions
quat2 = [0.707, 0, 0, 0.707]  # Single quaternion
quat3 = rf.robolab.quat_multiply(quat1, quat2)  # Result is batched
```

Sources:
- [examples/robolab/example_coordinate_transform.py:62-68]()

## Implementation Details

### Quaternion Representation

Quaternions are consistently represented as [x, y, z, w] in the Rofunc codebase. However, different libraries might use different orderings, so the system provides a conversion function:

```python
# Convert from wxyz to xyzw ordering
quat_xyzw = convert_quat_order(quat_wxyz, "wxyz", "xyzw")
```

Sources:
- [rofunc/utils/robolab/coord/__init__.py:40-59]()
- [rofunc/utils/robolab/coord/transform_tensor.py:16-26]()

### Euler Angle Convention

Euler angles use the ZYX rotation order (also known as yaw-pitch-roll), where:
- Roll is rotation around X-axis
- Pitch is rotation around Y-axis
- Yaw is rotation around Z-axis

This corresponds to applying rotations in the order Z, then Y, then X.

Sources:
- [rofunc/utils/robolab/coord/transform_tensor.py:16-26]()

### Batch Processing

Most transformation functions support batch processing, allowing efficient computation for multiple orientations simultaneously:

```python
# Single input
quat = [0, 0, 0, 1]  # Identity quaternion
rot_matrix = rot_matrix_from_quat_tensor(quat)  # Creates a 3×3 identity matrix

# Batch input
quat_batch = [[0, 0, 0, 1], [0.5, 0, 0, 0.866]]  # Two quaternions
rot_matrices = rot_matrix_from_quat_tensor(quat_batch)  # Creates two rotation matrices
```

Sources:
- [rofunc/utils/robolab/coord/transform_tensor.py:292-331]()
- [examples/robolab/example_coordinate_transform.py:62-68]()