<!-- source: DeepWiki mcp.deepwiki.com · repo udacity/deep-reinforcement-learning · page 5 Setup and Resources · fetched 2026-11-13 -->

# Setup and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finance/text_images/nvidia.png](finance/text_images/nvidia.png)
- [finance/text_images/udacity.png](finance/text_images/udacity.png)

</details>



This document provides comprehensive instructions for setting up your environment to work with the Deep Reinforcement Learning repository, as well as an overview of available resources. It covers environment configuration, dependency installation, and key resources to help you navigate the codebase efficiently.

## 1. Environment Setup Overview

The Deep Reinforcement Learning repository requires a specific Python environment and several dependencies to function properly. The setup process involves creating a dedicated conda environment, installing OpenAI Gym, and configuring the repository dependencies.

```mermaid
flowchart TD
    subgraph "Environment Setup Process"
        Start["Start Setup"]
        Conda["Create conda environment\nwith Python 3.6"]
        Windows["Install Visual Studio\nBuild Tools (Windows Only)"]
        Gym["Install OpenAI Gym"]
        Clone["Clone Repository"]
        Install["Install Dependencies"]
        Kernel["Create IPython Kernel"]
        End["Setup Complete"]
        
        Start --> Conda
        Conda --> Windows
        Windows --> Gym
        Gym --> Clone
        Clone --> Install
        Install --> Kernel
        Kernel --> End
    end
```

Sources: [README.md:67-104]()

## 2. System Requirements

Before beginning the setup process, ensure your system meets the following requirements:

| Requirement | Details |
|-------------|---------|
| Operating System | Linux, macOS, or Windows |
| Python | Python 3.6 |
| Git | Latest version |
| Conda | Latest version of Anaconda or Miniconda |
| Disk Space | At least 3GB for dependencies and environments |

### 2.1. Windows-Specific Requirements

Windows users require additional components:

- "Build Tools for Visual Studio 2019" from the [Microsoft Visual Studio downloads site](https://visualstudio.microsoft.com/downloads/)
- The Windows C++ compiler for building certain dependencies

Sources: [README.md:84-85]()

## 3. Python Environment Setup

The repository requires Python 3.6 in a dedicated conda environment. Follow these steps to create and activate the environment:

### 3.1. Creating the Environment

```bash
# For Linux or macOS
conda create --name drlnd python=3.6
source activate drlnd

# For Windows
conda create --name drlnd python=3.6
activate drlnd
```

### 3.2. Setting Up an IPython Kernel

To use the environment with Jupyter notebooks, create an IPython kernel:

```bash
python -m ipykernel install --user --name drlnd --display-name "drlnd"
```

When running notebooks, select the "drlnd" kernel from the kernel dropdown menu.

```mermaid
flowchart LR
    subgraph "Python Environment Structure"
        Base["Base System"]
        Conda["Conda"]
        DRLEnv["drlnd Environment"]
        IPython["IPython Kernel"]
        Jupyter["Jupyter Notebook"]
        
        Base --> Conda
        Conda --> DRLEnv
        DRLEnv --> IPython
        IPython --> Jupyter
        
        subgraph "Dependencies"
            PyTorch["PyTorch 0.4"]
            Gym["OpenAI Gym"]
            Unity["Unity ML-Agents"]
            Custom["Custom Dependencies"]
            
            DRLEnv --- PyTorch
            DRLEnv --- Gym
            DRLEnv --- Unity
            DRLEnv --- Custom
        end
    end
```

Sources: [README.md:71-82](), [README.md:97-104]()

## 4. Installing Dependencies

The repository requires several dependencies including OpenAI Gym and the repository's custom Python package.

### 4.1. OpenAI Gym Installation

Install OpenAI Gym with the classic control and box2d environment groups:

```bash
# Minimal install of OpenAI Gym
pip install gym

# Install classic control environments
pip install gym[classic_control]

# Install box2d environments
pip install gym[box2d]
```

Sources: [README.md:86-88]()

### 4.2. Repository Dependencies

Clone the repository and install its dependencies:

```bash
git clone https://github.com/udacity/deep-reinforcement-learning.git
cd deep-reinforcement-learning/python
pip install .
```

This installs all required Python packages listed in the repository's setup files.

Sources: [README.md:90-95]()

## 5. Repository Structure

Understanding the repository's structure is important for navigating and using its contents effectively.

```mermaid
flowchart TD
    subgraph "Repository Structure"
        Root["deep-reinforcement-learning"]
        Python["python/"]
        Tutorials["Tutorials"]
        Projects["Projects"]
        Resources["Resources"]
        
        Root --> Python
        Root --> Tutorials
        Root --> Projects
        Root --> Resources
        
        subgraph "Tutorials"
            DP["dynamic-programming/"]
            MC["monte-carlo/"]
            TD["temporal-difference/"]
            Disc["discretization/"]
            Tile["tile-coding/"]
            DQN["dqn/"]
            Hill["hill-climbing/"]
            CEM["cross-entropy/"]
            REINFORCE["reinforce/"]
            DDPG["ddpg-pendulum/ & ddpg-bipedal/"]
            Finance["finance/"]
        end
        
        subgraph "Projects"
            Taxi["lab-taxi/"]
            Nav["p1_navigation/"]
            Cont["p2_continuous-control/"]
            Collab["p3_collab-compet/"]
        end
        
        subgraph "Resources"
            Cheat["cheatsheet/"]
        end
        
        Tutorials --> DP
        Tutorials --> MC
        Tutorials --> TD
        Tutorials --> Disc
        Tutorials --> Tile
        Tutorials --> DQN
        Tutorials --> Hill
        Tutorials --> CEM
        Tutorials --> REINFORCE
        Tutorials --> DDPG
        Tutorials --> Finance
        
        Projects --> Taxi
        Projects --> Nav
        Projects --> Cont
        Projects --> Collab
        
        Resources --> Cheat
    end
```

Sources: [README.md:12-45]()

## 6. Tutorials and Algorithms

The repository contains tutorials for various reinforcement learning algorithms. Each tutorial is organized as a separate directory with Jupyter notebooks and supporting code.

| Tutorial | Algorithm | Environment | Directory |
|----------|-----------|-------------|-----------|
| Dynamic Programming | Policy Evaluation, Policy Iteration, Value Iteration | Frozen Lake | `dynamic-programming/` |
| Monte Carlo | Monte Carlo Prediction and Control | Blackjack | `monte-carlo/` |
| Temporal-Difference | Sarsa, Q-Learning, Expected Sarsa | Cliff Walking | `temporal-difference/` |
| Discretization | State Discretization | Mountain Car | `discretization/` |
| Tile Coding | Tile Coding | Acrobot | `tile-coding/` |
| Deep Q-Network | DQN | LunarLander | `dqn/` |
| Hill Climbing | Hill Climbing with Adaptive Noise | CartPole | `hill-climbing/` |
| Cross-Entropy Method | Cross-Entropy Method | MountainCarContinuous | `cross-entropy/` |
| REINFORCE | Monte Carlo Policy Gradients | CartPole | `reinforce/` |
| DDPG | Deep Deterministic Policy Gradients | Pendulum, BipedalWalker | `ddpg-pendulum/`, `ddpg-bipedal/` |
| Finance | DDPG for Portfolio Optimization | Custom Finance Environment | `finance/` |

Sources: [README.md:14-32]()

## 7. Projects

The repository includes projects that use Unity ML-Agents environments:

```mermaid
flowchart TD
    subgraph "Projects and Environments"
        Projects["Projects"]
        
        Taxi["lab-taxi/\nThe Taxi Problem"]
        Nav["p1_navigation/\nNavigation"]
        Cont["p2_continuous-control/\nContinuous Control"]
        Collab["p3_collab-compet/\nCollaboration and Competition"]
        
        Projects --> Taxi
        Projects --> Nav
        Projects --> Cont
        Projects --> Collab
        
        subgraph "Environments"
            TaxiEnv["OpenAI Gym\nTaxi-v3"]
            NavEnv["Unity ML-Agents\nBanana Collector"]
            ContEnv["Unity ML-Agents\nReacher & Crawler"]
            CollabEnv["Unity ML-Agents\nTennis & Soccer"]
            
            Taxi --- TaxiEnv
            Nav --- NavEnv
            Cont --- ContEnv
            Collab --- CollabEnv
        end
        
        subgraph "Algorithms Used"
            TaxiAlg["Q-Learning"]
            NavAlg["Deep Q-Network (DQN)"]
            ContAlg["DDPG & PPO"]
            CollabAlg["Multi-Agent DDPG"]
            
            Taxi -.-> TaxiAlg
            Nav -.-> NavAlg
            Cont -.-> ContAlg
            Collab -.-> CollabAlg
        end
    end
```

Sources: [README.md:34-41]()

### 7.1. Project Descriptions

| Project | Description | Environment | Directory |
|---------|-------------|-------------|-----------|
| The Taxi Problem | Train a taxi to pick up and drop off passengers | OpenAI Gym's Taxi-v3 | `lab-taxi/` |
| Navigation | Train an agent to collect yellow bananas while avoiding blue bananas | Unity ML-Agents Banana Collector | `p1_navigation/` |
| Continuous Control | Train robotic arms to reach target locations | Unity ML-Agents Reacher & Crawler | `p2_continuous-control/` |
| Collaboration and Competition | Train a pair of agents to play tennis | Unity ML-Agents Tennis & Soccer | `p3_collab-compet/` |

Sources: [README.md:38-41]()

## 8. Additional Resources

The repository provides additional resources to support your learning:

### 8.1. Reinforcement Learning Cheatsheet

A comprehensive cheatsheet is available at `cheatsheet/cheatsheet.pdf`, covering key reinforcement learning concepts and algorithms.

Sources: [README.md:45]()

### 8.2. OpenAI Gym Benchmarks

The repository includes implementations for various OpenAI Gym environments with benchmark results:

| Environment | Algorithm | Notes |
|-------------|-----------|-------|
| Acrobot-v1 | Tile Coding & Q-Learning | |
| Cartpole-v0 | Hill Climbing | Solved in 13 episodes |
| Cartpole-v0 | REINFORCE | Solved in 691 episodes |
| MountainCarContinuous-v0 | Cross-Entropy Method | Solved in 47 iterations |
| MountainCar-v0 | Uniform-Grid Discretization & Q-Learning | Solved in <50000 episodes |
| Pendulum-v0 | DDPG | |
| BipedalWalker-v2 | DDPG | |
| LunarLander-v2 | DQN | Solved in 1504 episodes |
| FrozenLake-v0 | Dynamic Programming | |
| Blackjack-v0 | Monte Carlo Methods | |
| CliffWalking-v0 | Temporal-Difference Methods | |

Sources: [README.md:47-65]()

## 9. Troubleshooting Common Issues

### 9.1. Environment Setup Issues

- **Conda Environment Creation Fails**: Ensure you have the latest version of Anaconda or Miniconda installed.
- **OpenAI Gym Installation Issues**: On Windows, ensure you have Microsoft Visual C++ Build Tools installed.
- **Package Dependency Conflicts**: Create a fresh environment and follow the installation steps in order.

### 9.2. Unity ML-Agents Issues

Unity ML-Agents environments require additional setup. If you encounter issues with Unity environments, consult the project-specific README files.

Sources: [README.md:84-85]()

## 10. Getting Started

After setting up your environment, you can begin working with the repository:

1. Start with the tutorials to understand the algorithms
2. Progress to the projects to apply the algorithms to more complex environments
3. Refer to the cheatsheet for quick reference

To run a Jupyter notebook:
```bash
jupyter notebook
```
Then select the "drlnd" kernel when opening a notebook.

Sources: [README.md:102-104]()