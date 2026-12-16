<!-- source: DeepWiki mcp.deepwiki.com · repo PaulDanielML/MuJoCo_RL_UR5 · page 2 Environment Setup · fetched 2026-12-07 -->

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gym_grasper/__init__.py](gym_grasper/__init__.py)
- [gym_grasper/envs/__init__.py](gym_grasper/envs/__init__.py)
- [gym_grasper/version.py](gym_grasper/version.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides detailed instructions for setting up the MuJoCo_RL_UR5 repository on your system. It covers the installation of MuJoCo physics engine, repository configuration, and Python dependencies required to run the robotic grasping simulation environment. For information about using the environment after setup, see [Grasping Environment](#3).

## Prerequisites

Before beginning the setup process, ensure your system has:
- Python 3.x installed
- Git installed
- Internet connection for downloading packages
- Sufficient disk space for MuJoCo and dependencies

## 1. MuJoCo Installation

MuJoCo (Multi-Joint dynamics with Contact) is the physics engine that powers the robotic simulation environment.

1. Download MuJoCo from the official website: https://www.roboti.us/index.html
2. Set up and activate a license: https://www.roboti.us/license.html
3. Follow the installation instructions for your operating system to properly configure MuJoCo

Sources: [README.md:39-41]()

## 2. Repository Setup

1. Clone the MuJoCo_RL_UR5 repository:
   ```bash
   git clone https://github.com/PaulDanielML/MuJoCo_RL_UR5.git
   ```

2. Navigate to the repository directory:
   ```bash
   cd MuJoCo_RL_UR5/
   ```

Sources: [README.md:43-49]()

## 3. Python Environment Setup

Setting up a virtual environment is optional but recommended to avoid conflicts with other Python packages:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

Sources: [README.md:51-52]()

## 4. Installing Dependencies

The required Python packages are listed in `requirements.txt`. Install them using pip:

```bash
pip install -r requirements.txt
```

This installs the following packages:
- `mujoco_py`: Python bindings for MuJoCo
- `numpy`: For numerical operations
- `simple_pid`: For PID controllers
- `termcolor`: For colored terminal output
- `ikpy`: For inverse kinematics
- `pyquaternion`: For quaternion operations
- `opencv-python`: For image processing
- `matplotlib`: For plotting
- `gym`: For reinforcement learning environments

Sources: [requirements.txt:1-9](), [README.md:53-55]()

## 5. Installing the Gym Environment Package

The repository includes a custom Gym environment package that needs to be installed:

```bash
pip install -e .
```

This command installs the `gym_grasper` package in development mode, registering the `Grasper-v0` environment with Gym.

Sources: [setup.py:1-7](), [gym_grasper/__init__.py:1-7]()

## 6. Verifying the Installation

To verify that your setup is working correctly:

1. Run one of the example scripts:
   ```bash
   python example.py
   ```

2. The first time you run a script that uses the `MJ_Controller` class, additional setup might occur, which can take a few moments.

3. If the script runs without errors and displays a MuJoCo simulation window, your setup is complete.

Sources: [README.md:55-56]()

## Setup Process Overview

```mermaid
graph TD
    A["Install MuJoCo"] --> B["Activate MuJoCo License"]
    B --> C["Clone Repository"]
    C --> D["Create Virtual Environment (Optional)"]
    D --> E["pip install -r requirements.txt"]
    E --> F["pip install -e ."]
    F --> G["Run example.py"]
    G --> H["Setup Complete"]
```

Sources: [README.md:39-56]()

## Components and Dependencies

```mermaid
graph TD
    A["MuJoCo Physics Engine"] --> B["mujoco_py Python Bindings"]
    B --> C["MJ_Controller Class"]
    C --> D["GraspEnv Gym Environment"]
    
    E["requirements.txt"] -->|"installs"| F["Python Dependencies"]
    F --> B
    F --> C
    
    G["setup.py"] -->|"installs"| H["gym_grasper Package"]
    H -->|"registers"| I["Grasper-v0"]
    I -->|"implements"| D
```

Sources: [requirements.txt:1-9](), [setup.py:1-7](), [gym_grasper/__init__.py:1-7](), [gym_grasper/envs/__init__.py:1-2]()

## Package and Registration Flow

```mermaid
graph TD
    A["setup.py"] -->|"defines"| B["gym_grasper"]
    B --> C["gym_grasper/__init__.py"]
    C -->|"register"| D["Gym Registry"]
    
    B --> E["gym_grasper/envs/__init__.py"]
    E -->|"imports"| F["GraspEnv"]
    
    B --> G["gym_grasper/envs/GraspingEnv.py"]
    G -->|"defines"| F
    
    D -->|"entry_point"| F
```

Sources: [setup.py:1-7](), [gym_grasper/__init__.py:1-7](), [gym_grasper/envs/__init__.py:1-2](), [gym_grasper/version.py:1-3]()

## 7. Troubleshooting Common Issues

### MuJoCo-related Issues
- **Missing license file**: Ensure the license file is in the correct location.
- **MuJoCo version mismatch**: Verify you have the version compatible with mujoco_py.

### Python Package Issues
- **Compilation errors with mujoco_py**: Make sure you have the necessary build tools installed.
- **ImportError for any package**: Try reinstalling the specific package.

### Gym Environment Issues
- **Environment not found**: Ensure the `gym_grasper` package is properly installed.
- **Controller initialization failure**: Check MuJoCo installation and paths.

## What This Setup Provides

After completing the setup, you will have:

1. **A Gym-compatible Grasping Environment**: The `Grasper-v0` environment provides a reinforcement learning interface for robotic grasping tasks.

2. **MuJoCo Robot Controller**: The `MJ_Controller` class offers methods for controlling the UR5 robot arm and gripper in MuJoCo simulation.

3. **Example Scripts**: The repository includes example scripts that demonstrate the use of the environment and controller.

4. **Reinforcement Learning Components**: Implementations of RL agents for training on the grasping task.

This environment is designed for:
- Training reinforcement learning agents to perform pick and place tasks
- Experimenting with vision-based robotic control
- Testing grasping strategies in a simulated environment before deploying to real robots

Sources: [README.md:3-7](), [README.md:23-35](), [README.md:62-73]()

---

